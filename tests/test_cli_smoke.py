import os
import subprocess
import sys


def run_polywiki(*args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    src_path = os.path.abspath("src")
    env["PYTHONPATH"] = (
        src_path
        if not env.get("PYTHONPATH")
        else os.pathsep.join([src_path, env["PYTHONPATH"]])
    )
    return subprocess.run(
        [sys.executable, "-m", "polywiki", *args],
        check=False,
        env=env,
        text=True,
        capture_output=True,
    )


def test_root_help() -> None:
    result = run_polywiki("--help")

    assert result.returncode == 0
    assert "PolyWiki" in result.stdout


def test_init_command_visible() -> None:
    result = run_polywiki("--help")

    assert result.returncode == 0
    assert "init" in result.stdout
