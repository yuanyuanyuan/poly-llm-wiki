from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from polywiki.config.agents_rules import AgentsFile
from polywiki.ingest.manifest import build_preview_manifest, write_manifest
from polywiki.ingest.models import (
    IngestWarning,
    PageProposal,
    PreviewBatchResult,
    PreviewPage,
    RawSource,
    TemplateSuggestion,
)
from polywiki.templates.registry import discover_templates


PREVIEW_DIRECTORY = Path(".polywiki") / "preview"


def build_page_proposal(
    project_root: Path,
    source: RawSource,
    suggestion: TemplateSuggestion,
    agents_file: AgentsFile,
) -> PageProposal:
    template_name = suggestion.primary_suggestion
    required_sections = resolve_required_sections(
        project_root,
        template_name,
        agents_file,
    )
    title = derive_title(source)
    target_path = f"wiki/{template_name}_{slugify_source_stem(source.source_name)}.md"
    content = render_preview_markdown(title, required_sections, source.normalized_text)
    is_new = not (project_root / target_path).exists()
    warnings = build_proposal_warnings(suggestion)
    return PageProposal(
        source_path=source.source_path,
        path=target_path,
        title=title,
        template=template_name,
        action="create" if is_new else "update",
        is_new=is_new,
        content=content,
        warnings=warnings,
    )


def render_preview_markdown(
    title: str,
    required_sections: list[str],
    source_text: str,
) -> str:
    sections: list[str] = [f"# {title}"]
    for index, section in enumerate(required_sections):
        body = source_text if index == 0 else ""
        sections.append(f"## {section}\n\n{body}".rstrip())
    return "\n\n".join(sections).rstrip() + "\n"


def compile_preview_batch(
    project_root: Path,
    source_target: Path,
    proposals: list[PageProposal],
) -> PreviewBatchResult:
    batch_id = str(uuid4())
    batch_root = project_root / PREVIEW_DIRECTORY / batch_id
    wiki_root = batch_root / "wiki"
    wiki_root.mkdir(parents=True, exist_ok=False)

    for proposal in proposals:
        target_path = batch_root / proposal.path
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(proposal.content, encoding="utf-8")

    warnings = collect_warnings(proposals)
    manifest = build_preview_manifest(
        batch_id=batch_id,
        source_path=display_path(project_root, source_target),
        generated_at=utc_timestamp(),
        proposals=proposals,
        warnings=warnings,
    )
    manifest_path = batch_root / "manifest.json"
    write_manifest(manifest_path, manifest)

    return PreviewBatchResult(
        batch_id=batch_id,
        preview_path=display_path(project_root, batch_root),
        manifest_path=display_path(project_root, manifest_path),
        files_proposed=len(proposals),
        pages=[
            PreviewPage(path=proposal.path, title=proposal.title, is_new=proposal.is_new)
            for proposal in proposals
        ],
        warnings=warnings,
    )


def resolve_required_sections(
    project_root: Path,
    template_name: str,
    agents_file: AgentsFile,
) -> list[str]:
    template_path = discover_templates(project_root).get(template_name)
    if template_name in agents_file.templates:
        return agents_file.templates[template_name].required_sections
    if template_path is not None:
        return parse_required_sections(template_path)
    raise ValueError(f"Template '{template_name}' is not available for preview rendering")


def parse_required_sections(template_path: Path) -> list[str]:
    sections: list[str] = []
    for line in template_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            section = stripped.removeprefix("## ").strip()
            if section:
                sections.append(section)
    if not sections:
        raise ValueError(f"Template is missing required sections: {template_path}")
    return sections


def derive_title(source: RawSource) -> str:
    if source.leading_lines:
        candidate = source.leading_lines[0].lstrip("#*- ").strip()
        if candidate:
            return candidate
    return humanize_stem(Path(source.source_name).stem)


def slugify_source_stem(source_name: str) -> str:
    stem = Path(source_name).stem
    slug = re.sub(r"[^\w]+", "_", stem, flags=re.UNICODE).strip("_").lower()
    return slug or "source"


def humanize_stem(stem: str) -> str:
    words = re.sub(r"[_-]+", " ", stem).strip()
    return words.title() if words else "Untitled"


def build_proposal_warnings(
    suggestion: TemplateSuggestion,
) -> list[IngestWarning]:
    warnings: list[IngestWarning] = []
    if suggestion.primary_suggestion != suggestion.suggested_template:
        warnings.append(
            IngestWarning(
                code="ambiguous_classification",
                message=(
                    "Template scoring overrode the filename match: "
                    f"{suggestion.suggested_template} -> {suggestion.primary_suggestion}"
                ),
            )
        )
    if suggestion.confidence_score == 0:
        warnings.append(
            IngestWarning(
                code="low_confidence_template",
                message="No filename or content keywords matched the allowed templates.",
            )
        )
    return warnings


def collect_warnings(proposals: list[PageProposal]) -> list[IngestWarning]:
    deduped: list[IngestWarning] = []
    seen: set[tuple[str, str]] = set()
    for proposal in proposals:
        for warning in proposal.warnings:
            key = (warning.code, warning.message)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(warning)
    return deduped


def display_path(project_root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(project_root.resolve()))
    except ValueError:
        return str(path.resolve())


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00",
        "Z",
    )
