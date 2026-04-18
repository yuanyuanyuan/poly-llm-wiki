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


def git(project_root, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=project_root,
        check=True,
        text=True,
        capture_output=True,
    )


def init_project(tmp_path):
    result = run_polywiki(tmp_path, "init", "demo", "--json")
    assert result.returncode == 0
    project_root = tmp_path / "demo"
    git(project_root, "init")
    git(project_root, "config", "user.email", "polywiki@example.com")
    git(project_root, "config", "user.name", "PolyWiki")
    git(project_root, "add", ".")
    git(project_root, "commit", "-m", "initial")
    return project_root


def test_preview_batches_coexist_across_confirm_and_abort(tmp_path) -> None:
    project_root = init_project(tmp_path)
    first_raw = project_root / "raw" / "alpha.md"
    second_raw = project_root / "raw" / "beta.md"
    first_raw.write_text("# Alpha\n\nlaunch note\n", encoding="utf-8")
    second_raw.write_text("# Beta\n\nresearch note\n", encoding="utf-8")

    first_result = run_polywiki(project_root, "ingest", "raw/alpha.md", "--json")
    second_result = run_polywiki(project_root, "ingest", "raw/beta.md", "--json")

    assert first_result.returncode == 0
    assert second_result.returncode == 0
    first_payload = json.loads(first_result.stdout)
    second_payload = json.loads(second_result.stdout)

    first_preview = project_root / first_payload["preview_path"]
    second_preview = project_root / second_payload["preview_path"]
    assert first_preview.is_dir()
    assert second_preview.is_dir()
    assert first_payload["batch_id"] != second_payload["batch_id"]

    confirm_result = run_polywiki(
        project_root,
        "confirm",
        first_payload["batch_id"],
        "--json",
    )

    assert confirm_result.returncode == 0
    first_page_path = project_root / first_payload["pages"][0]["path"]
    assert first_page_path.is_file()
    assert second_preview.is_dir()

    abort_result = run_polywiki(
        project_root,
        "abort",
        second_payload["batch_id"],
        "--json",
    )

    assert abort_result.returncode == 0
    assert not second_preview.exists()
    assert first_preview.is_dir()
    assert first_page_path.read_text(encoding="utf-8").startswith("# Alpha")
    assert git(project_root, "status", "--porcelain", "--", "wiki").stdout.strip() == ""


def test_confirm_does_not_delete_sibling_preview_batch(tmp_path) -> None:
    project_root = init_project(tmp_path)
    raw_root = project_root / "raw"
    (raw_root / "one.md").write_text("# One\n\nnote\n", encoding="utf-8")
    (raw_root / "two.md").write_text("# Two\n\nnote\n", encoding="utf-8")

    one_result = run_polywiki(project_root, "ingest", "raw/one.md", "--json")
    two_result = run_polywiki(project_root, "ingest", "raw/two.md", "--json")
    assert one_result.returncode == 0
    assert two_result.returncode == 0
    one_payload = json.loads(one_result.stdout)
    two_payload = json.loads(two_result.stdout)

    confirm_result = run_polywiki(
        project_root,
        "confirm",
        one_payload["batch_id"],
        "--json",
    )

    assert confirm_result.returncode == 0
    assert (project_root / one_payload["preview_path"]).is_dir()
    assert (project_root / two_payload["preview_path"]).is_dir()
    sibling_preview_file = (
        project_root / two_payload["preview_path"] / two_payload["pages"][0]["path"]
    )
    assert sibling_preview_file.read_text(
        encoding="utf-8"
    ).startswith("# Two")
