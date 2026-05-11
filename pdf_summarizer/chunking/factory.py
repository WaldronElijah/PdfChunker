"""Chunker strategy selection."""

from __future__ import annotations

from pdf_summarizer.chunking.fixed_chunker import chunk_fixed
from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.chunking.paragraph_chunker import chunk_paragraphs
from pdf_summarizer.chunking.section_chunker import chunk_sections


SUPPORTED_CHUNKING_STRATEGIES = {"fixed", "paragraph", "section"}


def chunk_text(
    text: str,
    strategy: str = "paragraph",
    max_tokens: int = 1000,
    overlap_tokens: int = 200,
) -> list[TextChunk]:
    """Split text using the requested strategy."""

    strategy = strategy.lower()
    if strategy == "fixed":
        return chunk_fixed(text, max_tokens=max_tokens, overlap_tokens=overlap_tokens)
    if strategy == "paragraph":
        return chunk_paragraphs(text, max_tokens=max_tokens, overlap_tokens=overlap_tokens)
    if strategy == "section":
        return chunk_sections(text, max_tokens=max_tokens, overlap_tokens=overlap_tokens)
    raise ValueError(f"Unsupported chunking strategy: {strategy}")
