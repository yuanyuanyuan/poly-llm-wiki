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
    assert (project_root / "raw" / "feedback").is_dir()
    assert (project_root / "wiki").is_dir()
    assert (project_root / ".polywiki" / "preview").is_dir()
    assert (project_root / "schema" / "templates").is_dir()
    assert (project_root / "AGENTS.md").is_file()
    assert (project_root / ".claude" / "skills").is_dir()
    assert not (tmp_path / "AGENTS.md").exists()


def test_init_creates_capture_feedback_skill(tmp_path) -> None:
    result = run_polywiki(tmp_path, "init", "demo", "--json")

    assert result.returncode == 0
    project_root = tmp_path / "demo"
    skill_path = project_root / ".claude" / "skills" / "capture-feedback.md"
    assert skill_path.is_file()

    content = skill_path.read_text(encoding="utf-8")
    assert "name: capture-feedback" in content
    assert "description:" in content
    assert "Capture user feedback" in content
    assert "## 触发条件" in content
    assert "raw/feedback/" in content
    assert "polywiki ingest" in content
