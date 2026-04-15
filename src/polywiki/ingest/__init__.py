"""Ingest discovery and preview compilation services."""

from polywiki.ingest.discovery import discover_raw_sources, normalize_source_text
from polywiki.ingest.models import (
    EMPTY_RAW_ERROR_CODE,
    EmptyRawError,
    RawSource,
    TemplateCandidate,
    TemplateSuggestion,
)
from polywiki.ingest.suggestions import suggest_template

__all__ = [
    "EMPTY_RAW_ERROR_CODE",
    "EmptyRawError",
    "RawSource",
    "TemplateCandidate",
    "TemplateSuggestion",
    "discover_raw_sources",
    "normalize_source_text",
    "suggest_template",
]
