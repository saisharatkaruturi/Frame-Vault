# FrameVault — Development Status

Last updated: 2026-12-08 · Done: M0, M1, M2, M3, M4 (web shell), M5, S2 · Next: **job progress and cancel, then M6**

> **Master Prompt v3.0 exit gates require a browser-demonstrated workflow.** Since M4 (2026-12-08), the Phase 1–2 workflow runs in a real browser against the real API, worker and database: sign up or sign in → create a project → upload DOCX, PDF or TXT → watch extraction → read the extracted text. Playwright and axe-core check it on every run (see M4). M5 has no browser surface yet. See [`REPOSITORY_AUDIT.md`](REPOSITORY_AUDIT.md) for the full status matrix, conflicts and risks.

"Verified" means the behavior is exercised by passing automated tests against the real local PostgreSQL test database. "Live-verified" means it was also exercised against the real external service.

## Implemented and verified

### M0: Repository and environment ✅
- git initialized (`main`), with a `.gitignore` covering secrets, local databases, `storage/`, uploads, exports, generated output, `.venv` and `node_modules`. **Nothing is committed yet.**
- A dedicated PostgreSQL 18.4 cluster on `localhost:5433` (`framevault_dev`, `framevault_test`). See RUNBOOK §2.

### M1: Backend foundation ✅
Settings validated at startup; UUIDv7 IDs; RFC 9457 errors that never echo input; request IDs; JSON logging with redaction; `/healthz` and `/readyz`; Alembic migrations 0001–0004 (each passes upgrade, downgrade and upgrade again, and `alembic check` reports no drift); database sessions forced to UTC.

### M2: Identity and projects ✅
Argon2id passwords; hashed server-side sessions; CSRF and Origin checks; login throttling; project CRUD with optimistic concurrency and confirmed soft delete; workspace isolation (404 across workspaces); role matrix; append-only audit log (DB trigger); admin CLI for creating users.

### M3: Story upload and extraction ✅
- `framevault/storage/`: write-once `ObjectStore` (`LocalFSStore`). Originals are keyed `objects/{workspace}/{file_id}`, never by filename, and stored read-only. Keys are validated against path traversal.
- `framevault/ingestion/`:
  - Safety checks (FR-ING-2/3/4) read only the ZIP directory before anything is decompressed:
    - content sniffing, not the extension;
    - macro rejection (`vbaProject.bin` or a macro-enabled content type);
    - encrypted OOXML and encrypted ZIP entries;
    - legacy `.doc` and RTF rejected as unsupported (PDF and plain text go to their own handlers; see S2);
    - ZIP-bomb limits on entry count, total declared size and per-entry ratio.
    - The extractor also caps the bytes it actually decompresses, because declared sizes can lie.
  - The XML parser does not resolve entities, load DTDs or use the network. Any `DOCTYPE` is refused, which rules out XXE and billion-laughs payloads.
  - Extraction (FR-ING-6/7/8) follows reading order:
    - Paragraphs and table cells are interleaved as they appear, including nested tables, content controls and `mc:AlternateContent`.
    - Each block records seq, paragraph index, kind (paragraph, heading, list item or table cell), style name, table ref, NFC text, ISO 15924 scripts and a language guess. Only single-script Indic text gets a guess; Latin text gets none, because it may be romanized Telugu or Hindi.
    - Content that is not read produces a warning instead of being dropped silently: text boxes, tracked changes (insertions are kept and deletions left out), footnotes, endnotes, comments, headers and footers, embedded objects, and non-hyperlink external relationships (never fetched).
  - SHA-256 over the raw bytes. Uploading identical bytes to the same project returns 200 with the existing file and job, and a concurrent duplicate is handled.
  - `stored_files` and `extracted_blocks` reject every UPDATE (DB trigger).
- `framevault/jobs/`: Postgres queue using `FOR UPDATE SKIP LOCKED`.
  - A job is enqueued in the same transaction as its file row.
  - Leases expire, so a crashed worker's job is re-run.
  - Completion is conditional on still holding the lease, and handler writes commit atomically with it.
  - Unexpected errors back off exponentially and then fail with `internal`. Error text never includes the exception message, which could contain story content.
  - User retry is allowed only from `failed` or `needs_attention`.
  - Worker: `python -m framevault.cli worker [--once]`.
