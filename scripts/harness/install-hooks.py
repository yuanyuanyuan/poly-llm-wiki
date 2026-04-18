#!/usr/bin/env python3

from __future__ import annotations

import stat
import subprocess
import sys
from pathlib import Path


HOOKS = {
    "pre-commit": """#!/bin/sh
set -eu
cd "$(git rev-parse --show-toplevel)"
python3 scripts/harness/check-commit.py --hook pre-commit
""",
    "commit-msg": """#!/bin/sh
set -eu
cd "$(git rev-parse --show-toplevel)"
python3 scripts/harness/check-commit.py --hook commit-msg --commit-msg-file "$1"
""",
}


def git(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=False,
        text=True,
        capture_output=True,
    )


def detect_repo_root() -> Path:
    result = git("rev-parse", "--show-toplevel")
    if result.returncode != 0:
        raise RuntimeError("current directory is not a git repository")
    return Path(result.stdout.strip())


def detect_hooks_dir(repo_root: Path) -> Path:
    result = git("rev-parse", "--git-path", "hooks", cwd=repo_root)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "could not locate git hooks path")
    hooks_path = Path(result.stdout.strip())
    if not hooks_path.is_absolute():
        hooks_path = repo_root / hooks_path
    hooks_path.mkdir(parents=True, exist_ok=True)
    return hooks_path


def write_hook(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    mode = path.stat().st_mode
    path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def install_hooks(repo_root: Path) -> list[str]:
    hooks_dir = detect_hooks_dir(repo_root)
    installed: list[str] = []
    for hook_name, content in HOOKS.items():
        write_hook(hooks_dir / hook_name, content)
        installed.append(hook_name)
    return installed


def main() -> int:
    try:
        repo_root = detect_repo_root()
        installed = install_hooks(repo_root)
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1

    print("Installed hooks:")
    for hook_name in installed:
        print(f"- {hook_name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
