"""Database engine, session factory and declarative base."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime
from functools import lru_cache
from uuid import UUID

from sqlalchemy import DateTime, MetaData, create_engine, func
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from framevault.core.config import get_settings
from framevault.core.ids import uuid7

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class IdMixin:
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)


class CreatedAtMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


@lru_cache
def get_engine() -> Engine:
    # Sessions run in UTC regardless of server or OS timezone (all times are UTC).
    return create_engine(get_settings().sqlalchemy_url, pool_pre_ping=True, future=True,
                         connect_args={"options": "-c timezone=UTC"})


@lru_cache
def get_sessionmaker() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), expire_on_commit=False, future=True)


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one session per request, committed by services."""
    db = get_sessionmaker()()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def import_all_models() -> None:
    """Import every model module so metadata is complete (Alembic, tests)."""
    from framevault.ai import models as _ai  # noqa: F401
    from framevault.audit import models as _audit  # noqa: F401
    from framevault.identity import models as _identity  # noqa: F401
    from framevault.ingestion import models as _ingestion  # noqa: F401
    from framevault.jobs import models as _jobs  # noqa: F401
    from framevault.projects import models as _projects  # noqa: F401
