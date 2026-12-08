# FrameVault — Repository Audit against Master Prompt v3.0

Date: 2026-12-08 · Audited commit: `484c053` · Requested by: Master Prompt v3.0, Part 32

> **Since this audit:** S2 is implemented on the backend. FV-047 (PDF text layer), FV-048 (TXT), FV-066 (PDF pages) and FV-068 (image-only detection) are now Verified; conflict C1 is resolved as recommended (D-018, accepted); C3 is resolved and C4 is partly resolved (migration 0004, D-019); FV-016 self-service registration is added for development only (D-020, accepted with conditions). **M4 (S1) is done:** the Next.js web shell is browser-verified with Playwright and axe-core, which meets the v3.0 exit gate for the Phase 1–2 upload-and-extract workflow. See `DEVELOPMENT_STATUS.md` for current status.

The master prompt (`FrameVault_Claude_Code_Master_Prompt_3000plus_Lines.md`, v3.0) replaces the earlier `Screenplay_Studio_Claude_Code_Master_Specification_3000.md` as the main specification. This audit compares the repository as it really is against v3.0. Status comes from code and test runs, not from plans.

Status legend:
- **Verified**: implemented, with passing tests against real Postgres.
- **Partial**: some of the topic is implemented and tested.
- **Docs only**: designed in `docs/`, with no code.
- **Not started**
- **Blocked**: waiting on an external input.

v3.0's exit gates require a **browser-demonstrated workflow**. No web UI exists yet, so no phase meets its exit gate yet, even where the backend is Verified.

---

## 1. Repository and architecture map

```
/                                   git repo, branch main, 2 commits (7aa06e6, 484c053)
├─ FrameVault_Claude_Code_Master_Prompt_3000plus_Lines.md   master prompt v3.0 (current)
├─ Screenplay_Studio_…_3000.md      earlier spec (kept for history; T-xxxx IDs)
├─ docs/                            15 Phase 0 documents + this audit
└─ services/api/                    Python 3.13 · FastAPI · SQLAlchemy 2 · Alembic · psycopg 3
   ├─ framevault/
   │  ├─ core/        settings (validated), UUIDv7, RFC 9457 errors, request IDs, JSON logging + redaction
   │  ├─ identity/    users, Argon2id, server-side sessions, CSRF/Origin, login throttle, workspaces, roles
   │  ├─ projects/    CRUD, optimistic concurrency, soft delete, workspace scoping
   │  ├─ audit/       append-only audit_events (DB trigger)
   │  ├─ ai/          LLMOrchestrator, Gemini + OpenRouter adapters, routing/budgets/policy (config/llm.toml), llm_calls ledger, consents
   │  ├─ storage/     write-once ObjectStore (LocalFS)
   │  ├─ ingestion/   DOCX safety checks, reading-order extraction, files/extractions API
   │  └─ jobs/        Postgres queue (SKIP LOCKED, leases), worker, jobs API
   ├─ migrations/     0001 identity/projects/audit · 0002 llm ledger/consents · 0003 files/jobs/extraction
   ├─ config/llm.toml provider, model, route, budget and data-policy configuration
   └─ tests/          pytest against the real framevault_test database
```

There is **no `apps/web`** (no frontend), **no CI** and **no deployment configuration**.

Runtime dependencies:
- API process: `uvicorn framevault.main:create_app --factory`.
- Worker process: `python -m framevault.cli worker`.
- Postgres 18.4 on port 5433.
- The LLM providers, over HTTPS.

## 2. Environment and baseline (checked 2026-12-08)

