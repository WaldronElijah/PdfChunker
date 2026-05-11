"""Heuristics for cleaning noisy PDF text."""

from __future__ import annotations

import re
from collections import Counter

from pdf_summarizer.extraction.pdf_reader import PageText


PAGE_NUMBER_RE = re.compile(r"^\s*(?:page\s*)?\d+\s*(?:of\s*\d+)?\s*$", re.IGNORECASE)
WHITESPACE_RE = re.compile(r"[ \t]+")
SOFT_HYPHEN_RE = re.compile(r"(\w)-\n(\w)")
SENTENCE_END_RE = re.compile(r"[.!?:;)\]\"']$")


def clean_pages(pages: list[PageText]) -> list[PageText]:
    """Clean extracted pages while removing repeated headers and footers."""

    repeated = _find_repeated_margin_lines(pages)
    cleaned: list[PageText] = []
    for page in pages:
        lines = [_normalize_line(line) for line in page.text.splitlines()]
        lines = [
            line
            for line in lines
            if line
            and line not in repeated
            and not PAGE_NUMBER_RE.match(line)
        ]
        text = _repair_paragraphs("\n".join(lines))
        cleaned.append(PageText(page_number=page.page_number, text=text.strip()))
    return cleaned


def join_pages(pages: list[PageText]) -> str:
    """Join cleaned page text with explicit page markers."""

    return "\n\n".join(
        f"[Page {page.page_number}]\n{page.text}" for page in pages if page.text.strip()
    )


def _normalize_line(line: str) -> str:
    return WHITESPACE_RE.sub(" ", line).strip()


def _find_repeated_margin_lines(pages: list[PageText]) -> set[str]:
    if len(pages) < 3:
        return set()

    candidates: list[str] = []
    for page in pages:
        lines = [_normalize_line(line) for line in page.text.splitlines() if _normalize_line(line)]
        candidates.extend(lines[:2])
        candidates.extend(lines[-2:])

    threshold = max(3, int(len(pages) * 0.5))
    return {line for line, count in Counter(candidates).items() if count >= threshold and len(line) > 3}


def _repair_paragraphs(text: str) -> str:
    text = SOFT_HYPHEN_RE.sub(r"\1\2", text)
    paragraphs = re.split(r"\n\s*\n", text)
    repaired: list[str] = []
    for paragraph in paragraphs:
        lines = [_normalize_line(line) for line in paragraph.splitlines() if _normalize_line(line)]
        if not lines:
            continue
        merged = lines[0]
        for line in lines[1:]:
            if SENTENCE_END_RE.search(merged) or _looks_like_heading(line):
                merged += "\n" + line
            else:
                merged += " " + line
        repaired.append(merged)
    return "\n\n".join(repaired)


def _looks_like_heading(line: str) -> bool:
    words = line.split()
    if not words or len(words) > 12:
        return False
    return line.isupper() or line.istitle() or bool(re.match(r"^\d+(?:\.\d+)*\s+\w+", line))
