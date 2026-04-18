from __future__ import annotations

import re
from pathlib import Path

from polywiki.config.agents_rules import LinkStyle
from polywiki.ingest.manifest import ManifestChange
from polywiki.ingest.models import IngestWarning


INDEX_PATH = "wiki/index.md"


def generate_index_content(wiki_root: Path, link_style: LinkStyle) -> str:
    entries: list[str] = []
    for page_path in sorted(wiki_root.glob("*.md")):
        if page_path.name == "index.md":
            continue
        title = page_title(page_path)
        entries.append(render_link(title, page_path.name, link_style))
    content = "# Index"
    if entries:
        content = f"{content}\n\n" + "\n".join(entries)
    return content.rstrip() + "\n"


def merge_index_content(
    content: str,
    changes: list[ManifestChange],
    link_style: LinkStyle,
    wiki_root: Path,
) -> tuple[str, list[IngestWarning]]:
    warnings: list[IngestWarning] = []
    merged = content.rstrip()

    expected_links = [
        render_link(change.title, Path(change.path).name, link_style)
        for change in changes
        if change.action != "delete" and change.path != INDEX_PATH
    ]
    missing_links = [link for link in expected_links if link not in merged]
    if missing_links:
        warnings.append(
            IngestWarning(
                code="index_incomplete",
                message="index.md was missing links for validated changes.",
            )
        )
        if merged:
            merged = merged + "\n"
        merged = merged + "\n".join(missing_links)

    if dead_link_warnings(merged, wiki_root, link_style):
        warnings.append(
            IngestWarning(
                code="index_dead_link",
                message="index.md contains links that do not resolve to wiki files.",
            )
        )

    return merged.rstrip() + "\n", warnings


def render_link(title: str, filename: str, link_style: LinkStyle) -> str:
    if link_style == "markdown":
        return f"- [{title}](wiki/{filename})"
    return f"- [[{title}]]"


def dead_link_warnings(content: str, wiki_root: Path, link_style: LinkStyle) -> list[str]:
    existing_markdown_paths = {
        f"wiki/{path.name}"
        for path in wiki_root.glob("*.md")
        if path.name != "index.md"
    }
    existing_titles = {
        page_title(path)
        for path in wiki_root.glob("*.md")
        if path.name != "index.md"
    }
    dead_links: list[str] = []

    if link_style == "markdown":
        for match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", content):
            target = match.group(1).strip()
            if target.startswith("wiki/") and target not in existing_markdown_paths:
                dead_links.append(target)
        return dead_links

    for match in re.finditer(r"\[\[([^\]]+)\]\]", content):
        target = match.group(1).strip()
        if target and target not in existing_titles:
            dead_links.append(target)
    return dead_links


def page_title(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped.removeprefix("# ").strip() or path.stem.title()
    return path.stem.replace("_", " ").replace("-", " ").title()
