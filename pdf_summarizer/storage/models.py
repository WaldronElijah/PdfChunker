"""Persistence models."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SavedRun:
    document_id: int
    summary_id: int
    evaluation_id: int
    cleaned_text_path: Path
    summary_path: Path
