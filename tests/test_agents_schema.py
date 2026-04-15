import os
import subprocess
import sys
from pathlib import Path

import pytest

from polywiki.config.agents_rules import (
    AgentsRuleValidationError,
    load_agents_file,
)


def test_accepts_valid_agents_file(tmp_path) -> None:
    agents_path = tmp_path / "AGENTS.md"
    agents_path.write_text(
        """version: "0.1"
project:
  name: demo
  domain: product
  ingest_types:
    - meeting
    - note
link_style: markdown
owner_inference: true
auto_summary: false
actions_file: false
templates:
  decision:
    required_sections:
      - Context
      - Options
      - Decision
      - Consequences
constraints:
  banned_terms:
    - stealth
  decision_requires_topic_link: false
""",
        encoding="utf-8",
    )

    agents_file = load_agents_file(agents_path)

    assert agents_file.project.name == "demo"
    assert agents_file.project.domain == "product"
    assert agents_file.link_style == "markdown"
    assert agents_file.constraints.banned_terms == ["stealth"]


def test_rejects_missing_project_name(tmp_path) -> None:
    agents_path = tmp_path / "AGENTS.md"
    agents_path.write_text(
        """version: "0.1"
project:
  domain: research
  ingest_types:
    - meeting
""",
        encoding="utf-8",
    )

    with pytest.raises(AgentsRuleValidationError) as exc_info:
        load_agents_file(agents_path)

    assert exc_info.value.error_code == "agents_validation_error"
    assert any(detail["loc"] == ("project", "name") for detail in exc_info.value.details)


def test_rejects_invalid_link_style(tmp_path) -> None:
    agents_path = tmp_path / "AGENTS.md"
    agents_path.write_text(
        """version: "0.1"
project:
  name: demo
  domain: research
  ingest_types:
    - note
link_style: html
""",
        encoding="utf-8",
    )

    with pytest.raises(AgentsRuleValidationError) as exc_info:
        load_agents_file(agents_path)

    assert exc_info.value.error_code == "agents_validation_error"
    assert any(detail["loc"] == ("link_style",) for detail in exc_info.value.details)


def test_init_generates_agents_file_that_validates(tmp_path) -> None:
    env = os.environ.copy()
    src_path = str((Path(__file__).resolve().parents[1] / "src").resolve())
    env["PYTHONPATH"] = src_path
    input_text = "\n".join(
        [
            "",
            "engineering",
            "meeting,decision,note",
            "markdown",
            "y",
            "n",
            "y",
            "legacy",
        ],
    )
    result = subprocess.run(
        [sys.executable, "-m", "polywiki", "init", "demo"],
        cwd=tmp_path,
        input=f"{input_text}\n",
        text=True,
        check=False,
        env=env,
        capture_output=True,
    )

    assert result.returncode == 0, result.stderr

    agents_file = load_agents_file(tmp_path / "demo" / "AGENTS.md")

    assert agents_file.project.domain == "engineering"
    assert agents_file.link_style == "markdown"
    assert agents_file.actions_file is True