- Endpoints, as in DATABASE_AND_API_SPEC §4:
  - Upload and file reads: `POST/GET /projects/{id}/files`, `GET /files/{id}`, and `/files/{id}/content` (an attachment, audited, `nosniff`).
  - Extractions: `GET/POST /files/{id}/extractions` and `GET /extractions/{id}/blocks` (cursor pagination by seq).
  - Jobs: `GET /jobs/{id}` and `POST /jobs/{id}/retry`.
  - Writes need the owner or editor role. Other workspaces get 404, and so do soft-deleted projects.
  - `Idempotency-Key` is supported, and reusing a key for a different file returns 409.
- An empty document (no body text) ends as `needs_attention` / `extraction.empty`.

**Evidence:** `tests/test_docx_ingestion.py` (20) and `tests/test_files_api.py` (21), using fixtures generated in `tests/docx_fixtures.py`:
- Story fixtures: EN, TE, HI and code-mixed text.
- Malicious and edge-case fixtures: `.docm` renamed, encrypted, legacy `.doc`, truncated, PDF renamed, ZIP bomb, XXE, broken XML, empty, text boxes, footnotes and tracked changes.
- Mutation checks: removing workspace scoping on files, removing the lease check on completion, allowing DTDs, and skipping the `vbaProject` check each made at least one test fail. All were restored afterwards.

### S2: PDF and plain-text stories (D-018, accepted) ✅ backend · browser verified (M4)
- `framevault/ingestion/formats.py`: one registry of formats (DOCX, PDF, TXT). The type is detected from content, stored as `detected_type`, and used for checks, extraction and the download MIME type. Adding RTF later means adding one entry.
- **PDF** (`pdf.py`, `pypdf`): page count cap (`FV_UPLOAD_MAX_PDF_PAGES`, default 2000); owner-password-only PDFs open, password-protected ones are rejected; damaged files are rejected as corrupt. Every block records its real `page_number` (FV-066). Paragraphs are rebuilt from layout-mode lines (blank lines, short sentence-ending lines, hyphen joins). Pages with no text are listed in a `pages_without_text` warning; a PDF with no text at all ends in `needs_attention` / `extraction.image_only` with an "OCR is not available yet" message (FV-068). JavaScript, auto-actions and attachments are reported, never run.
- **TXT** (`plain_text.py`): UTF-8 (BOM optional) or UTF-16 with BOM; anything else, or binary control characters, is rejected instead of guessed, so Telugu and Hindi are never mis-decoded. Paragraphs split on blank lines, or one per line when there are none.
- Blocks keep `original_text` when NFC normalisation changed it (audit C3). Jobs record `started_at` / `finished_at` (C4, partly). Extraction runs report `provenance` = `page` for PDF and `paragraph` otherwise. Job type renamed `extract_docx` → `extract_text` (migration 0004 migrates existing rows; upgrade, downgrade, upgrade and `alembic check` pass).

**Evidence:** `tests/test_formats.py` (21: detection by content, rejections, page cap, page numbers, owner-password PDF, empty pages, image-only, paragraph rebuilding, TXT encodings, PDF and TXT end to end through the API and worker), `tests/test_files_api.py` (25, now including encrypted and renamed PDFs). `ruff check` and `mypy` clean.

### Self-service sign-up (D-020, accepted with conditions) ✅ backend · browser verified (M4)
- `POST /api/v1/auth/register` creates the user and a personal workspace and signs in. Origin-checked, rate-limited per IP, 409 on an existing email.
- `FV_REGISTRATION_ENABLED` switches it off. **Development only:** any public deployment must keep it off until email verification and production-grade abuse protections exist. The admin CLI still creates users.

**Evidence:** `tests/test_auth.py` (18, including 3 sign-up tests: success, duplicate/short password/blank name/disabled, foreign Origin and rate limit).

