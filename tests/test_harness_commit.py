import json
import os
import subprocess
import sys
from pathlib import Path


CHECK_SCRIPT = Path("scripts/harness/check-commit.py").resolve()
INSTALL_SCRIPT = Path("scripts/harness/install-hooks.py").resolve()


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
        [sys.executable, str(CHECK_SCRIPT), *args],
        cwd=cwd,
        check=False,
        text=True,
        capture_output=True,
    )


def run_install(cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(INSTALL_SCRIPT)],
        cwd=cwd,
        check=False,
        text=True,
        capture_output=True,
    )


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init")
    git(repo, "config", "user.email", "polywiki@example.com")
    git(repo, "config", "user.name", "PolyWiki")
    write_text(repo / "README.md", "# Demo\n")
    git(repo, "add", "README.md")
    git(repo, "commit", "-m", "chore: initial")
    return repo


def test_invalid_commit_message_fails_commit_msg_path(tmp_path) -> None:
    repo = make_repo(tmp_path)
    message_file = repo / "message.txt"
    message_file.write_text("bad message\n", encoding="utf-8")

    result = run_check(
        repo,
        "--hook",
        "commit-msg",
        "--commit-msg-file",
        str(message_file),
        "--json",
    )

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "failed"
    assert payload["hook"] == "commit-msg"
    assert payload["hard_blockers"] == []
    assert payload["policy_failures"]


def test_staged_env_file_fails_pre_commit_path(tmp_path) -> None:
    repo = make_repo(tmp_path)
    write_text(repo / ".env", "TOKEN=secret\n")
    git(repo, "add", ".env")

    result = run_check(repo, "--hook", "pre-commit", "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "failed"
    assert payload["hook"] == "pre-commit"
    assert payload["policy_failures"] == []
    assert payload["hard_blockers"][0]["path"] == ".env"


def test_install_hooks_creates_executable_managed_hooks(tmp_path) -> None:
    repo = make_repo(tmp_path)

    result = run_install(repo)

    assert result.returncode == 0
    assert "Installed hooks:" in result.stdout
    assert "- pre-commit" in result.stdout
    assert "- commit-msg" in result.stdout

    pre_commit = repo / ".git" / "hooks" / "pre-commit"
    commit_msg = repo / ".git" / "hooks" / "commit-msg"
    assert pre_commit.exists()
    assert commit_msg.exists()
    assert os.access(pre_commit, os.X_OK)
    assert os.access(commit_msg, os.X_OK)
    assert (
        "python3 scripts/harness/check-commit.py --hook pre-commit"
        in pre_commit.read_text(encoding="utf-8")
    )
    assert (
        'python3 scripts/harness/check-commit.py --hook commit-msg --commit-msg-file "$1"'
        in commit_msg.read_text(encoding="utf-8")
    )

    first_pre_commit = pre_commit.read_text(encoding="utf-8")
    first_commit_msg = commit_msg.read_text(encoding="utf-8")
    second_result = run_install(repo)

    assert second_result.returncode == 0
    assert pre_commit.read_text(encoding="utf-8") == first_pre_commit
    assert commit_msg.read_text(encoding="utf-8") == first_commit_msg
    assert pre_commit.read_text(encoding="utf-8").count("check-commit.py") == 1
    assert commit_msg.read_text(encoding="utf-8").count("check-commit.py") == 1


def test_policy_skip_logs_reason_but_hard_blocker_still_fails(tmp_path) -> None:
    repo = make_repo(tmp_path)
    message_file = repo / "message.txt"
    message_file.write_text("bad message\n", encoding="utf-8")

    skipped = run_check(
        repo,
        "--hook",
        "commit-msg",
        "--commit-msg-file",
        str(message_file),
        "--skip",
        "--reason",
        "temporary release note",
        "--json",
    )

    assert skipped.returncode == 0
    skip_payload = json.loads(skipped.stdout)
    assert skip_payload["status"] == "ok"
    assert skip_payload["skipped"] is True
    skip_log = repo / ".harness-skip-log"
    assert skip_log.exists()
    assert "commit-msg" in skip_log.read_text(encoding="utf-8")
    assert "temporary release note" in skip_log.read_text(encoding="utf-8")

    write_text(repo / ".env", "TOKEN=secret\n")
    git(repo, "add", ".env")
    blocked = run_check(
        repo,
        "--hook",
        "pre-commit",
        "--skip",
        "--reason",
        "force env",
        "--json",
    )

    assert blocked.returncode == 1
    blocked_payload = json.loads(blocked.stdout)
    assert blocked_payload["status"] == "failed"
    assert blocked_payload["skipped"] is False
    assert blocked_payload["hard_blockers"][0]["path"] == ".env"
    assert "force env" not in skip_log.read_text(encoding="utf-8")
