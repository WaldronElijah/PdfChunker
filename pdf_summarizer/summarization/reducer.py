"""Reduce chunk summaries into final summaries."""

from __future__ import annotations

from pdf_summarizer.summarization.summarizer import LocalExtractiveModel


def combine_summaries(chunk_summaries: list[str], style: str) -> str:
    """Combine chunk summaries into a final summary."""

    if not chunk_summaries:
        return ""

    combined_source = "\n\n".join(chunk_summaries)
    baseline = LocalExtractiveModel().summarize(f"Source chunk:\n{combined_source}", style=style)

    if style == "executive":
        return f"Executive Summary\n\n{baseline}"
    if style == "study_guide":
        return f"Study Guide\n\n{baseline}\n\nFinal Takeaways:\n- Review the source sections linked by page markers."
    if style == "technical":
        return f"Technical Summary\n\n{baseline}"
    return baseline
