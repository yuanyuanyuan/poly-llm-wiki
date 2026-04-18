from __future__ import annotations

import json
from typing import Literal
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from polywiki.ingest.models import IngestWarning, PageProposal


MANIFEST_VERSION = "0.1"


class ManifestChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal["create", "update", "delete"]
    path: str
    title: str
    template: str | None = None
    content: str
    is_new: bool | None = None


class PreviewManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: Literal["0.1"] = MANIFEST_VERSION
    batch_id: str
    source_path: str
    generated_at: str
    changes: list[ManifestChange] = Field(default_factory=list)
    warnings: list[IngestWarning] = Field(default_factory=list)


def build_preview_manifest(
    batch_id: str,
    source_path: str,
    generated_at: str,
    proposals: list[PageProposal],
    warnings: list[IngestWarning] | None = None,
) -> PreviewManifest:
    return PreviewManifest(
        batch_id=batch_id,
        source_path=source_path,
        generated_at=generated_at,
        changes=[
            ManifestChange(
                action=proposal.action,
                path=proposal.path,
                title=proposal.title,
                template=proposal.template,
                content=proposal.content,
                is_new=proposal.is_new,
            )
            for proposal in proposals
        ],
        warnings=warnings or [],
    )


def write_manifest(path: Path, manifest: PreviewManifest) -> None:
    payload = manifest.model_dump(mode="json")
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
