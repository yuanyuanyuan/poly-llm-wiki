import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone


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


def set_batch_age(batch_root, *, days_old: int) -> None:
    modified_at = datetime.now(timezone.utc) - timedelta(days=days_old)
    timestamp = modified_at.timestamp()
    os.utime(batch_root, (timestamp, timestamp))


def test_cleanup_json_deletes_only_stale_preview_batches(tmp_path) -> None:
    project_root = make_project(tmp_path)
    preview_root = project_root / ".polywiki" / "preview"
    old_batch = preview_root / "550e8400-e29b-41d4-a716-446655440101"
    new_batch = preview_root / "550e8400-e29b-41d4-a716-446655440102"
    (old_batch / "wiki").mkdir(parents=True)
    (new_batch / "wiki").mkdir(parents=True)
    (old_batch / "wiki" / "old.md").write_text("# Old\n", encoding="utf-8")
    (new_batch / "wiki" / "new.md").write_text("# New\n", encoding="utf-8")
    set_batch_age(old_batch, days_old=31)
    set_batch_age(new_batch, days_old=2)

    result = run_polywiki(project_root, "cleanup", "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "cleanup_complete"
    assert payload["retention_days"] == 30
    assert payload["deleted_batches"] == [old_batch.name]
    assert payload["retained_batches"] == [new_batch.name]
    assert payload["deleted_count"] == 1
    assert payload["retained_count"] == 1
    assert not old_batch.exists()
    assert new_batch.exists()


def test_cleanup_text_output_reports_deleted_and_retained_batches(tmp_path) -> None:
    project_root = make_project(tmp_path)
    preview_root = project_root / ".polywiki" / "preview"
    old_batch = preview_root / "550e8400-e29b-41d4-a716-446655440103"
    fresh_batch = preview_root / "550e8400-e29b-41d4-a716-446655440104"
    old_batch.mkdir(parents=True)
    fresh_batch.mkdir(parents=True)
    set_batch_age(old_batch, days_old=45)
    set_batch_age(fresh_batch, days_old=1)

    result = run_polywiki(project_root, "cleanup")

    assert result.returncode == 0
    assert "Deleted 1 preview batch(es) older than 30 days." in result.stdout
    assert old_batch.name in result.stdout
    assert fresh_batch.name in result.stdout
