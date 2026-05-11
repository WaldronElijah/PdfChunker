"""Section-aware chunking."""

from __future__ import annotations

import re

from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.chunking.paragraph_chunker import chunk_paragraphs
from pdf_summarizer.chunking.tokenizer import count_tokens, page_span


HEADING_RE = re.compile(
    r"^(?:\d+(?:\.\d+)*\s+)?"
    r"(abstract|introduction|background|methods?|methodology|results?|discussion|"
    r"conclusion|references|appendix|executive summary|findings|recommendations)\b",
    re.IGNORECASE,
)


def chunk_sections(text: str, max_tokens: int = 1000, overlap_tokens: int = 200) -> list[TextChunk]:
    """Split text around common document headings, with paragraph fallback."""

    sections = _split_sections(text)
    chunks: list[TextChunk] = []
    for section_title, section_text in sections:
        if count_tokens(section_text) <= max_tokens:
            start_page, end_page = page_span(section_text)
            chunks.append(
                TextChunk(
                    index=len(chunks),
                    text=section_text,
                    token_count=count_tokens(section_text),
                    start_page=start_page,
                    end_page=end_page,
                    section=section_title,
                )
            )
        else:
            for chunk in chunk_paragraphs(section_text, max_tokens=max_tokens, overlap_tokens=overlap_tokens):
                chunks.append(
                    TextChunk(
                        index=len(chunks),
                        text=chunk.text,
                        token_count=chunk.token_count,
                        start_page=chunk.start_page,
                        end_page=chunk.end_page,
                        section=section_title,
                    )
                )
    return chunks


def _split_sections(text: str) -> list[tuple[str | None, str]]:
    current_title: str | None = None
    current_lines: list[str] = []
    sections: list[tuple[str | None, str]] = []

    for line in text.splitlines():
        stripped = line.strip()
        if _is_heading(stripped) and current_lines:
            sections.append((current_title, "\n".join(current_lines).strip()))
            current_title = stripped
            current_lines = [stripped]
        else:
            if _is_heading(stripped):
                current_title = stripped
            current_lines.append(line)

    if current_lines:
        sections.append((current_title, "\n".join(current_lines).strip()))
    return [(title, body) for title, body in sections if body]


def _is_heading(line: str) -> bool:
    if not line or len(line) > 90:
        return False
    return bool(HEADING_RE.match(line)) or (line.isupper() and len(line.split()) <= 10)
