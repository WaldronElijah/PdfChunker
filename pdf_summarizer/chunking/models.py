"""Shared chunk model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    """A chunk of document text."""

    index: int
    text: str
    token_count: int
    start_page: int | None = None
    end_page: int | None = None
    section: str | None = None
