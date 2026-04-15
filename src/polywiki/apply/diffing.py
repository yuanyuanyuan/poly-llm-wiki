from __future__ import annotations

from difflib import unified_diff

from pydantic import BaseModel, ConfigDict, Field

from polywiki.ingest.models import IngestWarning
from polywiki.manifest.models import ValidatedBatch


class DiffEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    path: str
    action: str
    diff: str
    is_new: bool | None = None


class DiffReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str
    status: str = "diff_ready"
    changes: list[DiffEntry] = Field(default_factory=list)
    warnings: list[IngestWarning] = Field(default_factory=list)


def build_diff_report(validated_batch: ValidatedBatch, project_root) -> DiffReport:
    entries: list[DiffEntry] = []
    for change in validated_batch.manifest.changes:
        current_path = project_root / change.path
        current_content = (
            current_path.read_text(encoding="utf-8") if current_path.exists() else ""
        )
        preview_content = "" if change.action == "delete" else change.content
        diff_text = "".join(
            unified_diff(
                current_content.splitlines(keepends=True),
                preview_content.splitlines(keepends=True),
                fromfile=f"a/{change.path}",
                tofile=f"b/{change.path}",
            )
        )
        entries.append(
            DiffEntry(
                path=change.path,
                action=change.action,
                diff=diff_text,
                is_new=change.is_new,
            )
        )

    return DiffReport(
        batch_id=validated_batch.batch_id,
        changes=entries,
        warnings=validated_batch.warnings,
    )


def render_diff_text(report: DiffReport) -> str:
    parts: list[str] = []
    for entry in report.changes:
        if entry.diff:
            parts.append(entry.diff.rstrip())
        else:
            parts.append(f"# {entry.path}\n(no differences)")
    return "\n\n".join(parts).rstrip() + "\n"
