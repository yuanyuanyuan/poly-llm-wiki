from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

from polywiki.config.agents_rules import AgentsFile
from polywiki.ingest.manifest import MANIFEST_VERSION, ManifestChange, PreviewManifest
from polywiki.ingest.models import IngestWarning
from polywiki.config.models import ErrorEnvelope
from polywiki.manifest.models import (
    ManifestCliResult,
    ManifestCommandError,
    ValidatedBatch,
    display_path,
)


def validate_batch_manifest(
    project_root: Path,
    batch_id: str,
    agents_file: AgentsFile,
) -> ValidatedBatch:
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    if not batch_root.is_dir():
        raise ManifestCommandError(
            "preview_not_found",
            f"Preview batch not found: {batch_id}",
        )

    source_path, raw_manifest = load_manifest_source(batch_root)
    manifest = build_validated_manifest(
        project_root,
        batch_root,
        batch_id,
        raw_manifest,
        agents_file,
    )
    manifest_path = batch_root / "manifest.json"
    write_manifest(manifest_path, manifest)

    status = (
        "manifest_ready_with_warnings" if manifest.warnings else "manifest_ready"
    )
    return ValidatedBatch(
        batch_id=batch_id,
        batch_root=display_path(project_root, batch_root),
        manifest_path=display_path(project_root, manifest_path),
        source_path=display_path(project_root, source_path),
        manifest=manifest,
        status=status,
        warnings=manifest.warnings,
    )


def load_manifest_source(batch_root: Path) -> tuple[Path, dict]:
    candidate_paths = [
        batch_root / "draft_manifest.json",
        batch_root / "manifest.json",
    ]
    for path in candidate_paths:
        if not path.is_file():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ManifestCommandError(
                "manifest_validation_error",
                f"Failed to parse JSON in {path.name}",
                details=[
                    {
                        "path": path.name,
                        "line": exc.lineno,
                        "column": exc.colno,
                        "message": exc.msg,
                    }
                ],
            ) from exc
        if not isinstance(payload, dict):
            raise ManifestCommandError(
                "manifest_validation_error",
                f"{path.name} must contain a top-level object.",
                details=[{"path": path.name, "value_type": type(payload).__name__}],
            )
        return path, payload

    raise ManifestCommandError(
        "manifest_validation_error",
        "No draft_manifest.json or manifest.json found for this batch.",
        details=[{"batch_root": str(batch_root)}],
    )


