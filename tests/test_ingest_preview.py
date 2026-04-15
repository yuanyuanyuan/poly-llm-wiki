import json

from polywiki.config.agents_rules import build_agents_file, render_agents_file
from polywiki.ingest.discovery import discover_raw_sources
from polywiki.ingest.preview import build_page_proposal, compile_preview_batch
from polywiki.ingest.suggestions import suggest_template


def make_project(tmp_path):
    project_root = tmp_path / "demo"
    (project_root / "raw").mkdir(parents=True)
    (project_root / "wiki").mkdir()
    (project_root / ".polywiki" / "preview").mkdir(parents=True)
    agents_file = build_agents_file(
        "demo",
        ingest_types=["meeting", "decision", "note"],
    )
    (project_root / "AGENTS.md").write_text(
        render_agents_file(agents_file),
        encoding="utf-8",
    )
    return project_root, agents_file


def test_build_page_proposal_marks_existing_wiki_target_as_update(tmp_path) -> None:
    project_root, agents_file = make_project(tmp_path)
    source_path = project_root / "raw" / "meeting-notes.md"
    source_path.write_text(
        "# Weekly Sync\nAttendees: Alice\nAgenda: Pricing\n",
        encoding="utf-8",
    )
    existing_target = project_root / "wiki" / "meeting_meeting_notes.md"
    existing_target.write_text("# Old\n", encoding="utf-8")

    source = discover_raw_sources(source_path)[0]
    suggestion = suggest_template(source, agents_file)
    proposal = build_page_proposal(project_root, source, suggestion, agents_file)

    assert proposal.action == "update"
    assert proposal.is_new is False
    assert proposal.path == "wiki/meeting_meeting_notes.md"
    assert proposal.title == "Weekly Sync"
    assert "## Attendees" in proposal.content
    assert "Attendees: Alice" in proposal.content


def test_compile_preview_batch_creates_manifest_and_wiki_files(tmp_path) -> None:
    project_root, agents_file = make_project(tmp_path)
    source_path = project_root / "raw" / "decision.md"
    source_path.write_text(
        "# Pricing Strategy Adjustment\nDecision: Raise price\nConsequences: Monitor churn\n",
        encoding="utf-8",
    )

    source = discover_raw_sources(source_path)[0]
    suggestion = suggest_template(source, agents_file)
    proposal = build_page_proposal(project_root, source, suggestion, agents_file)
    batch = compile_preview_batch(project_root, source_path, [proposal])

    preview_root = project_root / batch.preview_path
    preview_file = preview_root / proposal.path
    manifest_path = project_root / batch.manifest_path

    assert batch.status == "preview_ready"
    assert batch.files_proposed == 1
    assert batch.pages[0].path == proposal.path
    assert preview_root.is_dir()
    assert preview_file.is_file()
    assert manifest_path.is_file()
    assert preview_file.read_text(encoding="utf-8").startswith(
        "# Pricing Strategy Adjustment"
    )

    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert payload["version"] == "0.1"
    assert payload["batch_id"] == batch.batch_id
    assert payload["source_path"] == "raw/decision.md"
    assert payload["generated_at"].endswith("Z")
    assert payload["changes"] == [
        {
            "action": "create",
            "path": "wiki/decision_decision.md",
            "title": "Pricing Strategy Adjustment",
            "template": "decision",
            "content": proposal.content,
            "is_new": True,
        }
    ]
    assert payload["warnings"] == []


def test_compile_preview_batch_is_immutable_across_runs(tmp_path) -> None:
    project_root, agents_file = make_project(tmp_path)
    source_path = project_root / "raw" / "sync.txt"
    source_path.write_text(
        "会议记录\n参会人: Alice\n议题: Launch readiness\n",
        encoding="utf-8",
    )

    source = discover_raw_sources(source_path)[0]
    suggestion = suggest_template(source, agents_file)
    proposal = build_page_proposal(project_root, source, suggestion, agents_file)

    first_batch = compile_preview_batch(project_root, source_path, [proposal])
    second_batch = compile_preview_batch(project_root, source_path, [proposal])

    assert first_batch.batch_id != second_batch.batch_id
    assert first_batch.preview_path != second_batch.preview_path
    assert (project_root / first_batch.preview_path / proposal.path).is_file()
    assert (project_root / second_batch.preview_path / proposal.path).is_file()
    assert (project_root / first_batch.manifest_path).is_file()
    assert (project_root / second_batch.manifest_path).is_file()
