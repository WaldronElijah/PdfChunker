"""Small token-counting utilities.

This intentionally uses a simple regex tokenizer for v1 so chunking stays
model-agnostic. Swap in tiktoken later for provider-specific limits.
"""

from __future__ import annotations

import re

TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)
PAGE_MARKER_RE = re.compile(r"\[Page\s+(\d+)\]")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text)


def count_tokens(text: str) -> int:
    return len(tokenize(text))


def page_span(text: str) -> tuple[int | None, int | None]:
    pages = [int(match) for match in PAGE_MARKER_RE.findall(text)]
    if not pages:
        return None, None
    return min(pages), max(pages)
