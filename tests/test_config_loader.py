import pytest
from pydantic import ValidationError

from polywiki.config.loader import (
    load_effective_rules,
    merge_effective_rules,
)
from polywiki.config.models import RuntimeSettings


def test_project_overrides_replace_global_values(tmp_path) -> None:
    global_rules = RuntimeSettings(
        project={"name": "global", "domain": "research"},
        templates={"decision": {"required_sections": ["Context"]}},
    )
    project_rules = RuntimeSettings(
        project={"name": "project"},
        templates={"meeting": {"required_sections": ["Summary"]}},
    )

    merged = merge_effective_rules(global_rules, project_rules)

    assert merged.project == {"name": "project"}
    assert merged.templates == {"meeting": {"required_sections": ["Summary"]}}


def test_unknown_keys_are_rejected_by_runtime_model(tmp_path) -> None:
    with pytest.raises(ValidationError):
        RuntimeSettings.model_validate({"unsupported": True})


def test_load_effective_rules_from_global_and_project_files(tmp_path) -> None:
    global_root = tmp_path / "global"
    project_root = tmp_path / "project"
    global_root.mkdir()
    project_root.mkdir()
    (global_root / "AGENTS.md").write_text(
        "version: '0.1'\nlink_style: markdown\n",
        encoding="utf-8",
    )
    (project_root / "AGENTS.md").write_text(
        "version: '0.1'\nlink_style: wikilink\n",
        encoding="utf-8",
    )

    merged = load_effective_rules(project_root, global_root)

    assert merged.link_style == "wikilink"
