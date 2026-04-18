#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
SOURCE_PREFIX = "src/polywiki/"
TEST_PREFIX = "tests/"
SKIP_LOG_NAME = ".harness-skip-log"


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


def diff_base_ref(repo_root: Path) -> str:
    result = git("rev-parse", "--verify", "HEAD", cwd=repo_root)
    return "HEAD" if result.returncode == 0 else EMPTY_TREE


def collect_changed_files(repo_root: Path, base_ref: str) -> list[str]:
    diff_result = git("diff", "--name-only", base_ref, "--", cwd=repo_root)
    if diff_result.returncode != 0:
        raise RuntimeError(diff_result.stderr.strip() or "could not inspect git diff")

    untracked_result = git(
        "ls-files",
        "--others",
        "--exclude-standard",
        cwd=repo_root,
    )
    if untracked_result.returncode != 0:
        raise RuntimeError(
            untracked_result.stderr.strip() or "could not inspect untracked files"
        )

    changed = {
        line.strip()
        for line in diff_result.stdout.splitlines() + untracked_result.stdout.splitlines()
        if line.strip()
    }
    return sorted(changed)


def append_skip_log(repo_root: Path, reason: str) -> Path:
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    timestamp = timestamp.replace("+00:00", "Z")
    log_path = repo_root / SKIP_LOG_NAME
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(f"{timestamp}\tcheck-test\t{reason}\n")
    return log_path


def build_payload(args: argparse.Namespace) -> dict[str, object]:
    repo_root = detect_repo_root()
    base_ref = diff_base_ref(repo_root)
    changed_files = collect_changed_files(repo_root, base_ref)
    source_changes = [path for path in changed_files if path.startswith(SOURCE_PREFIX)]
    test_changes = [path for path in changed_files if path.startswith(TEST_PREFIX)]

    status = "ok"
    reason: str | None = None

    if source_changes and not test_changes:
        if args.skip:
            if args.reason:
                append_skip_log(repo_root, args.reason)
                reason = f"Skipped source-vs-test preflight: {args.reason}"
            else:
                status = "failed"
                reason = "--skip requires --reason"
        else:
            status = "failed"
            reason = "Source changes under src/polywiki/ require matching changes under tests/."
    elif not source_changes:
        status = "not_applicable"
        reason = "No changes under src/polywiki/."

    return {
        "status": status,
        "source_changes": source_changes,
        "test_changes": test_changes,
        "reason": reason,
    }


def print_text(payload: dict[str, object]) -> None:
    print(f"Test preflight: {payload['status']}")
    print("Source changes:")
    source_changes = payload["source_changes"]
    if source_changes:
        for path in source_changes:
            print(f"- {path}")
    else:
        print("- none")

    print("Test changes:")
    test_changes = payload["test_changes"]
    if test_changes:
        for path in test_changes:
            print(f"- {path}")
    else:
        print("- none")

    if payload["reason"]:
        print(f"Reason: {payload['reason']}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip", action="store_true")
    parser.add_argument("--reason", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        payload = build_payload(args)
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

    return 0 if payload["status"] in {"ok", "not_applicable"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
