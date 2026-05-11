"""Core pipeline orchestration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pdf_summarizer.app.config import PipelineConfig, ensure_data_dirs
from pdf_summarizer.chunking.factory import chunk_text
from pdf_summarizer.evaluation.evaluator import evaluate_summary
from pdf_summarizer.extraction.pdf_reader import extract_pdf_text
from pdf_summarizer.extraction.text_cleaner import clean_pages, join_pages
from pdf_summarizer.storage.repository import SummaryRepository
from pdf_summarizer.summarization.reducer import combine_summaries
from pdf_summarizer.summarization.summarizer import summarize_chunks


def summarize_pdf(
    pdf_path: str | Path,
    chunk_strategy: str = "paragraph",
    model_name: str = "local-extractive",
    summary_style: str = "short",
    max_tokens: int = 1000,
    overlap_tokens: int = 200,
    database_path: str | Path | None = None,
) -> dict[str, Any]:
    """Run the full PDF summarization pipeline and persist artifacts."""

    ensure_data_dirs()
    config = PipelineConfig(
        chunk_strategy=chunk_strategy,
        model_name=model_name,
        summary_style=summary_style,
        max_tokens=max_tokens,
        overlap_tokens=overlap_tokens,
        database_path=Path(database_path) if database_path else PipelineConfig.database_path,
    )

    pdf = Path(pdf_path)
    pages = extract_pdf_text(pdf)
    cleaned_pages = clean_pages(pages)
    cleaned_text = join_pages(cleaned_pages)
    chunks = chunk_text(
        cleaned_text,
        strategy=config.chunk_strategy,
        max_tokens=config.max_tokens,
        overlap_tokens=config.overlap_tokens,
    )
    chunk_summaries = summarize_chunks(chunks, model_name=config.model_name, style=config.summary_style)
    final_summary = combine_summaries(chunk_summaries, style=config.summary_style)
    evaluation = evaluate_summary(final_summary, cleaned_text)

    repository = SummaryRepository(config.database_path)
    run_record = repository.save_run(
        pdf_path=pdf,
        pages=cleaned_pages,
        chunks=chunks,
        chunk_summaries=chunk_summaries,
        final_summary=final_summary,
        evaluation=evaluation,
        model_name=config.model_name,
        chunk_strategy=config.chunk_strategy,
        summary_style=config.summary_style,
    )

    return {
        "document_id": run_record.document_id,
        "summary_id": run_record.summary_id,
        "summary": final_summary,
        "chunk_count": len(chunks),
        "page_count": len(cleaned_pages),
        "model": config.model_name,
        "chunk_strategy": config.chunk_strategy,
        "summary_style": config.summary_style,
        "evaluation": evaluation.to_dict(),
        "output_path": str(run_record.summary_path),
    }