| Item | Finding |
|---|---|
| OS | Windows 11. Python 3.13.5 (venv `services/api/.venv`). Node 24.14.1, npm 11.11 |
| PostgreSQL | Own cluster on **5433** (not a Windows service; it was stopped after a reboot and was started for this audit). The unrelated PG18 service on 5432 is not used |
| Docker / Redis / ClamAV | **Not installed** (`docker`, `redis-server` and `clamscan` are all missing) |
| Tests | `.venv\Scripts\python -m pytest` → **142 passed, 2 skipped** (the skips are the opt-in live LLM tests) |
| Lint | `ruff check framevault tests` → **clean** |
| Type check | `mypy framevault` → **4 errors**, all type-checker-only: 2× `Result.rowcount` (it works at runtime on `CursorResult`) and 2× a `dict.get` overload on a Literal key in `ai/policy.py` and `ai/router.py`. There is no runtime impact, but they should be fixed so mypy can be a CI gate |
| Migrations | 0001–0003 each pass upgrade → downgrade → upgrade, and `alembic check` reports no drift |
| Running app | The API started on :8011. `/readyz` → `{"status":"ready"}`, and `/api/v1/openapi.json` was served (26 KB) |
| Git | Everything is committed. There is no remote |

## 3. Feature status matrix (v3.0 areas, FV IDs)

| Area (FV range) | Status | Evidence / what exists | Main gaps against v3.0 |
|---|---|---|---|
| Product & strategy (001–015) | Docs only | `PRODUCT_REQUIREMENTS.md`, `DECISION_LOG.md` (D-001…D-016) | Success metrics are not instrumented |
| Accounts & workspaces (016–030) | **Partial** | 018 authentication, 020 session security, 022 workspace creation, 023 membership, 025 roles, 026 switching (`X-Workspace-ID`): Verified (`test_auth.py`, `test_projects.py`) | 016 registration (CLI only, as decided), 017 email verification, 019 password reset, 024 invitations, 028–030 deletion and export: not started |
| Projects & navigation (031–045) | **Partial** | 031 create, 035 delete (soft, confirmed), 038 metadata, 044 ownership: Verified | Dashboard, archive and restore, duplication, templates, search, filters, tags, activity feed: not started |
| Document ingestion (046–060) | **Partial** | 046 DOCX, 053 MIME/signature, 054 size limits, 056 ZIP bombs, 057 macros, 058 encrypted files, 059 raw preservation (write-once, SHA-256), 060 duplicates: Verified (`test_files_api.py`, `test_docx_ingestion.py`) | **047 PDF, 048 TXT, 049 RTF: not started (conflict C1)**. 050 multiple uploads, 051 progress, 052 cancellation: not started. **055 malware scanning: not started (no scanner installed)** |
| Text extraction (061–075) | **Partial** | 061 reading order, 062 paragraphs, 063 headings, 064 tables (including nested), 065 Unicode/NFC, 067 DOCX source blocks, 070 warnings, 072 retries, 073 extractor versioning, 074 checksums: Verified | **Original text vs normalised text is not stored separately (C3)**. 066 PDF pages, 068 image-only detection, 069 OCR: not started. 071 preview and correction: API only, no UI. 075 document versioning: duplicates are handled, but there is no "new version of the same story" link |
| Story understanding (076–090) | Not started | Orchestrator routes `story_extraction` and `entity_recognition` exist | Everything. Real stories are **blocked** by the provider tier (see §6) |
| Story Bible (091–105) | Docs only | `AI_ML_RAG_SPECIFICATION.md`, ERD summary | — |
| Story diagnostics (106–120) | Not started | — | — |
| Structure planning (121–135) | Docs only | Scene-plan tables are sketched in DB spec §3 | — |
| Screenplay generation (136–150) | **Partial (infrastructure only)** | 136 orchestration layer: Verified (contract tests plus a live Gemini call) | Prompts, schemas, scene generation: not started. **Blocked** without an OpenRouter key |
| Multilingual writing (151–165) | Partial (ingestion only) | Telugu, Hindi and code-mixed text survive extraction, with script detection | Generation, transliteration, translation, glossary: not started. Fluent reviewers are needed |
| Reference corpus & rights (166–180) | Docs only | `CORPUS_AND_DATA_RIGHTS_POLICY.md` (D-013) | Registry tables and code: not started. Counsel input is needed |
| Screenplay parsing (181–195) | Not started | — | Gold dataset needed |
| RAG & retrieval (196–210) | Docs only | A `retrieval_context` slot is designed (D-008) | pgvector is not installed. Nothing is implemented |
| LLM orchestration (211–225) | **Mostly verified** | 211 abstraction, 212 Gemini (live), 213 OpenRouter (contract only), 215 model registry, 216 routing, 217 fallback, 219 structured output, 220 streaming (contract), 221 tokens, 222 cost, 223 rate limits, 224 retries: Verified | **214 direct Anthropic adapter: not started.** Claude is reachable only through OpenRouter (C5). **218 capability registry**: model entries carry tiers but not capabilities. **225 prompt versioning: not started** (no prompts exist yet) |
| Screenplay editor (226–240) | Not started | — | Needs the frontend |
| Continuity & fidelity (241–255) | Docs only | — | — |
| Formatting & export (256–270) | Docs only | `SCREENPLAY_DOMAIN_AND_FORMATTING_SPEC.md` (D-007 profiles) | No renderer |
| Director workspace (271–285) | Not started | — | Phase 9 |
| Production planning (286–300) | Not started | — | Phase 10 |
| Collaboration & versions (301–315) | Not started | Roles exist (owner, editor, reviewer, viewer) | Comments, approvals, versions, sharing links |
| Security & privacy (316–330) | **Partial** | 316 threat model (docs), 320 and 321 secrets server-side only, 322–324 isolation and scoping (Verified, with mutation tests), 325 audit, 327 upload security: Verified. 326 rate limiting covers login only | 318 and 319 encryption: deployment-dependent and not set up. 328 prompt-injection defence: not started (no prompts yet). 329 and 330 retention and deletion: not started |
| Backend & database (331–345) | **Verified** | 332–341, 343 (optimistic concurrency), 344 job queue, 345 idempotency: Verified | 342 Row-Level Security: deferred (planned as defence in depth). Jobs lack the v3.0 fields (C4) |
| Frontend & design system (346–360) | **Not started** | `UI_UX_SPECIFICATION.md` | Everything. This is now the critical path, because no phase can pass its exit gate without it |
| Testing & evaluation (361–375) | **Partial** | 361–364, 367: Verified (142 tests, authorization matrix, malicious upload fixtures) | 365 and 366 end-to-end and browser tests: no UI yet. 368–375 AI evaluations: not started |
| Operations & deployment (376–390) | **Partial** | 376 local development, 377 Windows support, 378 configuration, 386 structured logs: Verified. The runbook exists | Staging and production, CI/CD, backup and restore drills, metrics, tracing, job monitoring: not started. Hosting is undecided (D-009) |
| Analytics & feedback (391–405) | Not started | The `llm_calls` ledger covers 397, 398 and part of 399 | — |
| Accessibility & localization (406–420) | Partial | 416 Unicode normalisation: Verified at ingestion | UI-dependent items: not started |
| AI safety & documentation (421–435) | Docs only | Data-use gate in the orchestrator (Verified) | Model cards, disclosure UI and so on |