### M4: Web application shell ✅ browser verified
`apps/web`: Next.js 16 (App Router, `cacheComponents`), React 19, TypeScript. API types are generated from the backend's OpenAPI document (`openapi.json` → `src/lib/api-schema.d.ts`). There is no UI library: plain CSS uses the UI_UX §5 tokens, with light and dark themes.
- **Connection:** the browser only talks to the Next.js origin, which proxies `/api/v1/*` to FastAPI (`next.config.ts` rewrites). Session and CSRF cookies are first-party; unsafe requests send `X-CSRF-Token` from the `fv_csrf` cookie. Every screen calls the real API; nothing is mocked or simulated in the browser.
- **Screens:**
  - **Sign in and Create account:** field errors, server errors with a copyable request ID, and a safe `?next=` return (relative paths only).
  - **Projects dashboard:** empty state, paginated list.
  - **New project:** title, logline, languages, format profile, paper size, preservation mode.
  - **Project area:** a left rail with Overview, Story and Settings.
  - **Overview:** pipeline (Upload is live; later steps say "Not available yet"), next-step card, project facts.
  - **Story:** drag-and-drop or keyboard upload with real byte progress and **Cancel** (aborts the request; nothing is stored). Duplicate uploads are recognised. A file panel shows facts, live job status (polled every 1.5 s while queued or running; announced via `aria-live`), the error explanation, **Retry** for failed jobs, **Extract again**, and **Download original**.
  - **Extracted text viewer:** blocks in reading order with page numbers (PDF) or paragraph numbers (DOCX and TXT, explained on screen), kind tags, Telugu, Devanagari or mixed-script tags, `lang` attributes for Indic text, a "Normalised" tag when NFC changed the text, the warnings panel, earlier extraction runs, and "Show more" paging.
  - **Settings:** edit with optimistic-concurrency conflict message; delete with typed-title confirmation.
