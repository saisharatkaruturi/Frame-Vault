"""Test harness: runs against a real PostgreSQL test database (never SQLite).

The URL comes from FV_TEST_DATABASE_URL (environment or services/api/.env).
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

API_ROOT = Path(__file__).resolve().parents[1]


def _test_db_url() -> str:
    url = os.environ.get("FV_TEST_DATABASE_URL")
    env_file = API_ROOT / ".env"
    if not url and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("FV_TEST_DATABASE_URL="):
                url = line.split("=", 1)[1].strip()
    if not url:
        pytest.exit("FV_TEST_DATABASE_URL is not set; see docs/OPERATIONS_AND_DEPLOYMENT_RUNBOOK.md", 2)
    if "test" not in url.rsplit("/", 1)[-1]:
        pytest.exit("Refusing to run: test database name must contain 'test'", 2)
    return url


TEST_DB_URL = _test_db_url()
os.environ["FV_DATABASE_URL"] = TEST_DB_URL
os.environ["FV_ENVIRONMENT"] = "test"
os.environ.setdefault("FV_LOGIN_MAX_FAILURES", "5")
import tempfile  # noqa: E402

os.environ["FV_STORAGE_ROOT"] = tempfile.mkdtemp(prefix="framevault-test-storage-")

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from framevault.core.config import get_settings  # noqa: E402
from framevault.db import get_engine, get_sessionmaker  # noqa: E402
from framevault.identity import router as identity_router  # noqa: E402
from framevault.identity.service import create_user_with_workspace  # noqa: E402
from framevault.main import create_app  # noqa: E402

PASSWORD = "correct horse battery staple"


def _alembic_cfg() -> Config:
    cfg = Config(str(API_ROOT / "alembic.ini"))
    cfg.attributes["database_url"] = get_settings().sqlalchemy_url
    return cfg


@pytest.fixture(scope="session", autouse=True)
def _migrated_db() -> Iterator[None]:
    get_settings.cache_clear()
    cfg = _alembic_cfg()
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    yield
    get_engine().dispose()


@pytest.fixture(autouse=True)
def _clean_tables() -> Iterator[None]:
    yield
    with get_engine().begin() as conn:
        tables = conn.execute(text(
            "SELECT tablename FROM pg_tables WHERE schemaname='public' AND tablename <> 'alembic_version'"
        )).scalars().all()
        if tables:
            conn.execute(text("TRUNCATE " + ", ".join(f'"{t}"' for t in tables) + " CASCADE"))
    if identity_router._throttle is not None:
        identity_router._throttle.clear()


@pytest.fixture
def db() -> Iterator[Session]:
    s = get_sessionmaker()()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def client(app) -> TestClient:
    return TestClient(app)


class Actor:
    """A logged-in test user with their own client, workspace and CSRF header."""

    def __init__(self, app, db: Session, email: str, name: str):
        self.user, self.workspace = create_user_with_workspace(db, email=email, password=PASSWORD, display_name=name)
        self.client = TestClient(app)
        r = self.client.post("/api/v1/auth/login", json={"email": email, "password": PASSWORD})
        assert r.status_code == 200, r.text
        self.csrf = self.client.cookies.get("fv_csrf")

    def h(self, **extra: str) -> dict[str, str]:
        return {"X-CSRF-Token": self.csrf, **extra}


@pytest.fixture
def make_actor(app, db):
    counter = iter(range(1000))

    def _make(name: str = "Writer") -> Actor:
        return Actor(app, db, f"user{next(counter)}@example.com", name)

    return _make
