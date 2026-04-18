from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class SuccessEnvelope(BaseModel):
    status: Literal["ok"] = "ok"
    project_root: str | None = None
    created_paths: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ErrorEnvelope(BaseModel):
    status: Literal["error"] = "error"
    error_code: str
    message: str
    details: list[dict[str, Any]] | None = None


class RuntimeSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str | None = None
    project: dict[str, Any] = Field(default_factory=dict)
    link_style: str | None = None
    owner_inference: bool | None = None
    auto_summary: bool | None = None
    actions_file: bool | None = None
    templates: dict[str, Any] = Field(default_factory=dict)
    constraints: dict[str, Any] = Field(default_factory=dict)


class ScaffoldResult(SuccessEnvelope):
    project_root: str
    created_paths: list[str]


def relative_paths(root: Path, paths: list[Path]) -> list[str]:
    return [str(path.relative_to(root)) for path in paths]
