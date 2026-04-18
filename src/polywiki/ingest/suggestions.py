from __future__ import annotations

from polywiki.config.agents_rules import AgentsFile
from polywiki.ingest.models import RawSource, TemplateCandidate, TemplateSuggestion


FILENAME_TEMPLATE_KEYWORDS = {
    "meeting": ("meeting", "会议", "sync", "standup"),
    "decision": ("decision", "决策", "adr"),
    "competitor": ("competitor", "竞品", "benchmark"),
    "research": ("research", "调研", "study"),
    "daily": ("daily", "日报", "journal"),
}

CONTENT_TEMPLATE_KEYWORDS = {
    "meeting": ("参会人", "会议", "议题", "attendees", "agenda", "standup"),
    "decision": ("决策", "决定", "decision", "options", "consequences", "adr"),
    "competitor": ("竞品", "benchmark", "competitor", "comparison"),
    "research": ("调研", "research", "study", "findings", "hypothesis"),
    "daily": ("日报", "journal", "today", "yesterday", "blocked"),
    "note": ("summary", "note", "key points", "记录"),
}

FILENAME_MATCH_SCORE = 4
CONTENT_MATCH_SCORE = 2


def suggest_template(source: RawSource, agents_file: AgentsFile) -> TemplateSuggestion:
    allowed_types = list(agents_file.project.ingest_types)
    fallback_template = "note" if "note" in allowed_types else allowed_types[0]
    suggested_template, matched_filename_keyword = _suggest_from_filename(
        source.source_name,
        allowed_types,
        fallback_template,
    )

    candidates: list[TemplateCandidate] = []
    for template in allowed_types:
        candidate = TemplateCandidate(template=template)
        if template == suggested_template and matched_filename_keyword is not None:
            candidate.score += FILENAME_MATCH_SCORE
            candidate.matched_filename_keyword = matched_filename_keyword

        content_matches = _content_matches(source.leading_lines, template)
        if content_matches:
            candidate.score += len(content_matches) * CONTENT_MATCH_SCORE
            candidate.matched_content_keywords = content_matches
        candidates.append(candidate)

    ordered_candidates = sorted(
        candidates,
        key=lambda candidate: (
            candidate.score,
            candidate.template == suggested_template,
            -allowed_types.index(candidate.template),
        ),
        reverse=True,
    )
    primary_suggestion = ordered_candidates[0].template
    return TemplateSuggestion(
        source_path=source.source_path,
        suggested_template=suggested_template,
        primary_suggestion=primary_suggestion,
        candidates=ordered_candidates,
        confidence_score=ordered_candidates[0].score,
    )


def _suggest_from_filename(
    source_name: str,
    allowed_types: list[str],
    fallback_template: str,
) -> tuple[str, str | None]:
    lowered_name = source_name.lower()
    for template, keywords in FILENAME_TEMPLATE_KEYWORDS.items():
        if template not in allowed_types:
            continue
        for keyword in keywords:
            if keyword.lower() in lowered_name:
                return template, keyword
    return fallback_template, None


def _content_matches(lines: list[str], template: str) -> list[str]:
    haystack = "\n".join(lines).lower()
    matches: list[str] = []
    for keyword in CONTENT_TEMPLATE_KEYWORDS.get(template, ()):
        lowered_keyword = keyword.lower()
        if lowered_keyword in haystack and keyword not in matches:
            matches.append(keyword)
    return matches
