import json
import os
import subprocess
import sys


def run_polywiki(tmp_path, *args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    src_path = os.path.abspath("src")
    env["PYTHONPATH"] = (
        src_path
        if not env.get("PYTHONPATH")
        else os.pathsep.join([src_path, env["PYTHONPATH"]])
    )
    return subprocess.run(
        [sys.executable, "-m", "polywiki", *args],
        cwd=tmp_path,
        check=False,
        env=env,
        text=True,
        capture_output=True,
    )


def test_init_json_output(tmp_path) -> None:
    result = run_polywiki(tmp_path, "init", "demo", "--json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["status"] == "ok"
    assert payload["project_root"].endswith("demo")
    assert "raw" in payload["created_paths"]


def test_init_creates_expected_directories(tmp_path) -> None:
    result = run_polywiki(tmp_path, "init", "demo", "--json")

    assert result.returncode == 0
    project_root = tmp_path / "demo"
    assert (project_root / "raw").is_dir()
    assert (project_root / "wiki").is_dir()
    assert (project_root / ".polywiki" / "preview").is_dir()
    assert (project_root / "schema" / "templates").is_dir()
    assert (project_root / "AGENTS.md").is_file()
    assert not (tmp_path / "AGENTS.md").exists()
