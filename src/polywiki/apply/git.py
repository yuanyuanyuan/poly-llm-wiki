from __future__ import annotations

import subprocess
from pathlib import Path


def git_output(project_root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=project_root,
        check=True,
        text=True,
        capture_output=True,
    )
    return result.stdout.strip()


def git_run(project_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=project_root,
        check=True,
        text=True,
        capture_output=True,
    )


def wiki_is_dirty(project_root: Path) -> bool:
    return bool(git_output(project_root, "status", "--porcelain", "--", "wiki"))


def stage_wiki(project_root: Path) -> None:
    git_run(project_root, "add", "wiki")


def commit_wiki(project_root: Path, subject: str, body: str | None = None) -> str:
    command = ["commit", "-m", subject]
    if body:
        command.extend(["-m", body])
    git_run(project_root, *command)
    return git_output(project_root, "rev-parse", "--short", "HEAD")


def unstage_wiki(project_root: Path) -> None:
    subprocess.run(
        ["git", "reset", "HEAD", "--", "wiki"],
        cwd=project_root,
        check=False,
        text=True,
        capture_output=True,
    )


def restore_wiki_to_head(project_root: Path) -> None:
    subprocess.run(
        ["git", "checkout", "--", "wiki"],
        cwd=project_root,
        check=False,
        text=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "clean", "-fd", "--", "wiki"],
        cwd=project_root,
        check=False,
        text=True,
        capture_output=True,
    )