def build_validated_manifest(
    project_root: Path,
    batch_root: Path,
    batch_id: str,
    raw_manifest: dict,
    agents_file: AgentsFile,
) -> PreviewManifest:
    errors: list[dict[str, str]] = []
    template_errors: list[dict[str, str]] = []
    warnings: list[IngestWarning] = []

    version = require_str(raw_manifest, "version", errors)
    raw_batch_id = require_str(raw_manifest, "batch_id", errors)
    source_path = require_str(raw_manifest, "source_path", errors)
    raw_changes = raw_manifest.get("changes")

    if raw_changes is None:
        errors.append({"field": "changes", "message": "Field required"})
    elif not isinstance(raw_changes, list):
        errors.append(
            {"field": "changes", "message": "Expected a list of change objects"}
        )
        raw_changes = []

    if errors:
        raise validation_error(errors)

    if version != MANIFEST_VERSION:
        errors.append(
            {
                "field": "version",
                "message": f"Expected '{MANIFEST_VERSION}', got '{version}'",
            }
        )
    validate_batch_id(raw_batch_id, batch_id, errors)

    changes: list[ManifestChange] = []
    seen_paths: set[str] = set()

    for index, raw_change in enumerate(raw_changes):
        if not isinstance(raw_change, dict):
            errors.append(
                {
                    "field": f"changes[{index}]",
                    "message": "Expected an object",
                }
            )
            continue

        action = require_change_str(raw_change, "action", index, errors)
        path = require_change_str(raw_change, "path", index, errors)
        content = require_change_str(raw_change, "content", index, errors)
        template = optional_change_str(raw_change, "template", index, errors)
        title = optional_change_str(raw_change, "title", index, errors)
        is_new = raw_change.get("is_new")
        if is_new is not None and not isinstance(is_new, bool):
            errors.append(
                {
                    "field": f"changes[{index}].is_new",
                    "message": "Expected a boolean when provided",
                }
            )

        if action is None or path is None or content is None:
            continue

        if action not in {"create", "update", "delete"}:
            errors.append(
                {
                    "field": f"changes[{index}].action",
                    "message": "Expected one of: create, update, delete",
                }
            )
            continue
        if not is_valid_wiki_path(path):
            errors.append(
                {
                    "field": f"changes[{index}].path",
                    "message": "Path must stay under wiki/",
                }
            )
            continue
        if path in seen_paths:
            errors.append(
                {
                    "field": f"changes[{index}].path",
                    "message": f"Duplicate path: {path}",
                }
            )
            continue
        seen_paths.add(path)

        preview_path = batch_root / path
        target_path = project_root / path
        target_exists = target_path.exists()

        if action != "delete" and preview_path.is_file():
            content = preview_path.read_text(encoding="utf-8")

        normalized_action = normalize_action(action, target_exists, path, warnings)
        if normalized_action == "delete" and not target_exists:
            errors.append(
                {
                    "field": f"changes[{index}].action",
                    "message": f"Cannot delete a non-existent file: {path}",
                }
            )
            continue

        if template == "index" and path == "wiki/index.md":
            resolved_template = template
        elif template is not None and template not in agents_file.templates:
            template_errors.append(
                {
                    "field": f"changes[{index}].template",
                    "message": f"Unknown template: {template}",
                }
            )
            resolved_template = template
        else:
            resolved_template = template

        inferred_title = title or infer_title(content, path)
        inferred_is_new = is_new if isinstance(is_new, bool) else not target_exists

        if (
            resolved_template is not None
            and resolved_template != "index"
            and resolved_template in agents_file.templates
        ):
            warnings.extend(
                missing_section_warnings(
                    resolved_template,
                    content,
                    agents_file.templates[resolved_template].required_sections,
                )
            )

        warnings.extend(
            banned_term_warnings(content, agents_file.constraints.banned_terms)
        )

        changes.append(
            ManifestChange(
                action=normalized_action,
                path=path,
                title=inferred_title,
                template=resolved_template,
                content=content,
                is_new=inferred_is_new,
            )
        )

    if template_errors:
        raise ManifestCommandError(
            "template_missing",
            "Manifest references a template that is not defined in AGENTS.md.",
            details=template_errors,
        )
    if errors:
        raise validation_error(errors)

    generated_at = raw_manifest.get("generated_at")
    if not isinstance(generated_at, str) or not generated_at.strip():
        generated_at = utc_timestamp()

    return PreviewManifest(
        version=MANIFEST_VERSION,
        batch_id=raw_batch_id,
        source_path=source_path,
        generated_at=generated_at,
        changes=changes,
        warnings=dedupe_warnings(warnings),
    )


def write_manifest(path: Path, manifest: PreviewManifest) -> None:
    payload = manifest.model_dump(mode="json")
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_manifest_errors(path: Path, error: ManifestCommandError) -> None:
    payload = ErrorEnvelope(
        error_code=error.error_code,
        message=error.message,
        details=error.details,
    ).model_dump(mode="json")
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_cli_result(validated_batch: ValidatedBatch) -> ManifestCliResult:
    return ManifestCliResult(
        batch_id=validated_batch.batch_id,
        status=validated_batch.status,
        manifest_path=validated_batch.manifest_path,
        warnings=validated_batch.warnings,
    )


def require_str(
    payload: dict,
    field: str,
    errors: list[dict[str, str]],
) -> str | None:
    value = payload.get(field)
    if value is None:
        errors.append({"field": field, "message": "Field required"})
        return None
    if not isinstance(value, str) or not value.strip():
        errors.append({"field": field, "message": "Expected a non-empty string"})
        return None
    return value


