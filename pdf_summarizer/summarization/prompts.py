"""Prompt templates and summary style definitions."""

from __future__ import annotations


SUMMARY_STYLES = {
    "short": "Write a concise summary with the main ideas only.",
    "detailed": "Write a detailed summary preserving important facts and structure.",
    "bullet": "Write a bullet point summary with clear, scannable points.",
    "executive": "Write an executive summary focused on decisions, risks, and takeaways.",
    "study_guide": "Write a study guide with main ideas, key terms, details, and takeaways.",
    "qa": "Write a question and answer summary covering the most important points.",
    "technical": "Write a technical summary preserving methods, constraints, and implementation details.",
}


def build_chunk_prompt(chunk_text: str, style: str) -> str:
    instruction = SUMMARY_STYLES.get(style, SUMMARY_STYLES["short"])
    return f"{instruction}\n\nSource chunk:\n{chunk_text}"


def build_reduce_prompt(chunk_summaries: list[str], style: str) -> str:
    instruction = SUMMARY_STYLES.get(style, SUMMARY_STYLES["short"])
    joined = "\n\n".join(f"Chunk {index + 1}:\n{summary}" for index, summary in enumerate(chunk_summaries))
    return f"{instruction}\n\nCombine these chunk summaries into one coherent final summary:\n{joined}"
