"""Simple local summary evaluation metrics."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationResult:
    accuracy_score: int
    completeness_score: int
    clarity_score: int
    usefulness_score: int
    coverage_score: float
    hallucination_notes: str

    def to_dict(self) -> dict[str, int | float | str]:
        return {
            "accuracy_score": self.accuracy_score,
            "completeness_score": self.completeness_score,
            "clarity_score": self.clarity_score,
            "usefulness_score": self.usefulness_score,
            "coverage_score": self.coverage_score,
            "hallucination_notes": self.hallucination_notes,
        }


def keyword_coverage(summary: str, source_text: str, top_n: int = 25) -> float:
    source_terms = _top_terms(source_text, top_n=top_n)
    if not source_terms:
        return 0.0
    summary_terms = set(_words(summary))
    covered = sum(1 for term in source_terms if term in summary_terms)
    return round(covered / len(source_terms), 3)


def _top_terms(text: str, top_n: int) -> list[str]:
    stopwords = {
        "the", "and", "for", "that", "with", "this", "from", "are", "was", "were",
        "have", "has", "had", "not", "but", "you", "your", "page", "into", "their",
    }
    counts: dict[str, int] = {}
    for word in _words(text):
        if len(word) < 4 or word in stopwords:
            continue
        counts[word] = counts.get(word, 0) + 1
    return [word for word, _ in sorted(counts.items(), key=lambda item: item[1], reverse=True)[:top_n]]


def _words(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z'-]+", text.lower())
