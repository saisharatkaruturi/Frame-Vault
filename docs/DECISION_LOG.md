# FrameVault — Decision Log

Format: ID · Date · Status (Accepted / **Open** / Proposed / Deferred / Superseded) · Owner · Decision · Alternatives · Rationale

## D-001 · 2026-11-30 · Accepted · Product owner
**Product name is FrameVault.** The master spec's working title "Screenplay Studio" is replaced.

## D-002 · 2026-11-30 · Accepted · Product owner
**Local PostgreSQL is installed directly on Windows. Docker is not a blocker.** The architecture stays portable: everything is configured through `DATABASE_URL`, and there is no Windows-specific SQL, so we can later move to Docker or a hosted Postgres without code changes.
*Implementation note (2026-11-30):* the EnterpriseDB `.exe` installer download (through winget) was refused with HTTP 403. We installed the official EnterpriseDB **PostgreSQL 16.9 portable binaries** (zip) under the user profile. This needs no admin rights and no Windows service, and it satisfies the spec's "PostgreSQL 16+". The cluster is started with `pg_ctl` (see the RUNBOOK). Moving to PostgreSQL 17 later is a dump and restore.

## D-003 · 2026-11-30 · Accepted (by delegation; revisit at Phase 5) · Tech lead
**Background jobs use a Postgres-backed queue (`SELECT … FOR UPDATE SKIP LOCKED`) behind a `JobQueue` interface**, instead of Redis plus Celery.
Alternatives: Celery + Redis (spec default; no official Windows support; two more services), Dramatiq, arq.
Rationale: transactional enqueue, works on Windows, one less moving part, and the interface allows swapping later.

## D-004 · 2026-11-30 · Accepted · Tech lead
**Stack:** Next.js (App Router) + TypeScript; FastAPI + Pydantic v2 + SQLAlchemy 2 + Alembic + psycopg 3; PostgreSQL 16+; python-docx; PyMuPDF. Monorepo with `apps/web`, `services/api` and `packages/api-types`.

## D-005 · 2026-11-30 · **Superseded by D-016** · Product owner
~~**Anthropic Claude is the initial LLM provider, behind a provider-neutral adapter** (`framevault.ai.LLMProvider`). API keys come only from environment variables or a secret store. They are never hardcoded, committed, logged or sent to the browser. Other providers can be added as new adapters.~~ The provider abstraction and the no-hardcoded-keys rule carry forward into D-016.

## D-006 · 2026-11-30 · Deferred to the corpus milestone
**Embedding model.** It must handle Telugu, Hindi and English; to be chosen by a retrieval evaluation. Anthropic does not offer a first-party embedding model, so this is a separate provider decision, behind the `EmbeddingProvider` interface.

## D-007 · 2026-11-30 · Accepted · Product owner
**Formatting uses a convention/profile system.** It supports the Hollywood profile and **configurable Indian conventions**. There is no single assumed Indian format. Profiles are data (versioned definitions) interpreted by the deterministic renderer. The owner will supply sample scripts later to calibrate specific Indian profiles. Until then, an "Indian (configurable)" base profile exposes the variable settings (layout mode, language and script of dialogue, transliteration, scene-heading vocabulary, numbering, paper size), and its defaults are clearly labelled as provisional.

## D-008 · 2026-11-30 · Accepted · Product owner
**Phase order:** build the complete story → screenplay → export workflow first, on a prompt-only generation baseline. **The corpus and RAG architecture is designed in from the start.** That means interfaces, a `retrieval_context` slot in the generation pipeline, a provenance schema, and a rights model. The reference-intelligence implementation is integrated after the prompt-only baseline has been evaluated. It remains a committed roadmap milestone and is a core part of how FrameVault differentiates itself.

## D-009 · 2026-11-30 · Deferred
**Production hosting provider and object storage.** Decide before the MVP release.

## D-010 · 2026-11-30 · Accepted (by delegation) · Tech lead
**Authentication:** first-party email+password (Argon2id) with server-side sessions. Revisit if SSO is needed.

## D-011 · 2026-11-30 · Accepted · Tech lead
**Requirement tracking is per topic** (300 topics × 10 Definition-of-Done facets).

## D-012 · 2026-11-30 · Accepted · Product owner
**Git initialized** with a `.gitignore` that excludes secrets, local databases, uploaded stories, generated screenplays and exports, virtual environments and dependency directories. Done on 2026-11-30.

