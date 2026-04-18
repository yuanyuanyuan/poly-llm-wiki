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


def test_ingest_json_output(tmp_path) -> None:
    init_result = run_polywiki(tmp_path, "init", "demo", "--json")
    assert init_result.returncode == 0

    project_root = tmp_path / "demo"
    raw_path = project_root / "raw" / "meeting.md"
    raw_path.write_text(
        "# Weekly Sync\nAttendees: Alice\nAgenda: Launch plan\n",
        encoding="utf-8",
    )

    result = run_polywiki(project_root, "ingest", "raw/meeting.md", "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert sorted(payload) == [
        "batch_id",
        "files_proposed",
        "manifest_path",
        "pages",
        "preview_path",
        "status",
        "warnings",
    ]
    assert payload["status"] == "preview_ready"
    assert payload["files_proposed"] == 1
    assert payload["pages"] == [
        {
            "path": "wiki/meeting_meeting.md",
            "title": "Weekly Sync",
            "is_new": True,
        }
    ]
    assert payload["warnings"] == []
    assert (project_root / payload["preview_path"]).is_dir()
    assert (project_root / payload["manifest_path"]).is_file()


def test_ingest_creates_new_batch_on_repeat_runs(tmp_path) -> None:
    init_result = run_polywiki(tmp_path, "init", "demo", "--json")
    assert init_result.returncode == 0

    project_root = tmp_path / "demo"
    raw_path = project_root / "raw" / "note.txt"
    raw_path.write_text(
        "summary\nkey points\nlaunch blockers\n",
        encoding="utf-8",
    )

    first = run_polywiki(project_root, "ingest", "raw/note.txt", "--json")
    second = run_polywiki(project_root, "ingest", "raw/note.txt", "--json")

    assert first.returncode == 0
    assert second.returncode == 0
    first_payload = json.loads(first.stdout)
    second_payload = json.loads(second.stdout)

    assert first_payload["batch_id"] != second_payload["batch_id"]
    assert first_payload["preview_path"] != second_payload["preview_path"]
    assert (project_root / first_payload["manifest_path"]).is_file()
    assert (project_root / second_payload["manifest_path"]).is_file()


def test_ingest_json_maps_empty_raw_error(tmp_path) -> None:
    init_result = run_polywiki(tmp_path, "init", "demo", "--json")
    assert init_result.returncode == 0

    project_root = tmp_path / "demo"
    empty_dir = project_root / "raw" / "empty"
    empty_dir.mkdir()
    (empty_dir / "skip.png").write_text("image", encoding="utf-8")

    result = run_polywiki(project_root, "ingest", "raw/empty", "--json")

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["status"] == "error"
    assert payload["error_code"] == "empty_raw"
    assert "supported raw inputs" in payload["message"]
