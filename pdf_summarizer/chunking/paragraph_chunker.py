"""Paragraph-aware chunking."""

from __future__ import annotations

import re

from pdf_summarizer.chunking.fixed_chunker import chunk_fixed
from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.chunking.tokenizer import count_tokens, page_span


def chunk_paragraphs(text: str, max_tokens: int = 1000, overlap_tokens: int = 200) -> list[TextChunk]:
    """Group whole paragraphs up to a token limit."""

    paragraphs = [paragraph.strip() for paragraph in re.split(r"\n\s*\n", text) if paragraph.strip()]
    chunks: list[TextChunk] = []
    current: list[str] = []
    current_tokens = 0

    for paragraph in paragraphs:
        paragraph_tokens = count_tokens(paragraph)
        if paragraph_tokens > max_tokens:
            if current:
                chunks.append(_build_chunk(len(chunks), current))
                current = []
                current_tokens = 0
            base_index = len(chunks)
            chunks.extend(
                TextChunk(
                    index=base_index + fixed.index,
                    text=fixed.text,
                    token_count=fixed.token_count,
                    start_page=fixed.start_page,
                    end_page=fixed.end_page,
                )
                for fixed in chunk_fixed(paragraph, max_tokens=max_tokens, overlap_tokens=overlap_tokens)
            )
            continue

        if current and current_tokens + paragraph_tokens > max_tokens:
            chunks.append(_build_chunk(len(chunks), current))
            current = _overlap_paragraphs(current, overlap_tokens)
            current_tokens = count_tokens("\n\n".join(current))

        current.append(paragraph)
        current_tokens += paragraph_tokens

    if current:
        chunks.append(_build_chunk(len(chunks), current))
    return chunks


def _build_chunk(index: int, paragraphs: list[str]) -> TextChunk:
    text = "\n\n".join(paragraphs)
    start_page, end_page = page_span(text)
    return TextChunk(
        index=index,
        text=text,
        token_count=count_tokens(text),
        start_page=start_page,
        end_page=end_page,
    )


def _overlap_paragraphs(paragraphs: list[str], overlap_tokens: int) -> list[str]:
    if overlap_tokens <= 0:
        return []

    selected: list[str] = []
    total = 0
    for paragraph in reversed(paragraphs):
        paragraph_tokens = count_tokens(paragraph)
        if selected and total + paragraph_tokens > overlap_tokens:
            break
        selected.insert(0, paragraph)
        total += paragraph_tokens
    return selected