**Summary:**
- The backend foundation, LLM orchestration and DOCX ingestion are solid and tested.
- The product has **no user interface**.
- **No AI story feature** exists yet.
- Everything from Story Bible onwards is design only.

## 4. Conflicts between v3.0 and existing decisions

| # | Conflict | v3.0 says | Repository and decisions say | Recommendation |
|---|---|---|---|---|
| C1 | Accepted file types | DOCX, PDF, TXT and RTF "initially" (Part 8; FV-046–049) | FR-ING-1: **DOCX only** in the MVP, with PDF and OCR later. The code rejects PDF and RTF | **Add TXT now** (cheap and low-risk: UTF-8 or BOM detection, NFC, paragraphs split on blank lines). **Add PDF with a text layer next**, using page references (FV-066) and image-only detection (FV-068) with an "OCR needed" message. **Defer RTF** until a user needs it (its parsers are weak and it is a risky format). Update FR-ING-1 |
| C2 | Requirement IDs | "FV-001 through FV-300", "300 topics" | The traceability table uses the old spec's T-0001…T-2991 | Adopt the **FV IDs** in the traceability table and keep a T→FV mapping column. **Note:** v3.0 actually defines **435** topics (FV-001…FV-435, 29 areas × 15). Its "300" wording is internally inconsistent; treat all 435 as in scope |
| C3 | Original vs normalised text | "Keep normalized text separate from original text" (Part 9) | `extracted_blocks.text` stores **only** the NFC-normalised text. Original bytes are kept in storage | Add an `original_text` column (pre-NFC; null when identical, to save space) through migration 0004. Bump the extractor to 1.1.0. Small change |
| C4 | Job record fields | started and finished timestamps, input version refs, progress metadata, cancellation request (Part 26) | `jobs` has status, attempts, lease, created_at and updated_at only. There is no `cancelled` transition path | Migration 0004: add `started_at`, `finished_at`, `progress jsonb`, `cancel_requested_at`, `input_refs jsonb`. Add `POST /jobs/{id}/cancel`. The worker checks for cancellation between steps |
| C5 | Anthropic | "Anthropic adapter readiness" (FV-214) as an optional provider | D-016: Claude only through OpenRouter. No direct adapter | Keep D-016. Satisfy FV-214 with an **adapter stub plus contract tests behind a disabled config flag**, so enabling it needs only a key. Low priority |
| C6 | "Done" definition | Exit gate needs a **browser-demonstrated** workflow | `DEVELOPMENT_STATUS.md` marks M2, M3 and M5 as ✅ on API tests | Re-label these "**backend verified · browser pending**" until the M4 UI exists |
| C7 | Malware scanning | "Use malware scanning where available" (FV-055) | Not implemented. ClamAV is not installed | Add a `Scanner` interface with a `NoopScanner` that records `scan_status = "not_scanned"` honestly, and a ClamAV implementation used when `clamd` is configured. Keep the scan status separate from the upload and extraction status, as v3.0 requires |
| C8 | Old spec file | — | Both spec files are in the repository | Keep the old spec for history. Mark v3.0 as authoritative in README and the decision log (D-017) |

