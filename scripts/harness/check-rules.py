#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_RULE_DIRS = [
    "rules/meta",
    "rules/dev",
    "rules/test",
    "rules/commit",
    "rules/review",
    "rules/ops",
    "rules/docs",
    "rules/lint",
    "rules/phases",
]
NUMBERED_RULE_DIRS = [
    "rules/meta",
    "rules/dev",
    "rules/test",
    "rules/commit",
    "rules/review",
    "rules/ops",
    "rules/docs",
    "rules/lint",
]
NUMBERED_NAME_RE = re.compile(r"^\d\d-[a-z0-9][a-z0-9-]*\.md$")
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
KEYWORD_RE = re.compile(r"\b(MUST|NEVER)\b")
ROOT_PATH_PREFIXES = {
    ".planning",
    "rules",
    "docs",
    "scripts",
    "tests",
    "src",
    "AGENTS.md",
    "CLAUDE.md",
    "pyproject.toml",
}
RULES_RELATIVE_PREFIXES = {
    "meta",
    "dev",
    "test",
    "commit",
    "review",
    "ops",
    "docs",
    "lint",
    "phases",
    "README.md",
    "CHECKLIST.md",
}
BROKEN_REF_SCAN_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    "rules/README.md",
    "rules/CHECKLIST.md",
]
KEYWORD_SCAN_FILES = ["AGENTS.md", "CLAUDE.md"]
DOCS_HEALTH_SCAN_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    "docs/RULES-BLINDSPOTS-and-rationale.md",
]
STALE_DOC_PATTERNS = [
    "until Phase 8, do not treat absent harness scripts as a blocker",
    "第 8 阶段计划中的确定性预检和 hook 套件位置",
    "当前仓库不应假定这些脚本已经实现",
    "Phase 8 future work",
]
EXPECTED_HARNESS_SCRIPTS = [
    "scripts/harness/check-impact.py",
    "scripts/harness/check-commit.py",
    "scripts/harness/check-test.py",
    "scripts/harness/check-rules.py",
    "scripts/harness/run.py",
    "scripts/harness/install-hooks.py",
]


def should_check_reference(ref: str, source_path: Path) -> bool:
    candidate = ref.strip().rstrip(".,:;")
    if not candidate:
        return False
    if candidate.startswith(("http://", "https://", "/", "@")):
        return False
    if any(marker in candidate for marker in ("*", "<", ">", "{", "}")):
        return False
    if candidate.startswith("NN-"):
        return False
    if " " in candidate:
        return False
    if candidate in {"MUST", "NEVER"}:
        return False
    if candidate.startswith(("./", "../")):
        return True
    first_component = candidate.split("/", 1)[0]
    if candidate in ROOT_PATH_PREFIXES:
        return True
    if first_component in ROOT_PATH_PREFIXES:
        return True
    if source_path.parts and source_path.parts[0] == "rules":
        if candidate in RULES_RELATIVE_PREFIXES:
            return True
        if first_component in RULES_RELATIVE_PREFIXES:
            return True
    return False


def resolve_reference(repo_root: Path, source_path: Path, ref: str) -> Path | None:
    candidate = ref.strip().rstrip(".,:;")
    possibilities: list[Path] = []
    if candidate.startswith(("./", "../")):
        possibilities.append((repo_root / source_path.parent / candidate).resolve())
    else:
        first_component = candidate.split("/", 1)[0]
        if candidate in ROOT_PATH_PREFIXES or first_component in ROOT_PATH_PREFIXES:
            possibilities.append((repo_root / candidate).resolve())
        possibilities.append((repo_root / source_path.parent / candidate).resolve())

    for path in possibilities:
        if path.exists():
            return path
    return None


def find_missing_paths(repo_root: Path) -> list[str]:
    return sorted(path for path in REQUIRED_RULE_DIRS if not (repo_root / path).exists())


