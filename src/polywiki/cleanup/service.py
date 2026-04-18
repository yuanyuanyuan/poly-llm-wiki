from __future__ import annotations

import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


DEFAULT_RETENTION_DAYS = 30


class CleanupCommandError(ValueError):
    def __init__(self, error_code: str, message: str) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message


class CleanupResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["cleanup_complete"] = "cleanup_complete"
    retention_days: int
    deleted_batches: list[str] = Field(default_factory=list)
    retained_batches: list[str] = Field(default_factory=list)
    deleted_count: int
    retained_count: int


def cleanup_previews(
    project_root: Path,
    *,
    retention_days: int = DEFAULT_RETENTION_DAYS,
    now: datetime | None = None,
) -> CleanupResult:
    if retention_days < 0:
        raise CleanupCommandError(
            "invalid_retention_days",
            "Retention days must be zero or greater.",
        )

    preview_root = project_root / ".polywiki" / "preview"
    preview_root.mkdir(parents=True, exist_ok=True)

    reference_time = now or datetime.now(timezone.utc)
    cutoff = reference_time - timedelta(days=retention_days)
    deleted_batches: list[str] = []
    retained_batches: list[str] = []

    for batch_root in sorted(path for path in preview_root.iterdir() if path.is_dir()):
        modified_at = datetime.fromtimestamp(batch_root.stat().st_mtime, tz=timezone.utc)
        if modified_at < cutoff:
            shutil.rmtree(batch_root)
            deleted_batches.append(batch_root.name)
        else:
            retained_batches.append(batch_root.name)

    return CleanupResult(
        retention_days=retention_days,
        deleted_batches=deleted_batches,
        retained_batches=retained_batches,
        deleted_count=len(deleted_batches),
        retained_count=len(retained_batches),
    )
