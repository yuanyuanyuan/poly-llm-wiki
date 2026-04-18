import json
import subprocess
import sys
from pathlib import Path


SCRIPT = Path("scripts/harness/check-impact.py").resolve()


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


def make_git_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.email", "polywiki@example.com")
    git(repo, "config", "user.name", "PolyWiki")
    return repo


def commit_all(repo: Path, message: str) -> None:
    git(repo, "add", ".")
    git(repo, "commit", "-m", message)


def test_check_impact_reports_small_change_in_json_and_text(tmp_path) -> None:
    repo = make_git_repo(tmp_path)
    (repo / "notes.md").write_text("# Notes\n", encoding="utf-8")
    commit_all(repo, "initial")
    (repo / "notes.md").write_text("# Notes\n\nUpdated.\n", encoding="utf-8")

    json_result = run_check(repo, "--json")
    assert json_result.returncode == 0
    payload = json.loads(json_result.stdout)
    assert payload["status"] == "ok"
    assert payload["changed_files"] == ["notes.md"]
    assert payload["deleted_lines"] == 0
    assert payload["touched_paths"] == []
    assert payload["impact_level"] == "Small"
    assert payload["triggers"] == []

    text_result = run_check(repo)
    assert text_result.returncode == 0
    assert "Impact level: Small" in text_result.stdout
    assert "Triggers:" in text_result.stdout


def test_check_impact_reports_large_triggers(tmp_path) -> None:
    repo = make_git_repo(tmp_path)
    (repo / "src" / "polywiki" / "ingest").mkdir(parents=True)
    (repo / "docs").mkdir()
    (repo / "notes").mkdir()
    (repo / "src" / "polywiki" / "cli.py").write_text("print('cli')\n", encoding="utf-8")
    (repo / "src" / "polywiki" / "ingest" / "loader.py").write_text(
        "print('loader')\n", encoding="utf-8"
    )
    (repo / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
    (repo / "notes" / "a.md").write_text("# A\n", encoding="utf-8")
    (repo / "notes" / "big.md").write_text("\n".join(f"line {index}" for index in range(15)), encoding="utf-8")
    commit_all(repo, "initial")

    (repo / "src" / "polywiki" / "cli.py").write_text("print('cli changed')\n", encoding="utf-8")
    (repo / "src" / "polywiki" / "ingest" / "loader.py").write_text(
        "print('loader changed')\n", encoding="utf-8"
    )
    (repo / "docs" / "guide.md").write_text("# Guide\n\nUpdated\n", encoding="utf-8")
    (repo / "notes" / "a.md").write_text("# A\n\nUpdated\n", encoding="utf-8")
    (repo / "notes" / "big.md").write_text("short\n", encoding="utf-8")

    result = run_check(repo, "--json")
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["impact_level"] == "Large"
    assert "超过 3 个文件" in payload["triggers"]
    assert "删除超过 10 行" in payload["triggers"]
    assert "src/polywiki/cli.py" in payload["triggers"]
    assert "src/polywiki/ingest/" in payload["triggers"]
    assert "src/polywiki/cli.py" in payload["touched_paths"]
