import json
import subprocess
import sys
from pathlib import Path


SCRIPT = Path("scripts/harness/check-rules.py").resolve()


def run_check(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        check=False,
        text=True,
        capture_output=True,
    )


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def make_rules_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()

    for directory in (
        "rules/meta",
        "rules/dev",
        "rules/test",
        "rules/commit",
        "rules/review",
        "rules/ops",
        "rules/docs",
        "rules/lint",
        "rules/phases",
    ):
        (repo / directory).mkdir(parents=True, exist_ok=True)

    for path in (
        "rules/meta/00-rule-of-rules.md",
        "rules/dev/00-pre-action.md",
        "rules/test/00-test-strategy.md",
        "rules/commit/00-git-hygiene.md",
        "rules/review/00-post-action.md",
        "rules/ops/00-wiki-instance-safety.md",
        "rules/docs/00-doc-hygiene.md",
        "rules/lint/00-lint-strategy.md",
    ):
        write_text(repo / path, "# Title\n\nMUST keep checks deterministic.\n")

    for path in (
        "scripts/harness/check-impact.py",
        "scripts/harness/check-commit.py",
        "scripts/harness/check-test.py",
        "scripts/harness/check-rules.py",
        "scripts/harness/run.py",
        "scripts/harness/install-hooks.py",
    ):
        write_text(repo / path, "#!/usr/bin/env python3\n")

    write_text(repo / "rules/phases/README.md", "# Phases\n")
    write_text(repo / "rules/README.md", "`rules/meta/00-rule-of-rules.md`\n`rules/phases/README.md`\n")
    write_text(
        repo / "rules/CHECKLIST.md",
        "`meta/00-rule-of-rules.md`\n`phases/README.md`\nAgents MUST read rules.\nAgents NEVER skip checks.\n",
    )
    write_text(
        repo / "AGENTS.md",
        "`rules/README.md`\nAgents MUST read `rules/CHECKLIST.md`.\n",
    )
    write_text(
        repo / "CLAUDE.md",
        "`rules/dev/00-pre-action.md`\nAgents NEVER treat this as a rule engine.\n",
    )
    write_text(
        repo / "docs" / "RULES-BLINDSPOTS-and-rationale.md",
        "Phase 8 delivered check-impact.py and semantic regression remains backlog.\n",
    )
    return repo


def test_check_rules_passes_for_valid_fixture(tmp_path) -> None:
    repo = make_rules_repo(tmp_path)

    result = run_check(repo, "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["missing_paths"] == []
    assert payload["bad_names"] == []
    assert payload["broken_refs"] == []
    assert payload["keyword_findings"]
    assert payload["stale_docs"] == []
    assert payload["missing_harness_scripts"] == []
    assert any(finding["keyword"] == "MUST" for finding in payload["keyword_findings"])
    assert (repo / "rules" / "phases").exists()


def test_check_rules_fails_for_broken_reference(tmp_path) -> None:
    repo = make_rules_repo(tmp_path)
    write_text(repo / "AGENTS.md", "`rules/README.md`\n`rules/missing.md`\n")

    result = run_check(repo, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "failed"
    assert payload["missing_paths"] == []
    assert payload["bad_names"] == []
    assert payload["broken_refs"] == [{"file": "AGENTS.md", "reference": "rules/missing.md"}]


def test_check_rules_fails_for_stale_docs_health_finding(tmp_path) -> None:
    repo = make_rules_repo(tmp_path)
    write_text(
        repo / "docs" / "RULES-BLINDSPOTS-and-rationale.md",
        "This still says Phase 8 future work even though scripts exist.\n",
    )

    result = run_check(repo, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "failed"
    assert payload["broken_refs"] == []
    assert payload["missing_harness_scripts"] == []
    assert payload["stale_docs"] == [
        {
            "file": "docs/RULES-BLINDSPOTS-and-rationale.md",
            "line": 1,
            "pattern": "Phase 8 future work",
            "text": "This still says Phase 8 future work even though scripts exist.",
        }
    ]
