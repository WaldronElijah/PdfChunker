"""Fixed-size token chunking."""

from __future__ import annotations

from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.chunking.tokenizer import count_tokens, page_span, tokenize


def chunk_fixed(text: str, max_tokens: int = 1000, overlap_tokens: int = 200) -> list[TextChunk]:
    """Split text into fixed token windows with overlap."""

    if max_tokens <= 0:
        raise ValueError("max_tokens must be greater than 0")
    if overlap_tokens < 0:
        raise ValueError("overlap_tokens must be 0 or greater")
    if overlap_tokens >= max_tokens:
        raise ValueError("overlap_tokens must be smaller than max_tokens")

    tokens = tokenize(text)
    chunks: list[TextChunk] = []
    start = 0
    index = 0
    step = max_tokens - overlap_tokens
    while start < len(tokens):
        window = tokens[start : start + max_tokens]
        chunk_text = _untokenize(window)
        start_page, end_page = page_span(chunk_text)
        chunks.append(
            TextChunk(
                index=index,
                text=chunk_text,
                token_count=len(window),
                start_page=start_page,
                end_page=end_page,
            )
        )
        index += 1
        start += step
    return chunks


def _untokenize(tokens: list[str]) -> str:
    text = " ".join(tokens)
    for punctuation in (".", ",", ":", ";", "?", "!", ")", "]", "}"):
        text = text.replace(f" {punctuation}", punctuation)
    for punctuation in ("(", "[", "{"):
        text = text.replace(f"{punctuation} ", punctuation)
    return text
