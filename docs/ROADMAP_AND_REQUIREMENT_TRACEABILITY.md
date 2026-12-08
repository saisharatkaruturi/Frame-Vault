# FrameVault — Roadmap and Requirement Traceability

Status: v0.2 · Last updated: 2026-12-08 · Reflects decisions D-002, D-005, D-007, D-008, D-012, D-013 and D-014.

## 1. Milestones

Every milestone is small and testable. A milestone is **Done** only when its behavior has been exercised by passing tests against real infrastructure: real Postgres, and the real provider for AI milestones, with mocks used only for unit tests and labelled as such.

| # | Milestone | Scope | Exit evidence |
|---|---|---|---|
| **M0** | Repo & environment | git, `.gitignore`, local Postgres 16, Python env | DB reachable; `pytest` runs |
| **M1** | Backend foundation | Config validation, DB, migrations, error contract, request IDs, logging redaction, health checks | Migration up and down on real PG; health tests |
| **M2** | Identity & projects | Users, sessions, workspaces, project CRUD, server-side authz | Authorization matrix tests |
| **M3** | Story upload & extraction | DOCX validation, checksum, immutable storage, job queue, ordered extraction with provenance | Malicious-fixture tests; extraction tests (EN/TE/HI/mixed) |
| **M4** | Web shell | Next.js app: login, projects, upload, extraction preview, job status | Playwright E2E |
| *Foundation complete: not the MVP (D-014)* | | | |
| **M5** ✅ | AI orchestration layer (D-016) | Gemini + OpenRouter providers, task routing (TOML), data-use gate and consents, retries/backoff, fallback without silent downgrade, structured-output validation and repair, streaming, usage/cost ledger, budgets and daily quotas, status API | Contract tests, orchestrator tests on real PG, live Gemini check; **OpenRouter live check pending a key** |
| **M6** | Story understanding & Story Bible | Extraction with evidence, fact/inference, consolidation, user corrections, approval, versions | Gold extraction eval on fixtures |
| **M7** | Scene blueprint | Beat → scene mapping, merge/split/reorder, approval gate | Beat-coverage tests |
| **M8** | Scene generation (prompt-only baseline) | Per-scene generation, locked dialogue, strict-mode checks, `retrieval_context` slot (empty) | Fidelity eval; locked-dialogue diff 100% |
| **M9** | Fidelity & continuity | Character identity and knowledge, timeline, location, beat coverage, setup/payoff; issue review | Continuity challenge fixtures |
| **M10** | Editor, locks, versions | Structured editor, autosave, conflicts, scene/element regeneration | E2E + concurrency tests |
| **M11** | Profiles & pagination | Profile system (Hollywood + configurable Indian base), deterministic paginator, title page | Pagination unit tests; page-count comparisons |
| **M12** | DOCX/PDF export + validation | Renderers, font coverage, reopen validation, visual regression (Latin/Telugu/Devanagari) | Export validation suite |
| **★ MVP** | Full journey (D-014 steps 1–8) | | End-to-end run on gold stories; release gates G1–G7 |
| **M13** | Baseline evaluation | Measured quality of prompt-only generation on the evaluation set, **per provider/model** (decides final D-016 routing) | Evaluation report (input to routing and M16) |
| **M14** | Source registry & rights workflow | Sources, per-permission records, review queue, takedown propagation, private project references (Option B) | Rights-gate tests; takedown test |
| **M15** | Corpus ingestion & parsing | Screenplay parser (rule baseline → ML if better), metadata/taxonomy, dedupe, chunking | Parser P/R/F1 on rights-clean gold set |
| **M16** | Hybrid retrieval & RAG integration | FTS + pgvector, RRF, rights filters, scope isolation, retrieval into M8's slot | nDCG/recall; A/B against the M13 baseline |
| **M17** | Narrative analytics | Descriptive analytics with sample sizes and uncertainty | Reviewed reports |
| **M18+** | Indian profile calibration (from owner samples), collaboration, admin dashboards, PDF/OCR ingest, hardening | | Per feature |

### Designed in from the start for reference intelligence (D-008)
- `framevault.retrieval.Retriever` interface. Its first implementation is `NullRetriever`, which returns an empty context. The generation orchestrator always calls it and records the retrieval set ID, so RAG becomes a drop-in addition.
- The database schema reserves the `scope` (`corpus` | `project`) concept in its design. The rights model is documented now and implemented in M14.
- Every generation run records `retrieval_set_id` (null for the baseline), so evaluations can compare runs with and without RAG.

## 2. Traceability (topic level)

Status values: `—` not started, `P` planned, `IP` in progress, `D` done (verified by tests listed).

