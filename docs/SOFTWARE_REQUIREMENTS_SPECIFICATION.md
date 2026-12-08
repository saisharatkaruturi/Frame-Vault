# FrameVault — Software Requirements Specification

Status: Draft v0.1 · Last updated: 2026-11-30

## 1. How to read the master specification's 3,000 requirements

The master spec numbers 3,000 requirements. Structurally they are **300 distinct requirement topics** (for example, "Compute a cryptographic checksum"), each repeated across **10 identical facets**:

| Facet | Meaning |
|---|---|
| F1 | Responsible module and owner |
| F2 | Inputs, outputs, validation |
| F3 | Authorization and data boundaries |
| F4 | Provenance and version metadata |
| F5 | Normal and failure behavior |
| F6 | Retry, idempotency, recovery |
| F7 | User-visible status and feedback |
| F8 | Tests and acceptance evidence |
| F9 | Privacy and rights constraints |
| F10 | Documentation and operational support |

FrameVault therefore tracks requirements **per topic**. The 10 facets act as a mandatory Definition-of-Done checklist that every topic must satisfy, or explicitly mark N/A with a reason. Topic `T-0321` covers spec items 0321–0330. Traceability is in `ROADMAP_AND_REQUIREMENT_TRACEABILITY.md`.

## 2. Functional requirements (by module)

The IDs below are FrameVault requirement IDs. The `T-` references point to topics in the master spec.

### FR-AUTH: Identity and workspace (T-2001, T-2401..2491)
- FR-AUTH-1: A user can sign in with an email and password. Passwords are hashed with Argon2id.
- FR-AUTH-1a: Self-service sign-up (`POST /auth/register`) creates the user and a personal workspace, then signs in (D-020). It is Origin-checked, rate-limited per IP, and can be turned off per environment with `FV_REGISTRATION_ENABLED=false`; then the admin CLI creates users. Accepted with conditions (2026-12-08): allowed in development only. Any public deployment must run with registration disabled until email verification (FV-017) and production-grade account-abuse protections are implemented and tested.
- FR-AUTH-2: Sessions are server-side, use HttpOnly, Secure, SameSite=Lax cookies, and can be revoked.
- FR-AUTH-3: Every user belongs to at least one workspace. Every domain row carries `workspace_id`.
- FR-AUTH-4: Authorization is checked on the server for every request. A resource in another workspace returns 404, not 403, so its existence does not leak.
- FR-AUTH-5 (post-MVP): Roles are owner, editor, reviewer and read-only. Invitations use expiring tokens that are stored hashed.

### FR-PROJ: Projects (T-0101..0191)
- FR-PROJ-1: Create, list, view, rename and soft-delete projects. Deletion requires typed confirmation.
- FR-PROJ-2: Project settings cover primary language, dialogue languages, format profile, paper size and preservation mode (strict by default).
- FR-PROJ-3: Optimistic concurrency: updates must send `row_version`. A stale version returns 409.

### FR-ING: Document ingestion (T-0301..0391)
- FR-ING-1: Accept DOCX, PDF with a text layer, and plain text (UTF-8, or UTF-16 with a BOM) (D-018). Reject everything else, including RTF and legacy `.doc`, with an explicit reason. An image-only PDF ends in `needs_attention` / `extraction.image_only` with an explanation, because OCR is not available yet (FV-068, FV-069). Accepted by the product owner on 2026-12-08.
- FR-ING-2: Validate by **content signature**, not by extension. A DOCX must be a valid ZIP containing `[Content_Types].xml` and `word/document.xml`.
- FR-ING-3: Reject macro-enabled files (`vbaProject.bin`), encrypted or OLE-wrapped files, and ZIP bombs (limits on uncompressed size, compression ratio and entry count). Never fetch external relationships.
- FR-ING-4: Size limits are configurable. Defaults: 20 MB upload, 200 MB uncompressed, 10,000 ZIP entries.
- FR-ING-5: Compute SHA-256 over the raw bytes. Store the original once, immutably, keyed by an ID (not by its filename). Re-uploading identical bytes to the same project is idempotent: it returns the existing file record.
- FR-ING-6: Extract the body in reading order, interleaving paragraphs and tables as they appear in the document. Record for each block: sequence number, paragraph index, style name, block kind, text, the Unicode scripts present, and an optional language guess.
- FR-ING-7: **Page provenance is not available for DOCX or TXT**, because they have no fixed layout. Their provenance is paragraph-based, and the UI says so. PDF blocks record their real page number (FV-066), and pages without text are listed in a warning.
- FR-ING-8: Content the extractor does not read (text boxes, footnotes, comments, headers and footers, tracked changes) produces a warning. It is never silently dropped.
- FR-ING-9: Extraction runs as a background job with states `queued → running → succeeded | failed | needs_attention`. Running it again creates a new `extraction_run` and keeps the earlier ones.