## D-013 · 2026-11-30 · Accepted · Product owner
**Reference screenplay corpus: Option C is the long-term architecture, and Option B is also supported.**
- **C, the governed shared corpus:** licensed, public-domain, Creative Commons and directly permissioned screenplays. **Strict rights verification comes before any source is ingested**, with one gate per permission (see CORPUS_AND_DATA_RIGHTS_POLICY).
- **B, private project references:** scripts a user is authorized to use, scoped to one project and isolated from the shared corpus and from other projects.
- **IMSDb:** no bulk scraping and no bypassing of its restrictions. Individual IMSDb-hosted titles may enter the corpus only through Option C, with their rights cleared one title at a time.
- The goal stands: screenplay generation informed by structural patterns and craft knowledge drawn from a large professional corpus.

## D-014 · 2026-11-30 · Accepted · Product owner
**MVP definition.** The upload and extraction milestone is a *technical foundation*, not the MVP. The MVP must demonstrate the full journey: (1) upload story, (2) extract and understand it, (3) an editable Story Bible, (4) a reviewed scene-by-scene blueprint, (5) generated scenes with proper action and dialogue, (6) validation of story fidelity, character consistency and continuity, (7) assembly into a formatted, paginated, bound script, and (8) DOCX and PDF export. The filmmaker controls creative decisions, and major plot events never change without approval.

