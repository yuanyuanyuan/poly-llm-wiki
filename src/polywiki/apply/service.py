from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from polywiki.apply.git import (
    commit_wiki,
    restore_wiki_to_head,
    stage_wiki,
    unstage_wiki,
    wiki_is_dirty,
)
from polywiki.apply.indexing import INDEX_PATH, generate_index_content, merge_index_content
from polywiki.config.agents_rules import AgentsFile
from polywiki.manifest import ManifestCommandError, validate_batch_manifest


class ApplyCommandError(ValueError):
    def __init__(
        self,
        error_code: str,
        message: str,
        details: list[dict[str, str]] | None = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message
        self.details = details or None


class ConfirmResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str
    status: Literal["applied"] = "applied"
    commit_hash: str
    files_written: int


class AbortResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str
    status: Literal["aborted"] = "aborted"
    preview_deleted: bool
    wiki_restored: bool


def confirm_batch(
    project_root: Path,
    batch_id: str,
    agents_file: AgentsFile,
) -> ConfirmResult:
    if wiki_is_dirty(project_root):
        raise ApplyCommandError(
            "dirty_working_tree",
            "Uncommitted changes in wiki/. Please commit or stash before confirming.",
        )

    try:
        validated_batch = validate_batch_manifest(project_root, batch_id, agents_file)
    except ManifestCommandError as exc:
        raise ApplyCommandError(exc.error_code, exc.message, exc.details) from exc

    wiki_root = project_root / "wiki"
    backup_root = snapshot_wiki(wiki_root)

    try:
        non_index_changes = [
            change
            for change in validated_batch.manifest.changes
            if change.path != INDEX_PATH
        ]
        index_change = next(
            (
                change
                for change in validated_batch.manifest.changes
                if change.path == INDEX_PATH and change.action != "delete"
            ),
            None,
        )

        for change in non_index_changes:
            target_path = project_root / change.path
            if change.action == "delete":
                if target_path.exists():
                    target_path.unlink()
                continue
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(change.content, encoding="utf-8")

        base_index = (
            index_change.content
            if index_change is not None
            else generate_index_content(wiki_root, agents_file.link_style)
        )
        merged_index, _warnings = merge_index_content(
            base_index,
            non_index_changes,
            agents_file.link_style,
            wiki_root,
        )
        index_path = wiki_root / "index.md"
        index_path.write_text(merged_index, encoding="utf-8")

        stage_wiki(project_root)
        index_note = (
            "[polywiki] merged index.md updates"
            if index_change is not None
            else "[polywiki] auto-regenerated index.md"
        )
        commit_hash = commit_wiki(
            project_root,
            f"[polywiki] confirm {batch_id}",
            index_note,
        )
        files_written = len(non_index_changes) + 1
        return ConfirmResult(
            batch_id=batch_id,
            commit_hash=commit_hash,
            files_written=files_written,
        )
    except Exception as exc:
        restore_wiki_from_backup(wiki_root, backup_root)
        unstage_wiki(project_root)
        restore_wiki_to_head(project_root)
        raise ApplyCommandError(
            "git_commit_failed",
            "Failed to create the confirm commit. Restored wiki/ to its prior state.",
        ) from exc
    finally:
        shutil.rmtree(backup_root, ignore_errors=True)


def snapshot_wiki(wiki_root: Path) -> Path:
    temp_root = Path(tempfile.mkdtemp(prefix="polywiki-wiki-backup-"))
    backup_wiki = temp_root / "wiki"
    backup_wiki.mkdir(parents=True, exist_ok=True)
    if wiki_root.exists():
        for path in wiki_root.rglob("*"):
            relative_path = path.relative_to(wiki_root)
            target_path = backup_wiki / relative_path
            if path.is_dir():
                target_path.mkdir(parents=True, exist_ok=True)
            else:
                target_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target_path)
    return temp_root


def restore_wiki_from_backup(wiki_root: Path, backup_root: Path) -> None:
    shutil.rmtree(wiki_root, ignore_errors=True)
    backup_wiki = backup_root / "wiki"
    wiki_root.mkdir(parents=True, exist_ok=True)
    for path in backup_wiki.rglob("*"):
        relative_path = path.relative_to(backup_wiki)
        target_path = wiki_root / relative_path
        if path.is_dir():
            target_path.mkdir(parents=True, exist_ok=True)
        else:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target_path)


def abort_batch(project_root: Path, batch_id: str) -> AbortResult:
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    if not batch_root.is_dir():
        raise ApplyCommandError(
            "preview_not_found",
            f"Preview batch not found: {batch_id}",
        )

    if wiki_is_dirty(project_root):
        unstage_wiki(project_root)
        restore_wiki_to_head(project_root)

    shutil.rmtree(batch_root)
    return AbortResult(
        batch_id=batch_id,
        preview_deleted=True,
        wiki_restored=True,
    )
