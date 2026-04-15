import json
import os
import subprocess
import sys

from polywiki.config.agents_rules import build_agents_file, render_agents_file


def make_project(tmp_path):
    project_root = tmp_path / "demo"
    (project_root / "raw").mkdir(parents=True)
    (project_root / "wiki").mkdir()
    (project_root / ".polywiki" / "preview").mkdir(parents=True)
    agents_file = build_agents_file("demo")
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


def test_abort_json_output_deletes_preview_batch(tmp_path) -> None:
    project_root = make_project(tmp_path)
    init_git_repo(project_root)
    batch_id = "550e8400-e29b-41d4-a716-446655440006"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    batch_root.mkdir(parents=True)

    result = run_polywiki(project_root, "abort", batch_id, "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload == {
        "batch_id": batch_id,
        "status": "aborted",
        "preview_deleted": True,
        "wiki_restored": True,
    }
    assert not batch_root.exists()


def test_abort_restores_dirty_wiki_to_head(tmp_path) -> None:
    project_root = make_project(tmp_path)
    (project_root / "wiki" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    init_git_repo(project_root)
    batch_id = "550e8400-e29b-41d4-a716-446655440007"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    batch_root.mkdir(parents=True)
    (project_root / "wiki" / "notes.md").write_text("# Dirty\n", encoding="utf-8")

    result = run_polywiki(project_root, "abort", batch_id, "--json")

    assert result.returncode == 0
    assert not batch_root.exists()
    assert (project_root / "wiki" / "notes.md").read_text(encoding="utf-8") == (
        "# Notes\n"
    )
    assert git(project_root, "status", "--porcelain", "--", "wiki").stdout.strip() == ""
