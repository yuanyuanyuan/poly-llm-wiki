"""Ingest discovery and preview compilation services."""

from polywiki.ingest.discovery import discover_raw_sources, normalize_source_text
from polywiki.ingest.manifest import MANIFEST_VERSION
from polywiki.ingest.models import (
    EMPTY_RAW_ERROR_CODE,
    EmptyRawError,
    IngestWarning,
    PageProposal,
    PreviewBatchResult,
    PreviewPage,
    RawSource,
    TemplateCandidate,
    TemplateSuggestion,
)
from polywiki.ingest.preview import build_page_proposal, compile_preview_batch, render_preview_markdown
from polywiki.ingest.suggestions import suggest_template

__all__ = [
    "EMPTY_RAW_ERROR_CODE",
    "EmptyRawError",
    "IngestWarning",
    "MANIFEST_VERSION",
    "PageProposal",
    "PreviewBatchResult",
    "PreviewPage",
    "RawSource",
    "TemplateCandidate",
    "TemplateSuggestion",
    "build_page_proposal",
    "compile_preview_batch",
    "discover_raw_sources",
    "normalize_source_text",
    "render_preview_markdown",
    "suggest_template",
]
