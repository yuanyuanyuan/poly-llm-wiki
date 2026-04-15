import json
import os
import subprocess
import sys

from polywiki.config.agents_rules import build_agents_file, render_agents_file
from polywiki.manifest.service import validate_batch_manifest


def make_project(tmp_path):
    project_root = tmp_path / "demo"
    (project_root / "raw").mkdir(parents=True)
    (project_root / "wiki").mkdir()
    (project_root / ".polywiki" / "preview").mkdir(parents=True)
    agents_file = build_agents_file(
        "demo",
        ingest_types=["meeting", "decision", "note"],
        banned_terms=["secret"],
    )
    (project_root / "AGENTS.md").write_text(
        render_agents_file(agents_file),
        encoding="utf-8",
    )
    return project_root, agents_file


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


def test_validate_batch_manifest_normalizes_fields_and_warnings(tmp_path) -> None:
    project_root, agents_file = make_project(tmp_path)
    existing_path = project_root / "wiki" / "decision_pricing.md"
    existing_path.write_text("# Existing\n", encoding="utf-8")

    batch_id = "550e8400-e29b-41d4-a716-446655440000"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    (batch_root / "wiki").mkdir(parents=True)
    preview_path = batch_root / "wiki" / "decision_pricing.md"
    preview_path.write_text(
        "# Pricing Strategy Adjustment\n\n## Context\n\nsecret launch memo\n",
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
                        "path": "wiki/decision_pricing.md",
                        "template": "decision",
                        "content": "# stale\n",
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    validated = validate_batch_manifest(project_root, batch_id, agents_file)

    assert validated.status == "manifest_ready_with_warnings"
    assert validated.manifest.changes[0].action == "update"
    assert validated.manifest.changes[0].title == "Pricing Strategy Adjustment"
    assert validated.manifest.changes[0].is_new is False
    assert validated.manifest.changes[0].content == preview_path.read_text(
        encoding="utf-8"
    )
    warning_codes = {warning.code for warning in validated.warnings}
    assert "action_changed_to_update" in warning_codes
    assert "missing_required_section" in warning_codes
    assert "banned_term_detected" in warning_codes


def test_manifest_cli_writes_manifest_errors_for_invalid_batch(tmp_path) -> None:
    project_root, _ = make_project(tmp_path)
    batch_id = "550e8400-e29b-41d4-a716-446655440000"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    batch_root.mkdir(parents=True)
    (batch_root / "draft_manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/bad.md",
                "changes": [
                    {
                        "action": "delete",
                        "path": "notes/bad.md",
                        "content": "",
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = run_polywiki(project_root, "manifest", batch_id, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error_code"] == "manifest_validation_error"
    errors_path = batch_root / "manifest_errors.json"
    assert errors_path.is_file()
    errors_payload = json.loads(errors_path.read_text(encoding="utf-8"))
    assert errors_payload["error_code"] == "manifest_validation_error"
    assert errors_payload["details"][0]["field"] == "changes[0].path"


def test_manifest_cli_reports_template_missing(tmp_path) -> None:
    project_root, _ = make_project(tmp_path)
    batch_id = "550e8400-e29b-41d4-a716-446655440000"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    (batch_root / "wiki").mkdir(parents=True)
    (batch_root / "draft_manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/bad.md",
                "changes": [
                    {
                        "action": "create",
                        "path": "wiki/bad.md",
                        "template": "research",
                        "content": "# Bad\n",
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    result = run_polywiki(project_root, "manifest", batch_id, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["error_code"] == "template_missing"


def test_manifest_cli_falls_back_to_existing_manifest_when_draft_missing(tmp_path) -> None:
    project_root, agents_file = make_project(tmp_path)
    batch_id = "550e8400-e29b-41d4-a716-446655440008"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    preview_root = batch_root / "wiki"
    preview_root.mkdir(parents=True)
    preview_path = preview_root / "meeting_notes.md"
    preview_path.write_text(
        "# Team Sync\n\n## Attendees\n\nAlice\n\n## Summary\n\nUpdated preview content\n",
        encoding="utf-8",
    )
    (batch_root / "manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/team-sync.md",
                "generated_at": "2026-04-15T00:00:00Z",
                "changes": [
                    {
                        "action": "create",
                        "path": "wiki/meeting_notes.md",
                        "template": "meeting",
                        "content": "# stale\n",
                    }
                ],
                "warnings": [],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    validated = validate_batch_manifest(project_root, batch_id, agents_file)

    assert validated.status == "manifest_ready_with_warnings"
    assert validated.manifest.changes[0].content == preview_path.read_text(
        encoding="utf-8"
    )
    warning_codes = {warning.code for warning in validated.warnings}
    assert "missing_required_section" in warning_codes
