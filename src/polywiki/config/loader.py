from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from polywiki.config.agents_rules import AgentsRuleValidationError
from polywiki.config.models import RuntimeSettings


RULE_FILENAMES = ("AGENTS.md", "global.yaml", "defaults.yaml")


def load_global_defaults(root: Path) -> RuntimeSettings:
    return _load_first_rules_file(root)


def load_project_overrides(root: Path) -> RuntimeSettings:
    return _load_first_rules_file(root)


def merge_effective_rules(
    global_rules: RuntimeSettings,
    project_rules: RuntimeSettings,
) -> RuntimeSettings:
    """Merge rule models with shallow project-over-global replacement only."""
    global_data = global_rules.model_dump(exclude_none=True)
    project_data = project_rules.model_dump(exclude_none=True)
    merged = {**global_data, **project_data}
    return RuntimeSettings.model_validate(merged)


def load_effective_rules(
    project_root: Path,
    global_root: Path | None = None,
) -> RuntimeSettings:
    defaults = load_global_defaults(global_root) if global_root else RuntimeSettings()
    overrides = load_project_overrides(project_root)
    return merge_effective_rules(defaults, overrides)


def _load_first_rules_file(root: Path) -> RuntimeSettings:
    for filename in RULE_FILENAMES:
        candidate = root / filename
        if candidate.exists():
            return _load_rules_file(candidate)
    return RuntimeSettings()


def _load_rules_file(path: Path) -> RuntimeSettings:
    try:
        content = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise AgentsRuleValidationError(
            error_code="yaml_parse_error",
            message=f"Failed to parse YAML in {path}",
            details=[{"error": str(exc)}],
        ) from exc
    if not isinstance(content, dict):
        raise AgentsRuleValidationError(
            error_code="yaml_parse_error",
            message=f"Rules file must contain a top-level mapping: {path}",
            details=[{"value_type": type(content).__name__}],
        )
    try:
        return RuntimeSettings.model_validate(_strip_null_values(content))
    except ValidationError as exc:
        raise AgentsRuleValidationError(
            error_code="yaml_parse_error",
            message=f"Invalid rules file schema in {path}",
            details=exc.errors(),
        ) from exc


def _strip_null_values(data: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in data.items() if value is not None}
