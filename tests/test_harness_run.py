import json
import subprocess
import sys
from pathlib import Path


SCRIPT = Path("scripts/harness/run.py").resolve()


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        text=True,
        capture_output=True,
    )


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


def commit_all(repo: Path, message: str) -> None:
    git(repo, "add", ".")
    git(repo, "commit", "-m", message)


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.email", "polywiki@example.com")
    git(repo, "config", "user.name", "PolyWiki")

    write_text(repo / "notes.md", "# Notes\n")
    write_text(repo / "src" / "polywiki" / "core.py", "VALUE = 1\n")
    write_text(repo / "tests" / "test_core.py", "def test_value():\n    assert True\n")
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
        write_text(repo / path, "# Title\n\nMUST stay deterministic.\n")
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
    write_text(repo / "rules/README.md", "`rules/meta/00-rule-of-rules.md`\n")
    write_text(repo / "rules/CHECKLIST.md", "`meta/00-rule-of-rules.md`\n")
    write_text(repo / "AGENTS.md", "`rules/README.md`\n")
    write_text(repo / "CLAUDE.md", "`rules/dev/00-pre-action.md`\n")
    write_text(
        repo / "docs" / "RULES-BLINDSPOTS-and-rationale.md",
        "Phase 8 delivered check-impact.py and semantic regression remains backlog.\n",
    )

    commit_all(repo, "initial")
    (repo / "notes.md").write_text("# Notes\n\nUpdated.\n", encoding="utf-8")
    return repo


def test_run_pre_dev_json(tmp_path) -> None:
    repo = make_repo(tmp_path)

    result = run_check(repo, "--pre", "dev", "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["workflow"] == "dev"
    assert payload["failed_checks"] == []
    assert payload["summary"] == {"passed": ["impact"], "failed": [], "not_applicable": []}
    assert payload["checks"] == [
        {
            "name": "impact",
            "status": "passed",
            "command": payload["checks"][0]["command"],
        }
    ]
    assert "check-impact.py" in payload["checks"][0]["command"]


def test_run_pre_rules_json(tmp_path) -> None:
    repo = make_repo(tmp_path)

    result = run_check(repo, "--pre", "rules", "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["workflow"] == "rules"
    assert payload["failed_checks"] == []
    assert payload["summary"] == {"passed": ["rules"], "failed": [], "not_applicable": []}
    assert payload["checks"] == [
        {
            "name": "rules",
            "status": "passed",
            "command": payload["checks"][0]["command"],
        }
    ]
    assert "check-rules.py" in payload["checks"][0]["command"]


def test_run_pre_test_json(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(repo / "src" / "polywiki" / "core.py", "VALUE = 2\n")
    write_text(repo / "tests" / "test_core.py", "def test_value():\n    assert 2 == 2\n")

    result = run_check(repo, "--pre", "test", "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["workflow"] == "test"
    assert payload["failed_checks"] == []
    assert payload["summary"] == {"passed": ["test"], "failed": [], "not_applicable": []}
    assert payload["checks"] == [
        {
            "name": "test",
            "status": "passed",
            "command": payload["checks"][0]["command"],
        }
    ]
    assert "check-test.py" in payload["checks"][0]["command"]


def test_run_pre_commit_json(tmp_path) -> None:
    repo = make_repo(tmp_path)

    result = run_check(repo, "--pre", "commit", "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["workflow"] == "commit"
    assert payload["failed_checks"] == []
    assert payload["summary"] == {"passed": ["commit"], "failed": [], "not_applicable": []}
    assert payload["checks"] == [
        {
            "name": "commit",
            "status": "passed",
            "command": payload["checks"][0]["command"],
        }
    ]
    assert "check-commit.py" in payload["checks"][0]["command"]


def test_run_pre_all_reports_complete_passing_summary(tmp_path) -> None:
    repo = make_repo(tmp_path)

    json_result = run_check(repo, "--pre", "all", "--json")

    assert json_result.returncode == 0
    payload = json.loads(json_result.stdout)
    assert set(payload) == {"status", "workflow", "checks", "failed_checks", "summary"}
    assert payload["status"] == "ok"
    assert payload["workflow"] == "all"
    assert payload["failed_checks"] == []
    assert [check["name"] for check in payload["checks"]] == [
        "impact",
        "test",
        "commit",
        "rules",
    ]
    assert payload["summary"] == {
        "passed": ["impact", "commit", "rules"],
        "failed": [],
        "not_applicable": ["test"],
    }

    text_result = run_check(repo, "--pre", "all")
    assert text_result.returncode == 0
    assert "Harness preflight:" in text_result.stdout
    assert "Passed checks:" in text_result.stdout
    assert "Failed checks:" in text_result.stdout
    assert "Not applicable checks:" in text_result.stdout
    assert "- impact (passed)" in text_result.stdout
    assert "- commit (passed)" in text_result.stdout
    assert "- rules (passed)" in text_result.stdout
    assert "- test (not_applicable)" in text_result.stdout
    assert "- none" in text_result.stdout


def test_run_pre_all_reports_complete_failing_summary(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(repo / "src" / "polywiki" / "core.py", "VALUE = 5\n")

    json_result = run_check(repo, "--pre", "all", "--json")

    assert json_result.returncode == 1
    payload = json.loads(json_result.stdout)
    assert set(payload) == {"status", "workflow", "checks", "failed_checks", "summary"}
    assert payload["status"] == "failed"
    assert payload["workflow"] == "all"
    assert payload["failed_checks"] == ["test"]
    assert [check["name"] for check in payload["checks"]] == [
        "impact",
        "test",
        "commit",
        "rules",
    ]
    assert payload["summary"] == {
        "passed": ["impact", "commit", "rules"],
        "failed": ["test"],
        "not_applicable": [],
    }

    text_result = run_check(repo, "--pre", "all")
    assert text_result.returncode == 1
    assert "Harness preflight:" in text_result.stdout
    assert "Passed checks:" in text_result.stdout
    assert "Failed checks:" in text_result.stdout
    assert "- impact (passed)" in text_result.stdout
    assert "- commit (passed)" in text_result.stdout
    assert "- rules (passed)" in text_result.stdout
    assert "- test (failed)" in text_result.stdout


def test_run_pre_all_fails_when_runtime_docs_are_stale(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(
        repo / "docs" / "RULES-BLINDSPOTS-and-rationale.md",
        "This doc still says Phase 8 future work after scripts landed.\n",
    )

    json_result = run_check(repo, "--pre", "all", "--json")

    assert json_result.returncode == 1
    payload = json.loads(json_result.stdout)
    assert payload["status"] == "failed"
    assert payload["failed_checks"] == ["rules"]
    assert payload["summary"] == {
        "passed": ["impact", "commit"],
        "failed": ["rules"],
        "not_applicable": ["test"],
    }
    assert [check["name"] for check in payload["checks"]] == [
        "impact",
        "test",
        "commit",
        "rules",
    ]