### FR-BIBLE: Story understanding (T-0901..0991)
- FR-BIBLE-1: Extract characters (with aliases), relationships, locations, time references, events and beats, and existing dialogue.
- FR-BIBLE-2: Each item has evidence (block IDs plus character offsets), `provenance ∈ {fact, inference}`, a confidence value, and an optional note on contradictions.
- FR-BIBLE-3: The user can edit, merge, delete and add items. User edits are recorded as `origin=user` and are never overwritten by a re-run.
- FR-BIBLE-4: Approving the bible creates an immutable version. Generation only uses an approved version.

### FR-SCENE: Scene breakdown (T-1001..1091)
- FR-SCENE-1: Proposed scenes, each with a stable UUID, purpose, dramatic question, location, time, characters, conflict, obstacle, outcome, source references, beat IDs and dependencies.
- FR-SCENE-2: Merge, split, reorder and approve. Scene IDs survive a reorder.
- FR-SCENE-3: Unmapped major beats are flagged, and approval is blocked until each one is mapped or waived.

### FR-GEN: Generation (T-1101..1291)
- FR-GEN-1: One model request generates at most one scene. No unbounded full-script requests.
- FR-GEN-2: Each request records the inputs it used: bible version, scene-plan version, prompt version, schema version, provider, model and retrieval set.
- FR-GEN-3: Output must validate against the screenplay-element JSON schema before it is persisted. On failure, run at most N repair attempts (default 2), then mark the scene `needs_attention`.
- FR-GEN-4: Locked original dialogue is inserted verbatim. The model may place it but may not alter it. Code compares the text after generation.
- FR-GEN-5: In strict mode, the output is checked for new named characters, locations or events that are not in the bible or the plan. Any found are flagged.
- FR-GEN-6: Generation is idempotent per `(planned_scene_id, inputs_hash, idempotency_key)`. A partially generated sequence can be resumed.
- FR-GEN-7: Cost and token usage are recorded per run. Budgets are enforced per workspace.

### FR-EDIT: Editor and versions (T-1401..1491)
- FR-EDIT-1: Edit structured elements; insert, delete and change element type; reorder scenes.
- FR-EDIT-2: A scene lock blocks all automated changes. Code enforces this, not prompts.
- FR-EDIT-3: Autosave with a visible state (Saved / Saving / Offline / Conflict). Each save creates a scene revision.
- FR-EDIT-4: Regenerate a single scene or a single element. The previous revision is kept.
- FR-EDIT-5: Undo and redo within the session; version history across sessions.

### FR-CONT: Continuity (T-1301..1391)
- FR-CONT-1: Checks: character identity and aliases, character presence and knowledge, timeline, location, object states, beat coverage, setup and payoff.
- FR-CONT-2: Each issue records type, severity, evidence and the affected scenes. The user can dismiss an issue with a reason.
- FR-CONT-3: Continuity checks never modify a scene.

