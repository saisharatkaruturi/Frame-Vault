"""API + job worker for the browser end-to-end tests (apps/web, Playwright).

Every start:
* resets the end-to-end database (downgrade to base, upgrade to head). The URL comes
  from FV_E2E_DATABASE_URL (environment or services/api/.env), and the database
  name must contain "e2e", so dev and pytest data can never be touched;
* writes story fixtures to apps/web/e2e/.fixtures (generated, never committed);
* serves the API on --port and runs one job worker in a background thread.

Usage (Playwright starts this itself):
    .venv/Scripts/python scripts/e2e_server.py --port 8100 --origin http://localhost:3100
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
import threading
from pathlib import Path

API_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = API_ROOT.parents[1] / "apps" / "web" / "e2e" / ".fixtures"


def _e2e_url() -> str:
    url = os.environ.get("FV_E2E_DATABASE_URL")
    env_file = API_ROOT / ".env"
    if not url and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("FV_E2E_DATABASE_URL="):
                url = line.split("=", 1)[1].strip()
    if not url:
        sys.exit("FV_E2E_DATABASE_URL is not set (see docs/OPERATIONS_AND_DEPLOYMENT_RUNBOOK.md)")
    if "e2e" not in url.rsplit("/", 1)[-1]:
        sys.exit("Refusing to run: the end-to-end database name must contain 'e2e'")
    return url


def _write_fixtures() -> None:
    from tests import docx_fixtures as fx

    FIXTURES.mkdir(parents=True, exist_ok=True)
    for name, data in {
        "the-last-train.docx": fx.python_docx_story(),
        "the-last-train.pdf": fx.text_pdf(),
        "scanned.pdf": fx.image_only_pdf(),
        "story.txt": fx.story_txt(),
        "macro-enabled.docx": fx.docm_renamed(),
    }.items():
        (FIXTURES / name).write_bytes(data)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8100)
    parser.add_argument("--origin", default="http://localhost:3100")
    args = parser.parse_args()

    os.chdir(API_ROOT)
    sys.path.insert(0, str(API_ROOT))
    os.environ.update({
        "FV_DATABASE_URL": _e2e_url(),
        "FV_ENVIRONMENT": "test",
        "FV_ALLOWED_ORIGINS": f'["{args.origin}"]',
        "FV_STORAGE_ROOT": tempfile.mkdtemp(prefix="framevault-e2e-storage-"),
        "FV_LOGIN_MAX_FAILURES": "200",  # many sign-ups from one IP during a run
        "FV_JOB_POLL_SECONDS": "0.3",
    })

    from alembic import command
    from alembic.config import Config

    from framevault.core.config import get_settings

    cfg = Config(str(API_ROOT / "alembic.ini"))
    cfg.attributes["database_url"] = get_settings().sqlalchemy_url
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    _write_fixtures()

    import uvicorn

    from framevault.jobs.worker import run_forever

    threading.Thread(target=run_forever, daemon=True, name="e2e-worker").start()
    uvicorn.run("framevault.main:create_app", factory=True, host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
