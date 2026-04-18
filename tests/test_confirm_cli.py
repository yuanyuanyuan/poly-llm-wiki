import json
import os
import stat
import subprocess
import sys

from polywiki.config.agents_rules import build_agents_file, render_agents_file


def make_project(tmp_path):
    project_root = tmp_path / "demo"
    (project_root / "raw").mkdir(parents=True)
    (project_root / "wiki").mkdir()
    (project_root / ".polywiki" / "preview").mkdir(parents=True)
    agents_file = build_agents_file(
        "demo",
        ingest_types=["meeting", "decision", "note"],
        link_style="markdown",
    )
    (project_root / "AGENTS.md").write_text(
        render_agents_file(agents_file),
        encoding="utf-8",
    )
    return project_root


def run_polywiki(cwd, *args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    src_path = os.path.abspath("src")
    env["PYTHONPATH"] = (
        src_path
        if not env.get("PYTHONPATH")
        else os.pathsep.join([src_path, env["PYTHONPATH"]])
    )
    return subprocess.run(
        [sys.executable, "-m", "polywiki", *args],
        cwd=cwd,
        check=False,
        env=env,
        text=True,
        capture_output=True,
    )


def git(project_root, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=project_root,
        check=True,
        text=True,
        capture_output=True,
    )


def init_git_repo(project_root) -> None:
    git(project_root, "init")
    git(project_root, "config", "user.email", "polywiki@example.com")
    git(project_root, "config", "user.name", "PolyWiki")
    git(project_root, "add", ".")
    git(project_root, "commit", "-m", "initial")


def prepare_batch(project_root, batch_id: str) -> None:
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    (batch_root / "wiki").mkdir(parents=True)
    (batch_root / "wiki" / "pricing.md").write_text(
        "# Pricing\n\n## Summary\n\nUpdated plan\n",
        encoding="utf-8",
    )
    (batch_root / "draft_manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/pricing.md",
                "changes": [
                    {
                        "action": "create",
                        "path": "wiki/pricing.md",
                        "template": "note",
                        "content": "# stale\n",
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def test_confirm_json_output_applies_batch_and_commits(tmp_path) -> None:
    project_root = make_project(tmp_path)
    init_git_repo(project_root)
    batch_id = "550e8400-e29b-41d4-a716-446655440003"
    prepare_batch(project_root, batch_id)

    result = run_polywiki(project_root, "confirm", batch_id, "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "applied"
    assert payload["batch_id"] == batch_id
    assert payload["files_written"] == 2
    assert (project_root / "wiki" / "pricing.md").read_text(encoding="utf-8").startswith(
        "# Pricing"
    )
    index_content = (project_root / "wiki" / "index.md").read_text(encoding="utf-8")
    assert "[Pricing](wiki/pricing.md)" in index_content
    assert git(project_root, "status", "--porcelain", "--", "wiki").stdout.strip() == ""


def test_confirm_blocks_dirty_working_tree(tmp_path) -> None:
    project_root = make_project(tmp_path)
    (project_root / "wiki" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    init_git_repo(project_root)
    batch_id = "550e8400-e29b-41d4-a716-446655440004"
    prepare_batch(project_root, batch_id)
    (project_root / "wiki" / "notes.md").write_text("# Dirty\n", encoding="utf-8")

    result = run_polywiki(project_root, "confirm", batch_id, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["error_code"] == "dirty_working_tree"


def test_confirm_rolls_back_when_commit_fails(tmp_path) -> None:
    project_root = make_project(tmp_path)
    (project_root / "wiki" / "pricing.md").write_text("# Old pricing\n", encoding="utf-8")
    init_git_repo(project_root)
    batch_id = "550e8400-e29b-41d4-a716-446655440005"
    prepare_batch(project_root, batch_id)

    hook_path = project_root / ".git" / "hooks" / "pre-commit"
    hook_path.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
    hook_path.chmod(hook_path.stat().st_mode | stat.S_IEXEC)

    result = run_polywiki(project_root, "confirm", batch_id, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["error_code"] == "git_commit_failed"
    assert (project_root / "wiki" / "pricing.md").read_text(encoding="utf-8") == (
        "# Old pricing\n"
    )
    assert git(project_root, "status", "--porcelain", "--", "wiki").stdout.strip() == ""
