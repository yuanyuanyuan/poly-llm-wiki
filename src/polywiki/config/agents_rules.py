from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from polywiki.config.models import RuntimeSettings


AGENTS_VERSION = "0.1"
DEFAULT_INGEST_TYPES = ["meeting", "decision", "note"]
ALLOWED_INGEST_TYPES = (
    "meeting",
    "decision",
    "competitor",
    "research",
    "daily",
    "note",
)
DEFAULT_TEMPLATE_SECTIONS = {
    "decision": ["Context", "Options", "Decision", "Consequences"],
    "meeting": ["Attendees", "Summary", "Decisions", "Action Items"],
    "note": ["Summary", "Key Points"],
}

ProjectDomain = Literal["product", "research", "personal", "engineering", "other"]
LinkStyle = Literal["wikilink", "markdown"]
IngestType = Literal[
    "meeting",
    "decision",
    "competitor",
    "research",
    "daily",
    "note",
]


class AgentsRuleValidationError(ValueError):
    def __init__(
        self,
        error_code: str,
        message: str,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.error_code = error_code
        self.message = message
        self.details = details or []


class TemplateRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    required_sections: list[str] = Field(default_factory=list)

    @field_validator("required_sections")
    @classmethod
    def validate_required_sections(cls, value: list[str]) -> list[str]:
        normalized = [section.strip() for section in value if section.strip()]
        if not normalized:
            raise ValueError("required_sections must include at least one heading")
        return normalized


class ConstraintsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    banned_terms: list[str] = Field(default_factory=list)
    decision_requires_topic_link: bool = False

    @field_validator("banned_terms")
    @classmethod
    def validate_banned_terms(cls, value: list[str]) -> list[str]:
        return [term.strip() for term in value if term.strip()]


class ProjectConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    domain: ProjectDomain = "other"
    ingest_types: list[IngestType] = Field(
        default_factory=lambda: DEFAULT_INGEST_TYPES.copy(),
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("project.name must not be empty")
        return normalized

    @field_validator("ingest_types")
    @classmethod
    def validate_ingest_types(cls, value: list[str]) -> list[str]:
        ordered: list[str] = []
        for item in value:
            if item not in ordered:
                ordered.append(item)
        if not ordered:
            raise ValueError("project.ingest_types must not be empty")
        return ordered


class AgentsFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: Literal["0.1"] = AGENTS_VERSION
    project: ProjectConfig
    link_style: LinkStyle = "wikilink"
    owner_inference: bool = False
    auto_summary: bool = False
    actions_file: bool = False
    templates: dict[str, TemplateRule] = Field(default_factory=dict)
    constraints: ConstraintsConfig = Field(default_factory=ConstraintsConfig)

    @field_validator("templates", mode="before")
    @classmethod
    def default_templates(
        cls,
        value: dict[str, Any] | None,
    ) -> dict[str, dict[str, list[str]]]:
        if not value:
            return default_template_rule_data()
        merged = default_template_rule_data()
        for key, template_value in value.items():
            merged[key] = template_value
        return merged


def default_template_rule_data() -> dict[str, dict[str, list[str]]]:
    return {
        key: {"required_sections": sections.copy()}
        for key, sections in DEFAULT_TEMPLATE_SECTIONS.items()
    }


def build_agents_file(
    project_name: str,
    settings: RuntimeSettings | None = None,
    *,
    domain: ProjectDomain | None = None,
    ingest_types: list[str] | None = None,
    link_style: LinkStyle | None = None,
    owner_inference: bool | None = None,
    auto_summary: bool | None = None,
    actions_file: bool | None = None,
    banned_terms: list[str] | None = None,
) -> AgentsFile:
    settings = settings or RuntimeSettings()
    settings_data = settings.model_dump(exclude_none=True)

    project_data = dict(settings_data.get("project") or {})
    project_data["name"] = project_name
    project_data["domain"] = domain or project_data.get("domain") or "other"
    project_data["ingest_types"] = (
        ingest_types
        or project_data.get("ingest_types")
        or DEFAULT_INGEST_TYPES.copy()
    )

    constraints_data = {
        "banned_terms": [],
        "decision_requires_topic_link": False,
        **dict(settings_data.get("constraints") or {}),
    }
    if banned_terms is not None:
        constraints_data["banned_terms"] = banned_terms

    templates_data = default_template_rule_data()
    templates_data.update(dict(settings_data.get("templates") or {}))

    data = {
        "version": settings_data.get("version") or AGENTS_VERSION,
        "project": project_data,
        "link_style": link_style or settings_data.get("link_style") or "wikilink",
        "owner_inference": (
            owner_inference
            if owner_inference is not None
            else settings_data.get("owner_inference", False)
        ),
        "auto_summary": (
            auto_summary
            if auto_summary is not None
            else settings_data.get("auto_summary", False)
        ),
        "actions_file": (
            actions_file
            if actions_file is not None
            else settings_data.get("actions_file", False)
        ),
        "templates": templates_data,
        "constraints": constraints_data,
    }
    return AgentsFile.model_validate(data)


def load_agents_file(path: Path) -> AgentsFile:
    try:
        raw_content = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise AgentsRuleValidationError(
            error_code="yaml_parse_error",
            message=f"Failed to parse YAML in {path}",
            details=[{"error": str(exc)}],
        ) from exc

    if not isinstance(raw_content, dict):
        raise AgentsRuleValidationError(
            error_code="yaml_parse_error",
            message=f"AGENTS.md must contain a top-level mapping: {path}",
            details=[{"value_type": type(raw_content).__name__}],
        )

    try:
        return AgentsFile.model_validate(raw_content)
    except ValidationError as exc:
        raise AgentsRuleValidationError(
            error_code="agents_validation_error",
            message=f"Invalid AGENTS.md schema in {path}",
            details=exc.errors(),
        ) from exc


def render_agents_file(agents_file: AgentsFile) -> str:
    return yaml.safe_dump(
        agents_file.model_dump(mode="python"),
        sort_keys=False,
        allow_unicode=True,
    )
