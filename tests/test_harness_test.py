import json
import subprocess
import sys
from pathlib import Path


SCRIPT = Path("scripts/harness/check-test.py").resolve()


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
    write_text(repo / "src" / "polywiki" / "core.py", "VALUE = 1\n")
    write_text(repo / "tests" / "test_core.py", "def test_value():\n    assert True\n")
    write_text(repo / "docs" / "guide.md", "# Guide\n")
    commit_all(repo, "initial")
    return repo


def test_check_test_passes_when_source_and_tests_both_change(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(repo / "src" / "polywiki" / "core.py", "VALUE = 2\n")
    write_text(repo / "tests" / "test_core.py", "def test_value():\n    assert 2 == 2\n")

    result = run_check(repo, "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["source_changes"] == ["src/polywiki/core.py"]
    assert payload["test_changes"] == ["tests/test_core.py"]
    assert payload["reason"] is None


def test_check_test_fails_when_source_changes_without_tests(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(repo / "src" / "polywiki" / "core.py", "VALUE = 3\n")

    result = run_check(repo, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "failed"
    assert payload["source_changes"] == ["src/polywiki/core.py"]
    assert payload["test_changes"] == []
    assert "src/polywiki/" in payload["reason"]
    assert "tests/" in payload["reason"]


def test_check_test_skip_logs_reason_for_source_only_change(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(repo / "src" / "polywiki" / "core.py", "VALUE = 4\n")

    result = run_check(
        repo,
        "--skip",
        "--reason",
        "manual QA already done",
        "--json",
    )

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["source_changes"] == ["src/polywiki/core.py"]
    assert payload["test_changes"] == []
    assert payload["reason"] == "Skipped source-vs-test preflight: manual QA already done"

    skip_log = repo / ".harness-skip-log"
    assert skip_log.exists()
    assert "check-test" in skip_log.read_text(encoding="utf-8")
    assert "manual QA already done" in skip_log.read_text(encoding="utf-8")


def test_check_test_is_not_applicable_for_docs_only_change(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(repo / "docs" / "guide.md", "# Guide\n\nUpdated.\n")

    result = run_check(repo, "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "not_applicable"
    assert payload["source_changes"] == []
    assert payload["test_changes"] == []
    assert payload["reason"] == "No changes under src/polywiki/."