### FR-EXP: Rendering and export (T-1501..1591)
- FR-EXP-1: Screenplay semantics (elements) are separate from the layout profile.
- FR-EXP-2: A convention/profile system (D-007). Profiles are versioned data definitions. Ship Hollywood plus a configurable Indian base profile with layout mode, dialogue script and transliteration, heading vocabulary and numbering settings, and provisional defaults. There is no single assumed Indian format; specific Indian profiles are calibrated later from owner-supplied samples. Paper sizes: US Letter and A4.
- FR-GEN-8: The generation pipeline always calls a `Retriever`. The baseline is `NullRetriever`. Each run records `retrieval_set_id`, so runs with and without RAG can be compared (D-008).
- FR-EXP-3: Formatting, numbering and page breaks are deterministic. The same input gives a byte-identical DOCX apart from timestamps, which are normalized.
- FR-EXP-4: Font coverage is checked before rendering. If any character lacks a glyph, rendering fails with a list of the characters.
- FR-EXP-5: Every export is reopened (DOCX with python-docx; PDF with PyMuPDF) and checked for page count, element count, text round-trip and fonts embedded. Only then is it marked succeeded.

### FR-AI: LLM orchestration (D-016; T-1901..1991)
- FR-AI-1: Every AI call goes through `LLMOrchestrator`, addressed by task. Provider and model are chosen by configuration.
- FR-AI-2: Providers: Gemini and OpenRouter. The interface covers generation, structured output, streaming and token usage.
- FR-AI-3: Each attempt records task, provider, requested and served model, latency, tokens (including reasoning), estimated or actual cost, and errors.
- FR-AI-4: Daily global and per-workspace spending limits are enforced before each call. Optional daily request quotas apply per model or provider, with a warning at 80%.
- FR-AI-5: Exponential backoff with jitter. Provider fallback on rate limits, outages, timeouts, auth or model errors. No fallback past a safety block.
- FR-AI-6: Final-generation tasks never fall back to a lower quality tier.
- FR-AI-7: Confidential story content is sent only to providers whose effective-tier terms are appropriate, and only if the tier is paid or the project has recorded consent.
- FR-AI-8: The full generation context is replayed unchanged on fallback. Streams never splice output from two models.

### FR-CORPUS / FR-RAG (post-MVP; T-0201..0291, T-0401..0891)
See `AI_ML_RAG_SPECIFICATION.md` and `CORPUS_AND_DATA_RIGHTS_POLICY.md`. Key rule: **retrieval filters on rights at query time**. A chunk whose source lacks the needed permission is never returned.

## 3. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-PERF-1 | The editor stays responsive (input latency < 50 ms) on a 150-page screenplay of about 2,500 elements |
| NFR-PERF-2 | Project list and project overview p95 < 300 ms on the server |
| NFR-PERF-3 | DOCX extraction of a 100-page story < 10 s |
| NFR-REL-1 | Jobs survive a worker restart: no lost or duplicated paid model calls |
| NFR-SEC-1 | OWASP ASVS L2 baseline for authentication, sessions and access control |
| NFR-PRIV-1 | Story content never appears in logs, telemetry or error trackers |
| NFR-PRIV-2 | Provider data retention is documented and zero-retention is preferred where available |
| NFR-I18N-1 | UTF-8 end to end; NFC normalization at the ingestion boundary, with the original bytes kept |
| NFR-A11Y-1 | WCAG 2.2 AA |
| NFR-OBS-1 | Every request and job carries a `request_id` / `correlation_id` |
| NFR-PORT-1 | Runs on Windows for development and on Linux containers in production |

## 4. Constraints and dependencies

- An LLM provider API key, supplied by the user through `.env` and never pasted into chat.
- PostgreSQL 16+ (pgvector in Phase 5). How it runs locally is open decision D-002.
- Fonts: Courier Prime, Noto Sans/Serif Telugu and Noto Sans/Serif Devanagari, all under the SIL Open Font License.
- The development machine is Windows. Celery does not officially support Windows (see D-003).