- **API addition:** `FileOut.latest_job` (newest extraction job per file, one query for the list), so the UI can resume watching a job after a reload (`test_files_api.py`).
- **Accessibility:** skip link, visible focus rings (including the visually hidden file input's button), labelled regions, `aria-current` navigation, no meaning by colour alone, `prefers-reduced-motion`.

**Evidence:** `apps/web/e2e/workflow.spec.ts`, run with `npm run test:e2e` → **9 passed** (2026-12-08). These tests drive Chromium against a production build, the real FastAPI app, a job worker and a freshly reset `framevault_e2e` database (`services/api/scripts/e2e_server.py`). They cover:
- **Sign-in flow:** redirect to sign-in and back to the requested page; wrong password; registration validation and duplicate email.
- **Full DOCX workflow:** 12 blocks, Telugu with `lang="te"`, NFC text, Overview shows Upload done, dashboard lists the project.
- **PDF and TXT:** PDF page numbers and plain-text upload.
- **Rejections:** macro-enabled file rejected with nothing stored; scanned PDF explained, with no pointless retry.
- **Duplicates:** a second upload of the same bytes is recognised.
- **Settings:** save, and delete with typed confirmation.
- **Keyboard only:** sign up, create a project and reach the file picker using only Tab and Enter.
- **Accessibility:** axe-core WCAG 2.2 A/AA checks on 9 screens and states, with **zero violations allowed**.

`npm run lint`, `npm run typecheck` and `npm run build` are clean.

### M5: LLM orchestration layer (D-016) ✅ (OpenRouter live check pending)
- `framevault/ai/`:
  - `LLMOrchestrator`: task routing; data-use policy gate; budgets; daily quotas; retries with exponential backoff; cross-provider fallback; no silent downgrade on final-generation tasks; structured-output validation plus one repair turn; streaming with no output splicing.
  - `GeminiProvider` and `OpenRouterProvider`.
  - Usage ledger table `llm_calls` (no content stored) and the project consents table.
- Routing, budgets and data policies are in `services/api/config/llm.toml` and can be changed without code changes.
- API endpoints:
  - `GET /api/v1/ai/status`: tiers, policy blocks, routes, spend and requests today.
  - `GET/POST/DELETE /api/v1/projects/{id}/ai-consents`.
- **Live-verified with Gemini (synthetic text only):**
  - The key works.
  - A structured-output call through the orchestrator succeeded: `gemini-3.5-flash-lite`, 884 ms, tokens and cost recorded.
  - A confidential Story Bible request was refused *before* any network call, because the key is free tier.
  - Real provider behavior that the code now handles: 503 "high demand", read timeouts, 404 "model no longer available to new users", daily free-tier 429s with a `retryDelay` of about 22 hours, served model different from the requested one, and large thinking-token counts.
- **Not live-verified:** OpenRouter. There is no key yet. Its adapter is covered by contract tests built from OpenRouter's documented format only.

**Evidence (M5 at the time):** 101 passed. **Whole suite now (2026-12-08):** `.venv\Scripts\python -m pytest` → **170 passed, 2 skipped** (the skips are the opt-in live tests). `FV_RUN_LIVE_LLM=1 pytest tests/test_ai_live.py` → **2 passed**.
- Mutation checks: disabling workspace scoping or CSRF made 2 tests fail. Disabling the data-use gate and the no-downgrade rule made 7 tests fail. All were restored afterwards.

## Not run / not yet verified
- OpenRouter live calls (no key). Gemini streaming live (covered only by contract tests).
- No CI, no load tests. Browser tests run on Chromium only (no Firefox or WebKit run yet), and none run at the narrow layout widths.
- Model `quality_tier` values and the routing choices are **provisional**. Screenplay quality per provider has not been evaluated yet (M13).
- Direct-Gemini prices in `llm.toml` are estimates taken from OpenRouter's listing, except `gemini-3.5-flash-lite`, which is an unverified conservative guess.

## Known limitations
- Login throttling, provider cooldowns and observed-tier state are held in process memory. They are per process and reset on restart.
- The dev Postgres cluster is not a Windows service; start it after a reboot (RUNBOOK §2).
- Uploads are spooled and checked inside the API process. The worker has no OS-level memory or CPU limits yet (threat T5 asks for them). The ZIP and XML limits bound the work, but a separate sandboxed process is still to do.
- PDF paragraph rebuilding is a heuristic. Multi-column layouts, screenplay-formatted PDFs and unusual fonts may split or merge paragraphs; there is no OCR for scanned pages.
- Every extraction run records the DOCX extractor's version number, whatever the format. Give each format its own version before changing any extractor.
- Self-service sign-up is on by default for development. There is no email verification and abuse protection is a per-process, per-IP limit. **Any public deployment must set `FV_REGISTRATION_ENABLED=false`** (D-020 condition).
- Text-box, footnote and header text is reported in warnings but not extracted. Story Bible evidence covers body text only.
- Fixtures are built by `services/api/tests/docx_fixtures.py`, not the `fixtures/build/` folder the test plan names.
- Web: Next.js 16 keeps recently visited pages mounted but hidden (`cacheComponents`). Tests must use role-based or visible-only locators.
- Web: no workspace switcher (the first workspace is used; nobody has more than one yet), no password reset, and no email verification.
- Web: job progress is a status, not a percentage. Cancelling a queued or running extraction is not possible yet (D-019 remainder); upload cancel works.
- Starlette warns that using `httpx` with TestClient is deprecated (harmless).
- The dev database holds a smoke-test user and project (safe to delete).

## Current AI availability (important)
| Task group | Primary | Status today |
|---|---|---|
| Story understanding (extraction, Story Bible, scene breakdown, continuity, summaries) | Gemini | **Blocked for real stories.** The Gemini key is free tier, and Google's Unpaid Services terms allow human review and product use. The OpenRouter fallback has no key. |
| Scene generation, dialogue refinement, evaluation | OpenRouter | **Unavailable** until an OpenRouter key is added. Fallback to Gemini Pro is also blocked (free tier). |
| Synthetic or non-confidential checks | Gemini | Working |

## Remaining blockers and inputs needed
| Needed for | Item | From |
|---|---|---|
| Any AI work on real stories | **Either** enable Cloud Billing on the Gemini key's Google Cloud project and then set `account_tier = "paid"` in `llm.toml`, **or** add an OpenRouter key | Product owner |
| Scene generation | `FV_OPENROUTER_API_KEY` in `services/api/.env`, added locally (not pasted in chat), and preferably an OpenRouter account with ZDR / no-training privacy defaults | Product owner |
| Security hygiene | **Rotate the Gemini key.** It was pasted into chat, so it exists in the conversation transcript | Product owner |
| Budgets | Confirm the daily limits (placeholders: $10 global, $5 per workspace) | Product owner |
| M6 evaluation | Your own stories as private evaluation material, or synthetic fixtures | Product owner |
| M11 | Sample Indian scripts or a house style | Product owner |
| Quality | Fluent Telugu and Hindi reviewers | Product owner |
| M14 | Rights review process and the first licensed, CC or permissioned sources | Product owner + counsel |
| Release | Hosting choice (D-009) | Product owner |

## Next (in order)
1. **Rest of C4 (D-019):** job `progress`, `cancel_requested_at` and a cancel endpoint, plus a Cancel action in the Story screen; the `Scanner` interface with an honest `not_scanned` status.
2. **CI:** run pytest, ruff, mypy, web lint, typecheck and build, and the Playwright suite on every push.
3. **M6:** Story Bible through the orchestrator. It can be built and tested on synthetic fixtures now; running it on real stories needs the blocker above resolved.
