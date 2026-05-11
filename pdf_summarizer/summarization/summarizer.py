"""Chunk-level summarization."""

from __future__ import annotations

import re

from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.summarization.prompts import build_chunk_prompt


def summarize_chunks(chunks: list[TextChunk], model_name: str, style: str) -> list[str]:
    """Summarize chunks with the configured model adapter."""

    model = get_model(model_name)
    return [model.summarize(build_chunk_prompt(chunk.text, style), style=style) for chunk in chunks]


def get_model(model_name: str) -> "BaseSummaryModel":
    if model_name == "local-extractive":
        return LocalExtractiveModel()
    raise ValueError(
        f"Unsupported model '{model_name}'. V1 ships with 'local-extractive'; add a model adapter before using LLM names."
    )


class BaseSummaryModel:
    """Interface for future LLM-backed adapters."""

    def summarize(self, prompt: str, style: str) -> str:
        raise NotImplementedError


class LocalExtractiveModel(BaseSummaryModel):
    """Deterministic local baseline used until an LLM adapter is configured."""

    def summarize(self, prompt: str, style: str) -> str:
        source = prompt.split("Source chunk:", maxsplit=1)[-1].strip()
        sentences = _sentences(source)
        selected = sentences[: _sentence_limit(style)]
        if style == "bullet":
            return "\n".join(f"- {sentence}" for sentence in selected)
        if style == "qa":
            return "\n".join(
                f"Q: What is point {index + 1}?\nA: {sentence}" for index, sentence in enumerate(selected)
            )
        if style == "study_guide":
            return "Main Ideas:\n" + "\n".join(f"- {sentence}" for sentence in selected)
        return " ".join(selected)


def _sentences(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    parts = re.split(r"(?<=[.!?])\s+", normalized)
    return [part.strip() for part in parts if part.strip()]


def _sentence_limit(style: str) -> int:
    return {
        "short": 3,
        "executive": 4,
        "bullet": 5,
        "qa": 5,
        "study_guide": 6,
        "technical": 6,
        "detailed": 8,
    }.get(style, 3)
