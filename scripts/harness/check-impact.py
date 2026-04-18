#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
TRIGGER_FILE_COUNT = "超过 3 个文件"
TRIGGER_DELETED_LINES = "删除超过 10 行"
TRIGGER_CLI = "src/polywiki/cli.py"
TRIGGER_INGEST = "src/polywiki/ingest/"
TRIGGER_INSTANCE = "PolyWiki 实例仓库"
TRIGGER_WIKI = "wiki/"


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        check=False,
        text=True,
        capture_output=True,
    )


def detect_repo_root() -> Path:
    result = git("rev-parse", "--show-toplevel")
    if result.returncode != 0:
        raise RuntimeError("current directory is not a git repository")
    return Path(result.stdout.strip())


def diff_base_ref() -> str:
    result = git("rev-parse", "--verify", "HEAD")
    return "HEAD" if result.returncode == 0 else EMPTY_TREE


def collect_changed_files(base_ref: str) -> list[str]:
    diff_result = git("diff", "--name-only", base_ref, "--")
    untracked_result = git("ls-files", "--others", "--exclude-standard")
    changed = {
        line.strip()
        for line in diff_result.stdout.splitlines() + untracked_result.stdout.splitlines()
        if line.strip()
    }
    return sorted(changed)


def collect_deleted_lines(base_ref: str) -> int:
    result = git("diff", "--numstat", base_ref, "--")
    deleted_lines = 0
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        deleted = parts[1]
        if deleted.isdigit():
            deleted_lines += int(deleted)
    return deleted_lines


def build_payload() -> dict[str, object]:
    repo_root = detect_repo_root()
    base_ref = diff_base_ref()
    changed_files = collect_changed_files(base_ref)
    deleted_lines = collect_deleted_lines(base_ref)

    triggers: list[str] = []
    touched_paths: list[str] = []

    if len(changed_files) > 3:
        triggers.append(TRIGGER_FILE_COUNT)

    if deleted_lines > 10:
        triggers.append(TRIGGER_DELETED_LINES)

    if TRIGGER_CLI in changed_files:
        triggers.append(TRIGGER_CLI)
        touched_paths.append(TRIGGER_CLI)

    ingest_hits = sorted(path for path in changed_files if path.startswith(TRIGGER_INGEST))
    if ingest_hits:
        triggers.append(TRIGGER_INGEST)
        touched_paths.extend(ingest_hits)

    if (repo_root / ".polywiki").exists() and (
        (repo_root / "raw").exists() or (repo_root / "wiki").exists()
    ):
        triggers.append(TRIGGER_INSTANCE)

    wiki_hits = sorted(
        path for path in changed_files if path == "wiki" or path.startswith(TRIGGER_WIKI)
    )
    if wiki_hits:
        triggers.append(TRIGGER_WIKI)
        touched_paths.extend(wiki_hits)

    impact_level = "Small"
    if len(changed_files) > 1:
        impact_level = "Medium"
    if any(
        trigger in triggers
        for trigger in (
            TRIGGER_FILE_COUNT,
            TRIGGER_CLI,
            TRIGGER_INGEST,
            TRIGGER_INSTANCE,
            TRIGGER_WIKI,
        )
    ):
        impact_level = "Large"
    if TRIGGER_INSTANCE in triggers and TRIGGER_WIKI in triggers:
        impact_level = "Critical"
    elif impact_level == "Small" and TRIGGER_DELETED_LINES in triggers:
        impact_level = "Medium"

    return {
        "status": "ok",
        "changed_files": changed_files,
        "deleted_lines": deleted_lines,
        "touched_paths": sorted(set(touched_paths)),
        "impact_level": impact_level,
        "triggers": triggers,
    }


def print_text(payload: dict[str, object]) -> None:
    changed_files = payload["changed_files"]
    touched_paths = payload["touched_paths"]
    triggers = payload["triggers"]

    print(f"Impact level: {payload['impact_level']}")
    print(f"Changed files: {len(changed_files)}")
    print(f"Deleted lines: {payload['deleted_lines']}")
    print("Touched paths:")
    if touched_paths:
        for path in touched_paths:
            print(f"- {path}")
    else:
        print("- none")
    print("Triggers:")
    if triggers:
        for trigger in triggers:
            print(f"- {trigger}")
    else:
        print("- none")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        payload = build_payload()
    except RuntimeError as error:
        payload = {"status": "error", "message": str(error)}
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(str(error), file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_text(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
