from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from polywiki.ingest.manifest import PreviewManifest
from polywiki.ingest.models import IngestWarning


class ManifestCommandError(ValueError):
    def __init__(
        self,
        error_code: str,
        message: str,
        *,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message
        self.details = details or []


class ValidatedBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str
    batch_root: str
    manifest_path: str
    source_path: str
    manifest: PreviewManifest
    status: Literal["manifest_ready", "manifest_ready_with_warnings"]
    warnings: list[IngestWarning] = Field(default_factory=list)


class ManifestCliResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str
    status: Literal["manifest_ready", "manifest_ready_with_warnings"]
    manifest_path: str
    warnings: list[IngestWarning] = Field(default_factory=list)


class ManifestErrorEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["error"] = "error"
    error_code: str
    message: str
    details: list[dict[str, Any]] = Field(default_factory=list)


def display_path(project_root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(project_root.resolve()))
    except ValueError:
        return str(path.resolve())
