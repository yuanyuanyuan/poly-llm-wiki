import pytest

from polywiki.config.agents_rules import build_agents_file
from polywiki.ingest.discovery import discover_raw_sources, normalize_source_text
from polywiki.ingest.models import EmptyRawError
from polywiki.ingest.suggestions import suggest_template


def test_ignores_unsupported_files(tmp_path) -> None:
    notes_dir = tmp_path / "raw"
    notes_dir.mkdir()
    (notes_dir / "keep.md").write_text("# Hello\nworld\n", encoding="utf-8")
    (notes_dir / "skip.pdf").write_text("binary-ish", encoding="utf-8")

    sources = discover_raw_sources(notes_dir)

    assert len(sources) == 1
    assert sources[0].source_name == "keep.md"


def test_empty_raw_raised_when_no_supported_files_exist(tmp_path) -> None:
    notes_dir = tmp_path / "raw"
    notes_dir.mkdir()
    (notes_dir / "skip.png").write_text("image", encoding="utf-8")

    with pytest.raises(EmptyRawError) as exc_info:
        discover_raw_sources(notes_dir)

    assert exc_info.value.error_code == "empty_raw"


def test_normalize_source_text_extracts_html_text(tmp_path) -> None:
    html_path = tmp_path / "meeting.html"
    html_path.write_text(
        "<html><body><h1>Weekly Sync</h1><p>Attendees: Alice</p></body></html>",
        encoding="utf-8",
    )

    normalized = normalize_source_text(html_path)

    assert "Weekly Sync" in normalized
    assert "Attendees: Alice" in normalized


def test_suggests_template_from_filename_and_content(tmp_path) -> None:
    notes_dir = tmp_path / "raw"
    notes_dir.mkdir()
    source_path = notes_dir / "notes.txt"
    source_path.write_text(
        "会议记录\n参会人: Alice\n议题: Pricing\n",
        encoding="utf-8",
    )
    agents_file = build_agents_file(
        "demo",
        ingest_types=["meeting", "decision", "note"],
    )

    source = discover_raw_sources(source_path)[0]
    suggestion = suggest_template(source, agents_file)

    assert suggestion.suggested_template == "note"
    assert suggestion.primary_suggestion == "meeting"
    assert suggestion.candidates[0].template == "meeting"
    assert "会议" in suggestion.candidates[0].matched_content_keywords
