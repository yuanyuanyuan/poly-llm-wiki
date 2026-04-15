import json
import os
import subprocess
import sys

from polywiki.apply.indexing import generate_index_content, merge_index_content
from polywiki.config.agents_rules import build_agents_file, render_agents_file
from polywiki.ingest.manifest import ManifestChange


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


def test_diff_json_output_includes_create_update_delete(tmp_path) -> None:
    project_root = make_project(tmp_path)
    (project_root / "wiki" / "update.md").write_text("# Old\n", encoding="utf-8")
    (project_root / "wiki" / "delete.md").write_text("# Delete me\n", encoding="utf-8")

    batch_id = "550e8400-e29b-41d4-a716-446655440001"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    (batch_root / "wiki").mkdir(parents=True)
    (batch_root / "wiki" / "create.md").write_text("# New file\n", encoding="utf-8")
    (batch_root / "wiki" / "update.md").write_text("# Updated\n", encoding="utf-8")
    (batch_root / "draft_manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/source.md",
                "changes": [
                    {
                        "action": "create",
                        "path": "wiki/create.md",
                        "content": "# stale\n",
                    },
                    {
                        "action": "update",
                        "path": "wiki/update.md",
                        "content": "# stale\n",
                    },
                    {
                        "action": "delete",
                        "path": "wiki/delete.md",
                        "content": "",
                    },
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = run_polywiki(project_root, "diff", batch_id, "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "diff_ready"
    actions = {change["path"]: change["action"] for change in payload["changes"]}
    assert actions == {
        "wiki/create.md": "create",
        "wiki/update.md": "update",
        "wiki/delete.md": "delete",
    }
    delete_diff = next(
        change["diff"] for change in payload["changes"] if change["path"] == "wiki/delete.md"
    )
    assert "--- a/wiki/delete.md" in delete_diff
    assert "+++ b/wiki/delete.md" in delete_diff


def test_diff_text_output_contains_unified_diff(tmp_path) -> None:
    project_root = make_project(tmp_path)
    (project_root / "wiki" / "page.md").write_text("# Old\n", encoding="utf-8")

    batch_id = "550e8400-e29b-41d4-a716-446655440002"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    (batch_root / "wiki").mkdir(parents=True)
    (batch_root / "wiki" / "page.md").write_text("# New\n", encoding="utf-8")
    (batch_root / "draft_manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/page.md",
                "changes": [
                    {
                        "action": "update",
                        "path": "wiki/page.md",
                        "content": "# stale\n",
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = run_polywiki(project_root, "diff", batch_id)

    assert result.returncode == 0
    assert "--- a/wiki/page.md" in result.stdout
    assert "+++ b/wiki/page.md" in result.stdout


def test_index_helpers_complete_missing_links_and_flag_dead_links(tmp_path) -> None:
    project_root = make_project(tmp_path)
    wiki_root = project_root / "wiki"
    (wiki_root / "pricing.md").write_text("# Pricing\n", encoding="utf-8")
    (wiki_root / "notes.md").write_text("# Notes\n", encoding="utf-8")

    base = generate_index_content(wiki_root, "markdown")
    assert "[Pricing](wiki/pricing.md)" in base

    merged, warnings = merge_index_content(
        "# Index\n\n- [Ghost](wiki/ghost.md)\n",
        [
            ManifestChange(
                action="create",
                path="wiki/notes.md",
                title="Notes",
                template="note",
                content="# Notes\n",
                is_new=True,
            )
        ],
        "markdown",
        wiki_root,
    )

    assert "[Notes](wiki/notes.md)" in merged
    warning_codes = {warning.code for warning in warnings}
    assert "index_incomplete" in warning_codes
    assert "index_dead_link" in warning_codes