## D-015 · 2026-11-30 · Accepted; **provider choice superseded by D-016** · Product owner
*(The owner's message labelled this "D-014"; renumbered because D-014 already records the MVP definition.)*
**LLM strategy: Anthropic Claude is the primary LLM. FrameVault does not build or train its own foundation model.**
- Claude handles story understanding, character analysis, screenplay planning, scene generation, dialogue writing, revision and continuity reasoning.
- FrameVault's differentiation is its specialized filmmaking intelligence. That means FrameVault owns:
  - the screenplay reference library and the RAG retrieval system;
  - the structural insights extracted from that library;
  - the screenplay domain model;
  - generation orchestration;
  - validation;
  - continuity checks;
  - formatting and export.
- Retrieved references and structural insights are given to Claude as context.
- The provider abstraction (`LLMProvider`) is kept so other providers can be added without rewriting the application.
- **Fine-tuning or training a foundation model is out of scope** unless a separate product decision reverses this. No model-training pipeline will be built.
- *Clarification:* small, classical, non-generative components are still allowed where an evaluation shows they beat rules. Examples are a screenplay-element classifier for the corpus parser, or clustering for exploratory analytics. They are not foundation models, and they are added only when justified.

## D-016 · 2026-11-30 · Accepted · Product owner
*(The owner's message labelled this "D-015"; renumbered to keep the log unique.)*
**Multi-provider LLM architecture: Google Gemini API and OpenRouter, behind one centralized orchestration layer** (`framevault.ai.orchestrator.LLMOrchestrator`). This supersedes the "Claude as primary" part of D-005 and D-015. D-015's "no foundation-model training" rule stands. Claude models remain reachable *through* OpenRouter.

- **No hardcoded provider.** Business code names a `Task`. Routing (primary model, ordered fallbacks, tokens, temperature, downgrade policy) lives in `services/api/config/llm.toml`.
- **Initial routing (provisional until the M13 quality evaluation):**
  - Gemini handles story extraction, entity recognition, Story Bible, scene breakdown, summaries and continuity analysis.
  - OpenRouter handles scene generation, dialogue refinement and screenplay-quality evaluation.
  - Every route has a fallback on the other provider, so the app keeps working if either provider is down.
- **Never silently downgrade.** Final-generation routes have `allow_downgrade = false`: lower-tier fallbacks are skipped and recorded. If no equal-tier model is available, the task fails visibly instead of degrading.
- **Context preserved on fallback:** the identical provider-neutral `LLMRequest` is replayed to the fallback model.
- **Data-use gate:** confidential story content goes to a provider only if its terms for the *effective* tier are appropriate (no training, no human review) **and** the tier is paid or the project has explicit recorded consent. Consent cannot override inappropriate terms. If a provider reports a free-tier quota error, the orchestrator downgrades that provider's effective tier to free automatically.
- **Recorded on every attempt** (`llm_calls`): task, provider, requested and served model, attempt, fallback flag, latency, input/output/reasoning tokens, cost (provider-reported or estimated) and error code. Prompts and outputs are never stored.
- **Budgets and quotas:** per-UTC-day global and per-workspace spending limits, checked *before* each call; optional daily request limits per model or provider; a warning at 80%; cooldown after provider quota exhaustion.
- **Retries:** exponential backoff with jitter for retryable errors. A provider-requested wait of 60 s or less is honored; a longer one triggers immediate fallback plus a cooldown. Content blocked by safety filters is never routed around.
- **Gemini key status (verified 2026-11-30):** the configured key is **free tier**. Its quota IDs end in `-FreeTier`, and Pro-class models return a daily-quota 429 on the first call. Under Google's Unpaid Services terms, inputs may be human-reviewed and used for product improvement. **Confidential stories are therefore blocked from Gemini** until Cloud Billing is enabled and `account_tier` is changed to `"paid"`.

## D-017 · 2026-12-08 · Proposed (awaiting product owner) · Tech lead
**Master Prompt v3.0 (`FrameVault_Claude_Code_Master_Prompt_3000plus_Lines.md`) is the authoritative specification.** The earlier `Screenplay_Studio_…_3000.md` stays in the repository for history only.
- Requirement IDs move from T-xxxx to **FV-xxx**. The traceability table keeps a T→FV mapping column during the transition.
- v3.0 says "300 topics (FV-001…FV-300)", but its catalogue defines **435** (FV-001…FV-435). All 435 are treated as in scope.
- "Done" now requires the v3.0 exit gate, including a **browser-demonstrated workflow**. Backend-only milestones are labelled "backend verified · browser pending".
- Conflicts found in the audit are listed in `docs/REPOSITORY_AUDIT.md` §4 (C1–C8).

## D-018 · 2026-12-08 · Accepted by the product owner (2026-12-08) · Product owner
**Accepted story file types (audit C1).** v3.0 lists DOCX, PDF, TXT and RTF initially. FR-ING-1 says DOCX only for the MVP.
**Recommended:** DOCX + TXT + PDF with a text layer (page references, plus image-only detection that explains OCR). Defer RTF. Update FR-ING-1 once decided.
**Implemented (S2):** `framevault/ingestion/formats.py` detects by content and dispatches to DOCX, PDF (`pypdf`) and TXT handlers. PDFs: owner-password-only files open, others are rejected as encrypted; page cap `FV_UPLOAD_MAX_PDF_PAGES` (2000); scripts, auto-actions and attachments are reported and never run. TXT: UTF-8 (BOM optional) or UTF-16 with BOM; other encodings are rejected rather than guessed. RTF is rejected with a "save as .docx or .txt" message. FR-ING-1 updated. The job type is now `extract_text` (migration 0004 renames old rows).
**Decision (product owner, 2026-12-08): approved.** The MVP supports DOCX, PDF with an extractable text layer, and TXT (UTF-8, or UTF-16 with a BOM). RTF and legacy `.doc` are deferred. Keep the image-only PDF handling and never claim OCR support. Keep page provenance for PDF and paragraph provenance for DOCX and TXT.

## D-019 · 2026-12-08 · Partly implemented · Tech lead
**Small schema changes to meet v3.0 Parts 9 and 26 (audit C3, C4, C7):**
- Store the pre-normalisation `original_text` next to the NFC text on extracted blocks.
- Add `started_at`, `finished_at`, `progress`, `cancel_requested_at` and `input_refs` to jobs, plus a cancel endpoint.
- Add a `Scanner` interface. A no-op scanner records `not_scanned` honestly until ClamAV is configured.
- **Done in migration 0004:** `original_text` (stored only when it differs from the NFC text), `page_number` on blocks, and `started_at` / `finished_at` on jobs. **Still to do:** `progress`, `cancel_requested_at`, `input_refs`, the cancel endpoint, and the `Scanner` interface.

## D-020 · 2026-12-08 · Accepted with conditions by the product owner (2026-12-08) · Product owner
**Self-service sign-up.** Replaces "CLI-only user creation" for the MVP, so the browser workflow can start from a fresh account.
- `POST /api/v1/auth/register` (email, password of at least the minimum length, display name) creates the user and a personal workspace and starts a session.
- Origin check, per-IP rate limit (every attempt counts), 409 for an existing email (including a concurrent duplicate).
- `FV_REGISTRATION_ENABLED` (default `true`) turns it off per environment.
- **Conditions (product owner, 2026-12-08):** self-service sign-up is allowed **during development only**. Keep `FV_REGISTRATION_ENABLED` configurable. Before any public deployment, registration stays **disabled** until email verification (FV-017) and production-grade account-abuse protections exist and are tested. Keep the admin CLI (`python -m framevault.cli create-user`) for creating users while registration is off.