def find_bad_names(repo_root: Path) -> list[str]:
    bad_names: list[str] = []
    for directory in NUMBERED_RULE_DIRS:
        rule_dir = repo_root / directory
        if not rule_dir.exists():
            continue
        for path in sorted(rule_dir.glob("*.md")):
            if not NUMBERED_NAME_RE.match(path.name):
                bad_names.append(path.relative_to(repo_root).as_posix())
    return bad_names


def find_broken_refs(repo_root: Path) -> list[dict[str, str]]:
    broken_refs: list[dict[str, str]] = []
    for relative_path in BROKEN_REF_SCAN_FILES:
        path = repo_root / relative_path
        if not path.exists():
            continue
        content = path.read_text(encoding="utf-8")
        source_path = Path(relative_path)
        seen: set[str] = set()
        for match in BACKTICK_RE.finditer(content):
            reference = match.group(1)
            key = f"{relative_path}:{reference}"
            if key in seen:
                continue
            if not should_check_reference(reference, source_path):
                continue
            if resolve_reference(repo_root, source_path, reference) is None:
                broken_refs.append({"file": relative_path, "reference": reference})
                seen.add(key)
    return broken_refs


def find_keyword_findings(repo_root: Path) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    files = [repo_root / relative_path for relative_path in KEYWORD_SCAN_FILES if (repo_root / relative_path).exists()]
    rules_root = repo_root / "rules"
    if rules_root.exists():
        files.extend(sorted(rules_root.rglob("*.md")))

    for path in files:
        relative_path = path.relative_to(repo_root).as_posix()
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for keyword in KEYWORD_RE.findall(line):
                findings.append(
                    {
                        "file": relative_path,
                        "line": line_number,
                        "keyword": keyword,
                        "text": line.strip(),
                    }
                )
    return findings


def find_stale_docs(repo_root: Path) -> list[dict[str, object]]:
    stale_docs: list[dict[str, object]] = []
    for relative_path in DOCS_HEALTH_SCAN_FILES:
        path = repo_root / relative_path
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        for line_number, line in enumerate(lines, start=1):
            for pattern in STALE_DOC_PATTERNS:
                if pattern in line:
                    stale_docs.append(
                        {
                            "file": relative_path,
                            "line": line_number,
                            "pattern": pattern,
                            "text": line.strip(),
                        }
                    )
    return stale_docs


def find_missing_harness_scripts(repo_root: Path) -> list[str]:
    return sorted(
        path for path in EXPECTED_HARNESS_SCRIPTS if not (repo_root / path).exists()
    )


def build_payload(repo_root: Path) -> dict[str, object]:
    missing_paths = find_missing_paths(repo_root)
    bad_names = find_bad_names(repo_root)
    broken_refs = find_broken_refs(repo_root)
    keyword_findings = find_keyword_findings(repo_root)
    stale_docs = find_stale_docs(repo_root)
    missing_harness_scripts = find_missing_harness_scripts(repo_root)
    status = (
        "ok"
        if not (
            missing_paths
            or bad_names
            or broken_refs
            or stale_docs
            or missing_harness_scripts
        )
        else "failed"
    )
    return {
        "status": status,
        "missing_paths": missing_paths,
        "bad_names": bad_names,
        "broken_refs": broken_refs,
        "keyword_findings": keyword_findings,
        "stale_docs": stale_docs,
        "missing_harness_scripts": missing_harness_scripts,
    }


def print_text(payload: dict[str, object]) -> None:
    print(f"Status: {payload['status']}")
    print(f"Missing paths: {len(payload['missing_paths'])}")
    print(f"Bad names: {len(payload['bad_names'])}")
    print(f"Broken refs: {len(payload['broken_refs'])}")
    print(f"Keyword findings: {len(payload['keyword_findings'])}")
    print(f"Stale docs: {len(payload['stale_docs'])}")
    print(f"Missing harness scripts: {len(payload['missing_harness_scripts'])}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    repo_root = Path.cwd()
    payload = build_payload(repo_root)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_text(payload)
    return 0 if payload["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
