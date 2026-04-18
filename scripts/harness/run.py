#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path


WORKFLOWS = {
    "dev": [("impact", "check-impact.py", [])],
    "test": [("test", "check-test.py", [])],
    "rules": [("rules", "check-rules.py", [])],
    "commit": [("commit", "check-commit.py", ["--hook", "manual"])],
    "all": [
        ("impact", "check-impact.py", []),
        ("test", "check-test.py", []),
        ("commit", "check-commit.py", ["--hook", "manual"]),
        ("rules", "check-rules.py", []),
    ],
}


def child_status(result: subprocess.CompletedProcess[str]) -> str:
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return "failed"

    if result.returncode != 0:
        return "failed"

    raw_status = payload.get("status")
    if raw_status == "not_applicable":
        return "not_applicable"
    if raw_status in {"ok", None}:
        return "passed"
    return "failed"


def run_check(name: str, filename: str, extra_args: list[str]) -> dict[str, str]:
    script_path = Path(__file__).resolve().parent / filename
    command = [sys.executable, str(script_path), *extra_args, "--json"]
    result = subprocess.run(
        command,
        check=False,
        text=True,
        capture_output=True,
    )
    return {
        "name": name,
        "status": child_status(result),
        "command": shlex.join(command),
    }


def build_summary(checks: list[dict[str, str]]) -> dict[str, list[str]]:
    return {
        "passed": [check["name"] for check in checks if check["status"] == "passed"],
        "failed": [check["name"] for check in checks if check["status"] == "failed"],
        "not_applicable": [
            check["name"] for check in checks if check["status"] == "not_applicable"
        ],
    }


def build_payload(workflow: str) -> dict[str, object]:
    checks = [
        run_check(name, filename, extra_args)
        for name, filename, extra_args in WORKFLOWS[workflow]
    ]
    summary = build_summary(checks)
    failed_checks = summary["failed"]
    status = "ok" if not failed_checks else "failed"
    return {
        "status": status,
        "workflow": workflow,
        "checks": checks,
        "failed_checks": failed_checks,
        "summary": summary,
    }


def print_text(payload: dict[str, object]) -> None:
    summary = payload["summary"]
    print("Harness preflight:")
    print("Passed checks:")
    if summary["passed"]:
        for check in payload["checks"]:
            if check["status"] == "passed":
                print(f"- {check['name']} ({check['status']})")
    else:
        print("- none")

    if summary["not_applicable"]:
        print("Not applicable checks:")
        for check in payload["checks"]:
            if check["status"] == "not_applicable":
                print(f"- {check['name']} ({check['status']})")

    print("Failed checks:")
    if summary["failed"]:
        for check in payload["checks"]:
            if check["status"] == "failed":
                print(f"- {check['name']} ({check['status']})")
    else:
        print("- none")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run harness preflight checks such as --pre commit."
    )
    parser.add_argument("--pre", choices=sorted(WORKFLOWS), required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    payload = build_payload(args.pre)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_text(payload)
    return 0 if payload["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