## 5. Risk register

| ID | Risk | Likelihood | Impact | Mitigation / owner |
|---|---|---|---|---|
| R1 | **Privacy:** confidential stories sent to the free-tier Gemini key (inputs may be reviewed or used) | Prevented by code | Critical | The data-use gate blocks it (Verified). It stays blocked until billing is enabled or an OpenRouter key with ZDR is added. Owner: product owner |
| R2 | **Leaked key:** the Gemini key was pasted into chat earlier | Has happened | High | **Rotate the key.** Owner: product owner |
| R3 | **Copyright:** corpus built from un-cleared scripts (IMSDb and similar) | Medium | Critical | D-013 policy: per-title rights gates, no bulk crawling. Counsel review before Phase 8 |
| R4 | **Model cost:** a full screenplay is ~60–120 scenes × several calls, plus repairs and fallbacks | Medium | High | Per-day and per-workspace budgets exist (placeholder $10 and $5). Add a per-screenplay cost estimate before generation (FV-399) |
| R5 | **Model quality:** routing is provisional, and screenplay quality per model has not been evaluated | High | High | M13 evaluation harness and gold stories before committing routes. Never silently downgrade (Verified) |
| R6 | **Model availability:** free routes vanish, and models are renamed or retired (404 "no longer available" already seen) | High | Medium | Config-driven routing with fallbacks (Verified). Add a periodic capability and health check |
| R7 | **Parsing:** DOCX extras (text boxes, footnotes) are not extracted, and PDF layouts vary | Medium | Medium | Warnings make gaps visible (Verified). Add opt-in text-box extraction if writers use them. Use a PDF image-only detector |
| R8 | **Formatting:** pagination, MORE/CONT'D and Indic font shaping in PDF are hard to get right | High | High | Deterministic renderer, golden-file tests and font-coverage checks. Indian profiles calibrated from the owner's sample scripts |
| R9 | **Scope:** 435 topics × 10 facets across 11 phases | Certain | High | Strict vertical slices. Phases 9–11 stay out of the MVP (D-014). The MVP is the 8-step journey |
| R10 | **Operations:** the Postgres cluster is not a service and stops on reboot. There are no backups and no CI | High (dev) | Medium | Register the cluster as a service or add a start script. Add GitHub Actions CI (pytest, ruff, mypy) once there is a remote. Hosting is open (D-009) |
| R11 | **Prompt injection** from uploaded stories into generation prompts | Medium | High | Delimited untrusted-data sections, output schema validation and checks for new entities (designed). Must ship with the first prompt |
| R12 | **Worker resource exhaustion** from hostile documents | Low | Medium | ZIP and XML limits (Verified). OS-level memory and time limits are still to do (T5) |

