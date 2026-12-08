from __future__ import annotations

import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Format profiles available today. "indian_base" is the configurable Indian
# convention profile (D-007); its defaults are provisional.
FORMAT_PROFILES = ("hollywood", "indian_base")
_BCP47 = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$")


def _lang(v: str) -> str:
    if not _BCP47.match(v):
        raise ValueError("must be a BCP-47 language tag, e.g. 'en', 'te', 'hi', 'te-Latn'")
    return v


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    logline: str | None = Field(default=None, max_length=2000)
    primary_language: str = "en"
    dialogue_languages: list[str] = Field(default_factory=list, max_length=10)
    format_profile: Literal["hollywood", "indian_base"] = "hollywood"
    paper_size: Literal["letter", "a4"] = "letter"
    preservation_mode: Literal["strict", "flexible"] = "strict"

    @field_validator("title")
    @classmethod
    def _title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("title must not be blank")
        return v

    @field_validator("primary_language")
    @classmethod
    def _primary(cls, v: str) -> str:
        return _lang(v)

    @field_validator("dialogue_languages")
    @classmethod
    def _dialogue(cls, v: list[str]) -> list[str]:
        return [_lang(x) for x in dict.fromkeys(v)]


class ProjectUpdate(BaseModel):
    row_version: int = Field(ge=1)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    logline: str | None = Field(default=None, max_length=2000)
    primary_language: str | None = None
    dialogue_languages: list[str] | None = Field(default=None, max_length=10)
    format_profile: Literal["hollywood", "indian_base"] | None = None
    paper_size: Literal["letter", "a4"] | None = None
    preservation_mode: Literal["strict", "flexible"] | None = None

    @field_validator("title")
    @classmethod
    def _title(cls, v: str | None) -> str | None:
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("title must not be blank")
        return v

    @field_validator("primary_language")
    @classmethod
    def _primary(cls, v: str | None) -> str | None:
        return _lang(v) if v is not None else v

    @field_validator("dialogue_languages")
    @classmethod
    def _dialogue(cls, v: list[str] | None) -> list[str] | None:
        return [_lang(x) for x in dict.fromkeys(v)] if v is not None else v


class ProjectDelete(BaseModel):
    confirm_title: str


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    workspace_id: UUID
    title: str
    logline: str | None
    primary_language: str
    dialogue_languages: list[str]
    format_profile: str
    paper_size: str
    preservation_mode: str
    status: str
    row_version: int
    created_at: datetime
    updated_at: datetime


class ProjectPage(BaseModel):
    items: list[ProjectOut]
    next_cursor: str | None
