# FrameVault — Operations and Deployment Runbook

Status: Draft v0.1 · Last updated: 2026-11-30 · Hosting provider not yet chosen (D-009).

## 1. Environments
| Env | Purpose | Data |
|---|---|---|
| dev | Local developer machine (Windows) | Fixtures only |
| staging | Pre-release verification | Synthetic data; separate keys and bucket |
| prod | Real users | Real data; least-privilege access |

Configuration comes from environment variables, validated at startup by pydantic-settings. The process exits non-zero, with a clear message, if required settings are missing. `.env.example` lists every variable without values.

Required settings (Phase 1): `DATABASE_URL`, `OBJECT_STORE_ROOT` (dev) or `S3_*` (prod), `SESSION_SECRET`, `ALLOWED_ORIGINS`, `UPLOAD_MAX_BYTES`. LLM settings: `FV_GEMINI_API_KEY`, `FV_OPENROUTER_API_KEY`, and `FV_LLM_CONFIG_PATH` (routing, budgets and data policies in `config/llm.toml`). A provider without a key is skipped and its routes fall back. Check `/api/v1/ai/status` for tiers, policy blocks, spend and request counts.

## 2. Local development (D-002: native PostgreSQL on Windows)

FrameVault uses a **dedicated PostgreSQL cluster** on port **5433**. It was created with the PostgreSQL 18 binaries already installed at `C:\Program Files\PostgreSQL\18`, so the existing `postgresql-x64-18` service on 5432 is untouched.

| Item | Value |
|---|---|
| Data directory | `%LOCALAPPDATA%\FrameVault\pgdata` |
| Server log | `%LOCALAPPDATA%\FrameVault\postgres.log` |
| Superuser | `framevault_admin`; password in `.local/postgres-superuser-password.txt` (gitignored) |
| App role | `framevault_app`; owns `framevault_dev` and `framevault_test`; credentials in `services/api/.env` (gitignored) |

The cluster is **not** a Windows service, so start it after a reboot (PowerShell):
```
& "C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe" -D "$env:LOCALAPPDATA\FrameVault\pgdata" -l "$env:LOCALAPPDATA\FrameVault\postgres.log" start
& "C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe" -D "$env:LOCALAPPDATA\FrameVault\pgdata" stop
& "C:\Program Files\PostgreSQL\18\bin\pg_isready.exe" -h localhost -p 5433
```

API (PowerShell, from `services/api`):
```
python -m venv .venv; .venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\alembic upgrade head
.venv\Scripts\python -m framevault.cli create-user --email you@example.com --name "Your Name"
.venv\Scripts\uvicorn framevault.main:create_app --factory --reload --port 8000
.venv\Scripts\python -m framevault.cli worker          # background jobs (DOCX extraction); run alongside the API
.venv\Scripts\python -m framevault.cli worker --once   # process one job and exit
.venv\Scripts\python -m pytest            # uses framevault_test; never the dev DB
$env:FV_RUN_LIVE_LLM='1'; .venv\Scripts\python -m pytest tests/test_ai_live.py -s   # opt-in live LLM check (synthetic text, tiny cost)
```
API docs: http://localhost:8000/api/v1/docs

Uploaded originals are stored write-once under `FV_STORAGE_ROOT` (default `services/api/storage/`, gitignored) at `objects/{workspace_id}/{file_id}`. Tests use a throwaway temp directory.

Portability: everything goes through `FV_DATABASE_URL`, and there is no Windows-specific SQL. Moving to Docker or a hosted Postgres means changing only the URL and running `alembic upgrade head`.

## 3. Monitoring (target)
- API: request rate, p50/p95/p99 latency, 4xx/5xx rate per route.
- Jobs: queue depth by type, oldest queued age, failure rate, retries.
- Ingestion and export failure rates by error code.
- Model usage: tokens and estimated cost per day and per workspace; alert at 80% of budget.
- Alerts: 5xx > 2% for 5 minutes; oldest job > 10 minutes; spend anomaly; login failure spike.

## 4. Backup and restore
- Postgres: daily full backups plus point-in-time recovery (managed service), 30-day retention.
- Object storage: versioning enabled, lifecycle rules for deleted objects.
- **Restore is drilled quarterly** on staging. The drill restores to a timestamp and verifies a project opens and its exports re-render. Results are recorded here.

## 5. Deployment and rollback
- CI builds images tagged with the git SHA. Migrations run as a separate step before the app rolls out. Migrations must be backward compatible with the previous app version (expand, then contract).
- Rollback: redeploy the previous image tag. Database migrations are not reversed in prod. A failed expand migration is fixed forward.
- Feature flags gate risky features (new model or prompt versions).

## 6. Runbooks (to expand)
- *Provider outage:* jobs wait with backoff, the UI shows "waiting to retry", and nothing is lost. If the outage lasts more than an hour, pause generation job types.
- *Stuck jobs:* leases expire automatically. Inspect them with `GET /admin/jobs?status=running&lease_expired=true`.
- *Takedown request:* follow the CORPUS_AND_DATA_RIGHTS_POLICY §4 procedure.
- *Leaked key:* rotate it at the provider, update the secret, redeploy, and review the usage logs.