## 6. Recommended smallest next vertical slice

**Slice S1: "Upload a story and see it", in the browser.** This is M4 together with the C3/C4 backend fixes.

1. **Backend (small):**
   - Migration 0004: `extracted_blocks.original_text` (C3); job `started_at`, `finished_at`, `progress`, `cancel_requested_at` (C4).
   - `POST /jobs/{id}/cancel`.
   - Fix the 4 mypy errors.
2. **Frontend:** create `apps/web` with Next.js (App Router), TypeScript, and types generated from OpenAPI. Pages:
   - login;
   - project list and create;
   - project page with DOCX upload, live job status (polling) and retry;
   - an extracted-text view: blocks in order with paragraph numbers, kind and script badges, the warnings panel, and the note "DOCX has no page numbers".
3. **Tests:** Playwright end-to-end tests for login → create project → upload fixture → see blocks → malicious file shows a clear error. Include a keyboard-only pass and an axe accessibility check.
4. **Exit:** the browser workflow is demonstrated. That satisfies the v3.0 exit gate for Phases 1 and 2 (DOCX), and the status labels can be upgraded.

Then:
- **S2:** TXT plus PDF text-layer ingestion with page references and image-only detection (C1).
- **S3:** Story extraction to Story Bible draft (M6) on synthetic fixtures, which is runnable on real stories once R1 is resolved.

## 7. Blocking decisions (with recommended defaults)

| Decision | Blocks | Recommended default |
|---|---|---|
| D-017: v3.0 is authoritative, and FV IDs replace T IDs | Traceability | **Accept** |
| D-018: file-type scope (C1) | S2 | **DOCX + TXT + PDF (text layer)**; RTF deferred |
| Paid AI access (enable Gemini billing **or** add an OpenRouter key with ZDR) | Any AI work on real stories (S3+) | OpenRouter with ZDR/no-training account settings, so one key covers both task groups |
| Rotate the Gemini key | Security hygiene | Do it now |
| Frontend stack | S1 | **Next.js + TypeScript**, as already designed in TECHNICAL_DESIGN. No new decision is needed unless the owner objects |
| Daily budgets | Generation | Keep $10 global and $5 per workspace until evaluation data exists |
| Hosting (D-009) | Release only | Not blocking now |
| Malware scanner (C7) | Release | Noop scanner with honest status in dev; ClamAV before any multi-user deployment |

## 8. Commands

Start the database after a reboot (PowerShell):
```
& "C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe" -D "$env:LOCALAPPDATA\FrameVault\pgdata" -l "$env:LOCALAPPDATA\FrameVault\postgres.log" start
& "C:\Program Files\PostgreSQL\18\bin\pg_isready.exe" -h localhost -p 5433
```

API setup and checks (from `services/api`):
```
python -m venv .venv; .venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\alembic upgrade head
.venv\Scripts\python -m pytest                       # 142 passed, 2 skipped
ruff check framevault tests                          # clean
mypy framevault --ignore-missing-imports             # 4 known typing errors (see §2)
```

Run locally (two terminals):
```
.venv\Scripts\uvicorn framevault.main:create_app --factory --reload --port 8000
.venv\Scripts\python -m framevault.cli worker
```

Create a user: `.venv\Scripts\python -m framevault.cli create-user --email you@example.com --name "Your Name"`. API docs: http://localhost:8000/api/v1/docs
