# FrameVault — Technical Design

Status: Draft v0.1 · Last updated: 2026-11-30 · Decisions marked **(proposed)** need approval; see DECISION_LOG.

## 1. Architecture overview

```
 Browser (Next.js app, TypeScript)
   │  HTTPS, cookie session, same-origin /api proxy
   ▼
 FastAPI API (Python 3.12/3.13)  ──────────────► Object storage (private)
   │  routers → services → repositories          local FS in dev, S3-compatible in prod
   │
   ├──► PostgreSQL  (relational data, job queue table, later pgvector + tsvector)
   │
   └──► Worker process(es)  ── poll jobs table (SKIP LOCKED) ──► LLM / embedding providers
                                                              (behind provider-neutral adapters)
```

**(Proposed) Background jobs use a Postgres-backed queue** (`jobs` table, `SELECT … FOR UPDATE SKIP LOCKED`) instead of Redis plus Celery for Phases 1–4:
- It removes two moving parts from the stack.
- It works on Windows. Celery does not officially support Windows.
- A job is enqueued in the same transaction as the domain row it belongs to, so there are no lost jobs.

The queue sits behind a `JobQueue` interface, so it can be swapped for Celery, Dramatiq or arq later if throughput requires it.

## 2. Repository layout (proposed)

```
/apps/web/                 Next.js (App Router) + TypeScript
/services/api/
  framevault/
    core/                  config, logging, request IDs, errors, security
    identity/              users, sessions, workspaces, authz
    projects/
    storage/               ObjectStore interface + LocalFS / S3 impls
    ingestion/             validation, checksum, docx extraction
    jobs/                  queue, worker loop, retry policy
    story_bible/           (Phase 2)
    scenes/                (Phase 3)
    generation/            (Phase 3) orchestration, prompts/, schemas/
    ai/                    provider-neutral LLM + embedding adapters
    screenplay/            element model, editor ops, locks, versions
    continuity/            (Phase 4)
    rendering/             profiles, docx renderer, pdf renderer, validators
    sources/ corpus/ retrieval/ analytics/   (Phase 5+)
    audit/
  migrations/              Alembic
  tests/
/packages/api-types/       TypeScript types generated from OpenAPI
/fixtures/                 self-authored test stories (EN / TE / HI / mixed)
/docs/
```

Each module exposes a service interface. Routers hold no business logic. Repositories are the only code that touches SQLAlchemy sessions.

## 3. Module boundaries and responsibilities

| Module | Owns | Deterministic or AI |
|---|---|---|
| identity | users, sessions, workspaces, membership, authz policy | Deterministic |
| projects | project lifecycle and settings | Deterministic |
| storage | immutable blobs, checksums, signed internal access | Deterministic |
| ingestion | file validation, extraction, provenance blocks | Deterministic |
| jobs | queueing, leasing, retries, idempotency | Deterministic |
| ai | provider adapters, prompt registry, schema validation, cost metering | Boundary |
| story_bible | extraction of entities and beats, evidence, versions, approval | AI proposes; code validates and persists |
| scenes | scene plans, beat mapping, merge, split, reorder | AI proposes; code validates |
| generation | per-scene orchestration, locked-dialogue enforcement, fidelity checks | AI generates; code validates |
| screenplay | element model, revisions, locks | Deterministic |
| continuity | rule checks (deterministic) plus LLM-assisted checks (flagged as such) | Both |
| rendering | layout profiles, DOCX and PDF output, reopen validation | Deterministic |
| sources / corpus / retrieval | rights registry, parsing, chunking, hybrid search | Deterministic, plus embeddings |
| audit | append-only audit events | Deterministic |

## 4. Key data flows

### 4.1 Upload → extraction (Phase 1)
1. `POST /projects/{id}/files` (multipart, `Idempotency-Key` header).
2. The API streams the upload to a temporary file, enforcing the size limit while streaming. It computes SHA-256 and sniffs the signature.
3. In one DB transaction it inserts the `stored_files` row (or returns the existing one for the same project and sha256) and the `jobs(type=extract_docx)` row. The blob is moved to `objects/{workspace}/{file_id}`. The object store is write-once.
4. A worker leases the job, runs the DOCX safety checks and extracts the blocks. It writes the `extraction_runs` and `extracted_blocks` rows, then marks the job done.
5. The UI polls `GET /jobs/{id}`. SSE is planned for later.

### 4.2 Scene generation (Phase 3)
Approved bible vN + approved scene plan vM + planned scene S + (Phase 5) retrieval set R.
→ Build the prompt from the versioned template. Story text and retrieved text are placed in delimited data sections and labelled untrusted.
→ The provider adapter calls the model with structured output.
→ Validate against the JSON schema, then: locked dialogue is verbatim; character cues ⊆ bible characters ∪ approved additions; no new named locations; element types are valid.
→ Persist a `scene_revision` with full provenance → run continuity checks for S → show the result to the user.

### 4.3 Export (Phase 4)
Screenplay version → profile resolution → font-coverage check → DOCX render → PDF render → reopen both → validation report → mark the export succeeded or failed.

## 5. AI provider abstraction

```python
class LLMProvider(Protocol):
    name: str
    def generate_structured(self, *, model: str, system: str, messages: list[Msg],
                            schema: dict, max_tokens: int, timeout_s: float,
                            idempotency_key: str) -> StructuredResult: ...
class EmbeddingProvider(Protocol):
    name: str; model: str; version: str; dim: int
    def embed(self, texts: list[str], *, input_type: str) -> list[list[float]]: ...
```

`StructuredResult` carries the parsed JSON, the raw text (stored only if the user opts in), token usage, latency, the provider request ID and the stop reason. Retry policy: exponential backoff with jitter on 429 and 5xx responses and timeouts, capped attempts, and honoring the `retry-after` header. **Implemented (D-016):** `framevault/ai/`, with `GeminiProvider` and `OpenRouterProvider` behind `LLMOrchestrator`. See AI_ML_RAG_SPECIFICATION §10. Embeddings are deferred to the corpus milestone (D-006).

## 6. Deployment topology (target)

- Containers: `web`, `api`, `worker`, `postgres` (managed in production), plus object storage (S3-compatible, private bucket, SSE).
- Environments: `dev` (local), `staging`, `prod`. Separate databases, buckets and API keys.
- TLS terminates at the load balancer. The API is reachable only through the web origin or the load balancer.

## 7. Cross-cutting concerns

- **Errors:** RFC 9457 `application/problem+json` with `type`, `title`, `status`, `code`, `detail`, `request_id`.
- **IDs:** UUIDv7 for primary keys, which sort by time.
- **Time:** UTC everywhere; displayed in the user's locale.
- **Logging:** JSON structured logs. A redaction filter drops fields named `text`, `content`, `prompt` and `completion`. Story content is never logged.
- **Config:** pydantic-settings, validated at startup. The process refuses to start if required settings are missing or invalid.
