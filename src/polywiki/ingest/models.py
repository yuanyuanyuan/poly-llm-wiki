from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EMPTY_RAW_ERROR_CODE = "empty_raw"


class EmptyRawError(ValueError):
    def __init__(self, target: Path) -> None:
        message = (
            "No supported raw inputs found. Add .md, .txt, or .html files and retry."
        )
        super().__init__(message)
        self.error_code = EMPTY_RAW_ERROR_CODE
        self.target = target
        self.message = message


class RawSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str
    source_name: str
    suffix: str
    normalized_text: str
    preview_text: str
    leading_lines: list[str] = Field(default_factory=list)


class TemplateCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    template: str
    score: int = 0
    matched_filename_keyword: str | None = None
    matched_content_keywords: list[str] = Field(default_factory=list)


class TemplateSuggestion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str
    suggested_template: str
    primary_suggestion: str
    candidates: list[TemplateCandidate] = Field(default_factory=list)
    confidence_score: int = 0
    warnings: list[str] = Field(default_factory=list)


class IngestWarning(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    message: str


class PageProposal(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_path: str
    path: str
    title: str
    template: str
    action: Literal["create", "update"]
    is_new: bool
    content: str
    warnings: list[IngestWarning] = Field(default_factory=list)


class PreviewPage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    path: str
    title: str
    is_new: bool


class PreviewBatchResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_id: str
    status: Literal["preview_ready"] = "preview_ready"
    preview_path: str
    manifest_path: str
    files_proposed: int
    pages: list[PreviewPage] = Field(default_factory=list)
    warnings: list[IngestWarning] = Field(default_factory=list)
