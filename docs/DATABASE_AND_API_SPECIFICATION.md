# FrameVault — Database and API Specification

Status: Draft v0.1 · Last updated: 2026-11-30

## 1. Conventions
- PostgreSQL 16+. UUIDv7 primary keys. `created_at` and `updated_at` are `timestamptz`, in UTC.
- Every tenant-owned table has `workspace_id NOT NULL` with a foreign key. Repository methods require a `workspace_id` argument; there is no unscoped query helper. Postgres Row-Level Security is a later defense-in-depth addition.
- Soft delete uses `deleted_at` where users can delete. Hard-delete jobs handle purges.
- Optimistic concurrency uses `row_version int` on mutable aggregates (projects, scenes, bible items).
- Migrations: Alembic, under version control, forward-only in production, each with a tested downgrade in dev.

## 2. ERD, Phase 1 tables

```
users ─┬─< workspace_members >─┬─ workspaces ─┬─< projects ─┬─< stored_files ─┬─< extraction_runs ─< extracted_blocks
       │                       │              │             └─< jobs          │
       └─< sessions            │              └─< audit_events                 │
```

| Table | Key columns |
|---|---|
| `users` | id, email (citext, unique), password_hash, display_name, created_at, disabled_at |
| `sessions` | id, user_id FK, token_hash (sha256, unique), created_at, expires_at, revoked_at, ip_hash, user_agent |
| `workspaces` | id, name, created_by FK users |
| `workspace_members` | workspace_id FK, user_id FK, role (`owner`), PK (workspace_id, user_id) |
| `projects` | id, workspace_id FK, title (1–200), primary_language (BCP-47), dialogue_languages text[], format_profile, paper_size (`letter`/`a4`), preservation_mode (`strict`/`flexible`), status, row_version, created_at, updated_at, deleted_at |
| `stored_files` | id, workspace_id, project_id FK, kind (`original_story`/`reference`/`export`), original_filename, declared_mime, detected_type, size_bytes, sha256 char(64), storage_key, created_by, created_at. UNIQUE (project_id, kind, sha256). **No UPDATE allowed**: enforced by repository code and a trigger |
| `extraction_runs` | id, workspace_id, file_id FK, extractor_name, extractor_version, status, started_at, finished_at, error_code, warnings jsonb, stats jsonb |
| `extracted_blocks` | id, extraction_run_id FK, seq int, paragraph_index int, table_ref jsonb null, kind (`paragraph`/`heading`/`list_item`/`table_cell`), style_name, text, scripts text[], language_guess, char_count. UNIQUE (extraction_run_id, seq) |
| `jobs` | id, workspace_id, project_id, type, status (`queued`/`running`/`succeeded`/`failed`/`needs_attention`/`cancelled`), idempotency_key UNIQUE (workspace_id, type, key), payload jsonb, result jsonb, error_code, error_detail, attempts, max_attempts, run_after, lease_owner, lease_expires_at, created_at, updated_at |
| `audit_events` | id, workspace_id, actor_user_id, action, target_type, target_id, metadata jsonb (no content), request_id, created_at. Append-only |

## 3. Later-phase tables (summary)
- **Story Bible:** `story_bibles(version, status, approved_by/at, extraction_run_id)`, `bible_items(type, data jsonb, provenance, confidence, origin, row_version)`, `bible_evidence(item_id, block_id, start, end)`, `bible_issues`, `glossary_terms`.
- **Scenes:** `scene_plans(version, status, bible_id)`, `planned_scenes(stable id, order_key, purpose, …, beat_ids uuid[], depends_on uuid[])`.
- **Screenplay:** `screenplays`, `scenes`, `scene_revisions(scene_id, rev, elements jsonb, origin, generation_run_id, created_by)`, `elements` (materialized current revision), `locks`.
- **AI:** `generation_runs(inputs_hash, bible_version, plan_version, prompt_version, schema_version, provider, model, params, tokens_in/out, cost_usd_est, status, provider_request_id)`.
- **Continuity:** `continuity_issues(type, severity, evidence jsonb, scene_ids uuid[], status, dismissed_reason, dismissed_by)`.
- **Exports:** `exports(screenplay_version, format, profile, paper, file_id, status, validation_report jsonb)`.
- **Corpus:** `sources`, `source_permissions`, `reference_documents(scope corpus|project, project_id null)`, `parsed_elements`, `taxonomy_versions`, `doc_labels(source_label, normalized_label, taxonomy_version)`, `chunks(scope, project_id, tsv tsvector)`, `embeddings(chunk_id, model, model_version, dim, vector)`.

## 4. API (v1), Phase 1

Base `/api/v1`. JSON. Errors use `application/problem+json`. Every response has an `X-Request-ID` header. List endpoints use cursor pagination: `?limit=50&cursor=…` returns `{items, next_cursor}`.

| Method & path | Auth | Purpose | Notes |
|---|---|---|---|
| POST `/auth/login` | public | email+password → session cookie | Rate-limited; generic error message |
| POST `/auth/logout` | user | revoke session | |
| GET `/auth/me` | user | current user + workspaces | |
| GET `/projects` | member | list projects in the active workspace | paginated |
| POST `/projects` | member | create | 201 |
| GET `/projects/{id}` | member | detail + pipeline status | 404 if not in workspace |
| PATCH `/projects/{id}` | member | update settings | requires `row_version`; 409 on stale |
| DELETE `/projects/{id}` | owner | soft delete | body `{confirm_title}` |
| POST `/projects/{id}/files` | member | upload DOCX | multipart; `Idempotency-Key`; 202 `{file, job}`; 200 if duplicate |
| GET `/projects/{id}/files` | member | list files | |
| GET `/files/{id}` | member | metadata | |
| GET `/files/{id}/content` | member | download original | `Content-Disposition: attachment`; audited |
| GET `/files/{id}/extractions` | member | runs | |
| GET `/extractions/{id}/blocks` | member | blocks, paginated | |
| POST `/files/{id}/extractions` | member | re-run extraction | idempotency key |
| GET `/jobs/{id}` | member | status, attempts, error_code | |
| POST `/jobs/{id}/retry` | member | retry a failed job | only from `failed` / `needs_attention` |
| GET `/healthz`, `/readyz` | public | liveness / readiness (DB check) | no data |

Error codes (stable strings): `auth.invalid_credentials`, `auth.session_expired`, `project.not_found`, `project.version_conflict`, `upload.too_large`, `upload.unsupported_type`, `upload.macro_enabled`, `upload.encrypted`, `upload.corrupt`, `upload.zip_bomb`, `job.not_retryable`, `rate_limited`, `internal`.

OpenAPI is generated by FastAPI at `/api/v1/openapi.json`. TypeScript types for the web app are generated from it.