def require_change_str(
    payload: dict,
    field: str,
    index: int,
    errors: list[dict[str, str]],
) -> str | None:
    value = payload.get(field)
    if value is None:
        errors.append(
            {
                "field": f"changes[{index}].{field}",
                "message": "Field required",
            }
        )
        return None
    if not isinstance(value, str):
        errors.append(
            {
                "field": f"changes[{index}].{field}",
                "message": "Expected a string",
            }
        )
        return None
    return value


def optional_change_str(
    payload: dict,
    field: str,
    index: int,
    errors: list[dict[str, str]],
) -> str | None:
    value = payload.get(field)
    if value is None:
        return None
    if not isinstance(value, str):
        errors.append(
            {
                "field": f"changes[{index}].{field}",
                "message": "Expected a string when provided",
            }
        )
        return None
    return value


def validate_batch_id(
    raw_batch_id: str,
    expected_batch_id: str,
    errors: list[dict[str, str]],
) -> None:
    try:
        parsed = UUID(raw_batch_id)
    except ValueError:
        errors.append(
            {"field": "batch_id", "message": "Expected a valid UUIDv4 batch id"}
        )
        return

    if parsed.version != 4:
        errors.append({"field": "batch_id", "message": "Expected a UUIDv4 batch id"})
    if raw_batch_id != expected_batch_id:
        errors.append(
            {
                "field": "batch_id",
                "message": "Batch id must match the preview directory name",
            }
        )


def is_valid_wiki_path(path: str) -> bool:
    if not path.startswith("wiki/"):
        return False
    resolved = Path(path)
    return ".." not in resolved.parts and resolved.name != ""


def infer_title(content: str, path: str) -> str:
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped.removeprefix("# ").strip() or title_from_path(path)
    return title_from_path(path)


def title_from_path(path: str) -> str:
    stem = Path(path).stem.replace("_", " ").replace("-", " ").strip()
    return stem.title() if stem else "Untitled"


def normalize_action(
    action: str,
    target_exists: bool,
    path: str,
    warnings: list[IngestWarning],
) -> str:
    if action == "create" and target_exists:
        warnings.append(
            IngestWarning(
                code="action_changed_to_update",
                message=f"Changed action to update for existing target: {path}",
            )
        )
        return "update"
    if action == "update" and not target_exists:
        warnings.append(
            IngestWarning(
                code="action_changed_to_create",
                message=f"Changed action to create for missing target: {path}",
            )
        )
        return "create"
    return action


def missing_section_warnings(
    template: str,
    content: str,
    required_sections: list[str],
) -> list[IngestWarning]:
    headings = {
        line.strip().removeprefix("## ").strip()
        for line in content.splitlines()
        if line.strip().startswith("## ")
    }
    warnings: list[IngestWarning] = []
    for section in required_sections:
        if section not in headings:
            warnings.append(
                IngestWarning(
                    code="missing_required_section",
                    message=f"Template '{template}' is missing required section: {section}",
                )
            )
    return warnings


def banned_term_warnings(content: str, banned_terms: list[str]) -> list[IngestWarning]:
    lowered_content = content.lower()
    warnings: list[IngestWarning] = []
    for term in banned_terms:
        lowered_term = term.lower()
        if lowered_term and lowered_term in lowered_content:
            warnings.append(
                IngestWarning(
                    code="banned_term_detected",
                    message=f"Banned term detected: {term}",
                )
            )
    return warnings


def dedupe_warnings(warnings: list[IngestWarning]) -> list[IngestWarning]:
    deduped: list[IngestWarning] = []
    seen: set[tuple[str, str]] = set()
    for warning in warnings:
        key = (warning.code, warning.message)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(warning)
    return deduped


def validation_error(details: list[dict[str, str]]) -> ManifestCommandError:
    return ManifestCommandError(
        "manifest_validation_error",
        "Manifest validation failed.",
        details=details,
    )


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00",
        "Z",
    )
