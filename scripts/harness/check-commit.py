#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


MAX_STAGED_BYTES = 1048576
COMMIT_MESSAGE_RE = re.compile(r"^(feat|fix|docs|test|chore)(\([^)]+\))?: .+")
INSTANCE_ROOTS = ("raw/", ".polywiki/", "wiki/", "productionData/")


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


def staged_paths(repo_root: Path) -> list[str]:
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "-z", "--"],
        cwd=repo_root,
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace").strip())
    return sorted(path.decode("utf-8") for path in result.stdout.split(b"\0") if path)


def staged_blob_size(repo_root: Path, path: str) -> int | None:
    result = git("cat-file", "-s", f":{path}", cwd=repo_root)
    if result.returncode != 0:
        return None
    try:
        return int(result.stdout.strip())
    except ValueError:
        return None


def is_env_file(path: str) -> bool:
    return path == ".env" or path.endswith("/.env")


def is_instance_data_path(path: str) -> bool:
    return any(path == root.rstrip("/") or path.startswith(root) for root in INSTANCE_ROOTS)


def collect_pre_commit_hard_blockers(repo_root: Path) -> list[dict[str, object]]:
    blockers: list[dict[str, object]] = []
    for path in staged_paths(repo_root):
        if is_env_file(path):
            blockers.append({"path": path, "reason": ".env files are forbidden"})
        if path.endswith(".pyc"):
            blockers.append({"path": path, "reason": "*.pyc files are forbidden"})
        if is_instance_data_path(path):
            blockers.append(
                {
                    "path": path,
                    "reason": "PolyWiki instance data roots are forbidden",
                }
            )

        size = staged_blob_size(repo_root, path)
        if size is not None and size > MAX_STAGED_BYTES:
            blockers.append(
                {
                    "path": path,
                    "reason": f"staged blob exceeds {MAX_STAGED_BYTES} bytes",
                    "size": size,
                }
            )
    return blockers


def collect_commit_message_policy_failures(message_file: Path | None) -> list[str]:
    if message_file is None:
        return ["--commit-msg-file is required for commit-msg checks"]
    if not message_file.exists():
        return [f"commit message file not found: {message_file}"]

    first_line = message_file.read_text(encoding="utf-8").splitlines()
    subject = first_line[0] if first_line else ""
    if COMMIT_MESSAGE_RE.match(subject):
        return []
    return [
        "commit message must match "
        "^(feat|fix|docs|test|chore)(\\([^)]+\\))?: .+"
    ]


def append_skip_log(repo_root: Path, hook: str, reason: str) -> Path:
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    timestamp = timestamp.replace("+00:00", "Z")
    log_path = repo_root / ".harness-skip-log"
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(f"{timestamp}\t{hook}\t{reason}\n")
    return log_path


def build_payload(args: argparse.Namespace) -> dict[str, object]:
    repo_root = detect_repo_root()
    hard_blockers: list[dict[str, object]] = []
    policy_failures: list[str] = []

    if args.hook in {"pre-commit", "manual"}:
        hard_blockers.extend(collect_pre_commit_hard_blockers(repo_root))

    if args.hook == "commit-msg" or (
        args.hook == "manual" and args.commit_msg_file is not None
    ):
        message_file = Path(args.commit_msg_file) if args.commit_msg_file else None
        policy_failures.extend(collect_commit_message_policy_failures(message_file))

    skip_log: str | None = None
    skipped = False
    if args.skip and not hard_blockers:
        if args.reason:
            skip_log = append_skip_log(repo_root, args.hook, args.reason).as_posix()
            skipped = True
            policy_failures = []
        else:
            policy_failures.append("--skip requires --reason")

    status = "ok" if not hard_blockers and not policy_failures else "failed"
    return {
        "status": status,
        "hook": args.hook,
        "hard_blockers": hard_blockers,
        "policy_failures": policy_failures,
        "skipped": skipped,
        "skip_log": skip_log,
    }


def print_text(payload: dict[str, object]) -> None:
    print(f"Commit check: {payload['status']} ({payload['hook']})")
    hard_blockers = payload["hard_blockers"]
    policy_failures = payload["policy_failures"]
    if hard_blockers:
        print("Hard blockers:")
        for blocker in hard_blockers:
            print(f"- {blocker['path']}: {blocker['reason']}")
    if policy_failures:
        print("Policy failures:")
        for failure in policy_failures:
            print(f"- {failure}")
    if payload["skipped"]:
        print(f"Skip logged: {payload['skip_log']}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hook", choices=("pre-commit", "commit-msg", "manual"), required=True)
    parser.add_argument("--commit-msg-file")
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
    return 0 if payload["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
