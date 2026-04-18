from __future__ import annotations

from html import unescape
from html.parser import HTMLParser
from pathlib import Path

from polywiki.ingest.models import EmptyRawError, RawSource


SUPPORTED_SUFFIXES = {".md", ".txt", ".html"}
SOURCE_PREVIEW_LIMIT = 2000
LEADING_LINE_LIMIT = 10


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []

    def handle_data(self, data: str) -> None:
        cleaned = data.strip()
        if cleaned:
            self._parts.append(cleaned)

    def get_text(self) -> str:
        return "\n".join(self._parts)


def discover_raw_sources(target: Path) -> list[RawSource]:
    candidate_paths = list(_iter_supported_paths(target))
    if not candidate_paths:
        raise EmptyRawError(target)

    return [build_raw_source(path) for path in candidate_paths]


def build_raw_source(path: Path) -> RawSource:
    normalized_text = normalize_source_text(path)
    preview_text = normalized_text[:SOURCE_PREVIEW_LIMIT]
    leading_lines = [
        line.strip()
        for line in normalized_text.splitlines()
        if line.strip()
    ][:LEADING_LINE_LIMIT]
    return RawSource(
        source_path=str(path),
        source_name=path.name,
        suffix=path.suffix.lower(),
        normalized_text=normalized_text,
        preview_text=preview_text,
        leading_lines=leading_lines,
    )


def normalize_source_text(path: Path) -> str:
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    suffix = path.suffix.lower()
    if suffix == ".html":
        parser = _HTMLTextExtractor()
        parser.feed(raw_text)
        raw_text = parser.get_text()
    normalized_lines = [line.rstrip() for line in unescape(raw_text).splitlines()]
    return "\n".join(line for line in normalized_lines if line.strip()).strip()


def _iter_supported_paths(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in SUPPORTED_SUFFIXES else []

    if not target.exists():
        raise FileNotFoundError(f"Input path does not exist: {target}")

    return sorted(
        path
        for path in target.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES
    )
