import json
import os
import subprocess
import sys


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


def make_project(tmp_path):
    result = run_polywiki(tmp_path, "init", "demo", "--json")
    assert result.returncode == 0
    return tmp_path / "demo"


def test_init_json_error_uses_shared_envelope_for_bad_global_rules(tmp_path) -> None:
    global_root = tmp_path / ".polywiki" / "global"
    global_root.mkdir(parents=True)
    (global_root / "AGENTS.md").write_text("version: [\n", encoding="utf-8")

    env = os.environ.copy()
    env["HOME"] = str(tmp_path)
    src_path = os.path.abspath("src")
    python_paths = [src_path, *[path for path in sys.path if path]]
    env["PYTHONPATH"] = os.pathsep.join(dict.fromkeys(python_paths))

    result = subprocess.run(
        [sys.executable, "-m", "polywiki", "init", "demo", "--json"],
        cwd=tmp_path,
        check=False,
        env=env,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error_code"] == "yaml_parse_error"
    assert "message" in payload


def test_manifest_json_error_includes_details_with_shared_envelope(tmp_path) -> None:
    project_root = make_project(tmp_path)
    batch_id = "550e8400-e29b-41d4-a716-446655440090"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    batch_root.mkdir(parents=True)
    (batch_root / "draft_manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/bad.md",
                "changes": [{"action": "delete", "path": "notes/bad.md", "content": ""}],
            }
        ),
        encoding="utf-8",
    )

    result = run_polywiki(project_root, "manifest", batch_id, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error_code"] == "manifest_validation_error"
    assert payload["details"][0]["field"] == "changes[0].path"


def test_diff_json_reports_agents_file_errors_without_traceback(tmp_path) -> None:
    project_root = make_project(tmp_path)
    (project_root / "AGENTS.md").write_text("project: []\n", encoding="utf-8")

    result = run_polywiki(
        project_root,
        "diff",
        "550e8400-e29b-41d4-a716-446655440091",
        "--json",
    )

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error_code"] == "agents_validation_error"
    assert "Traceback" not in result.stderr


def test_confirm_json_preserves_manifest_error_details_when_available(tmp_path) -> None:
    project_root = make_project(tmp_path)
    subprocess.run(
        ["git", "init"],
        cwd=project_root,
        check=True,
        text=True,
        capture_output=True,
    )
    batch_id = "550e8400-e29b-41d4-a716-446655440092"
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    batch_root.mkdir(parents=True)
    (batch_root / "draft_manifest.json").write_text(
        json.dumps(
            {
                "version": "0.1",
                "batch_id": batch_id,
                "source_path": "raw/bad.md",
                "changes": [{"action": "delete", "path": "notes/bad.md", "content": ""}],
            }
        ),
        encoding="utf-8",
    )

    result = run_polywiki(project_root, "confirm", batch_id, "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error_code"] == "manifest_validation_error"
    assert payload["details"][0]["field"] == "changes[0].path"


def test_abort_json_uses_shared_envelope_for_missing_batch(tmp_path) -> None:
    project_root = make_project(tmp_path)

    result = run_polywiki(
        project_root,
        "abort",
        "550e8400-e29b-41d4-a716-446655440093",
        "--json",
    )

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload == {
        "status": "error",
        "error_code": "preview_not_found",
        "message": "Preview batch not found: 550e8400-e29b-41d4-a716-446655440093",
    }
