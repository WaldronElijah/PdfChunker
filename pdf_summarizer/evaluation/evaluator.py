"""Summary evaluation workflow."""

from __future__ import annotations

from pdf_summarizer.evaluation.metrics import EvaluationResult, keyword_coverage


def evaluate_summary(summary: str, source_text: str) -> EvaluationResult:
    """Evaluate summary quality with deterministic v1 heuristics."""

    coverage = keyword_coverage(summary, source_text)
    length = len(summary.split())
    accuracy = 4 if coverage >= 0.25 else 3
    completeness = 5 if coverage >= 0.45 else 4 if coverage >= 0.25 else 3
    clarity = 5 if 50 <= length <= 1200 else 4 if length > 0 else 1
    usefulness = round((accuracy + completeness + clarity) / 3)
    notes = (
        "Local heuristic evaluation only. Add an LLM evaluator for unsupported-claim analysis."
        if summary.strip()
        else "Summary is empty."
    )
    return EvaluationResult(
        accuracy_score=accuracy,
        completeness_score=completeness,
        clarity_score=clarity,
        usefulness_score=usefulness,
        coverage_score=coverage,
        hallucination_notes=notes,
    )