| Topic (spec items) | Title | FrameVault req | Milestone | Status |
|---|---|---|---|---|
| T-0001..0091 | Product & strategy | PRODUCT_REQUIREMENTS | M0 | IP |
| T-0101..0191 | User experience | UI_UX_SPECIFICATION | M4, M10 | P |
| T-0201..0291 | Corpus governance | CORPUS policy | M14 | P |
| T-0301 | Validate signatures/MIME | FR-ING-2 | M3 | D |
| T-0311 | Size limits | FR-ING-4 | M3 | D |
| T-0321 | Checksum | FR-ING-5 | M3 | D |
| T-0331 | Immutable original | FR-ING-5 | M3 | D |
| T-0341 | Reading-order extraction | FR-ING-6 | M3 | D |
| T-0351 | Paragraph provenance (page N/A for DOCX) | FR-ING-7 | M3 | D |
| T-0361, T-0371 | OCR | — | M18+ | Deferred |
| T-0381 | Malformed/encrypted files | FR-ING-3 | M3 | D |
| T-0391 | Idempotent ingestion | FR-ING-5/9 | M3 | D |
| T-0401..0491 | Screenplay parsing | AI_ML_RAG §5 | M15 | P |
| T-0501..0591 | Metadata & taxonomy | AI_ML_RAG §5 | M15 | P |
| T-0601..0691 | Machine learning | AI_ML_RAG §5, §8 | M15–M17 | P |
| T-0701..0791 | Narrative analytics | AI_ML_RAG §7 | M17 | P |
| T-0801..0891 | RAG & retrieval | AI_ML_RAG §6 | M16 | P |
| T-0901..0991 | Story understanding | FR-BIBLE | M6 | P |
| T-1001..1091 | Scene breakdown | FR-SCENE | M7 | P |
| T-1101..1191 | Generation | FR-GEN | M8 | P |
| T-1201..1291 | Dialogue & action | FR-GEN | M8 | P |
| T-1301..1391 | Continuity | FR-CONT | M9 | P |
| T-1401..1491 | Editor | FR-EDIT | M10 | P |
| T-1501..1591 | Rendering | FR-EXP | M11–M12 | P |
| T-1601..1691 | Database & storage | DB spec | M1+ | IP |
| T-1701..1791 | API & backend | DB spec §4 | M1+ | IP |
| T-1801..1891 | Frontend engineering | UI/UX | M4+ | P |
| T-1901..1991 | AI provider governance | D-016, AI_ML_RAG §10 | M5 | D (OpenRouter live pending) |
| T-2001..2091 | Security & privacy | THREAT MODEL | M1+ | IP |
| T-2101..2191 | Testing | TEST PLAN | all | IP |
| T-2201..2291 | Operations | RUNBOOK | M0+ | IP |
| T-2301..2391 | Claude Code workflow | — | all | IP |
| T-2401..2491 | Collaboration | FR-AUTH-5 | M18+ | Deferred |
| T-2501..2591 | Localization | NFR-I18N | M3, M11–12 | P |
| T-2601..2691 | Product analytics | PRODUCT §8 | MVP+ | P |
| T-2701..2791 | Administration | — | M14+ | P |
| T-2801..2891 | Risk management | §3 | all | IP |
| T-2901..2991 | Release governance | TEST PLAN §4 | MVP | P |

## 3. Risk register

| ID | Risk | P | Impact | Owner | Mitigation |
|---|---|---|---|---|---|
| R1 | Story hallucination or drift | High | Critical | AI lead | Strict mode; per-scene bounds; code validation; judge flags; gold eval gate |
| R2 | Corpus rights uncertainty | High | Critical | Product owner + counsel | Per-permission gates; no bulk IMSDb scraping (D-013) |
| R2b | Reference corpus too small to differentiate | Med | High | Product owner | Start acquiring licenses and permissions in parallel with M5–M12; measure the RAG lift in M16 |
| R3 | Cross-tenant leakage | Low–Med | Critical | Backend | Scoped repositories; authorization matrix; RLS later |
| R4 | Prompt injection | Med | High | AI lead | Data delimiting; no acting tools; output validation |
| R5 | Telugu/Devanagari export defects | High | High | Rendering | Spike in M11/M12; font coverage; visual regression; fluent review |
| R6 | Provider outage | Med | Med | Backend | Backoff; durable jobs; adapter |
| R7 | Runaway spend | Med | High | Product owner | Budgets; idempotency; caps |
| R8 | Indian conventions undefined | High | Med | Product owner | Profile system (D-007); calibrate from samples |
| R9 | Spec scale and scope creep | High | High | Product owner | Milestone gates |
| R10 | EDB installer blocked (403) | Occurred | Low | Developer | Portable binaries used (D-002) |
