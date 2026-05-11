"""Repository for storing pipeline runs."""

from __future__ import annotations

import json
import re
from pathlib import Path

from pdf_summarizer.app.config import PROCESSED_TEXT_DIR, SUMMARY_DIR
from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.evaluation.metrics import EvaluationResult
from pdf_summarizer.extraction.pdf_reader import PageText
from pdf_summarizer.storage.database import connect
from pdf_summarizer.storage.models import SavedRun
from pdf_summarizer.summarization.prompts import SUMMARY_STYLES


class SummaryRepository:
    """SQLite-backed storage for summarization runs."""

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)

    def save_run(
        self,
        pdf_path: Path,
        pages: list[PageText],
        chunks: list[TextChunk],
        chunk_summaries: list[str],
        final_summary: str,
        evaluation: EvaluationResult,
        model_name: str,
        chunk_strategy: str,
        summary_style: str,
    ) -> SavedRun:
        stem = _safe_stem(pdf_path)
        cleaned_text_path = PROCESSED_TEXT_DIR / f"{stem}.txt"
        summary_path = SUMMARY_DIR / f"{stem}_{summary_style}_{chunk_strategy}.md"
        cleaned_text = "\n\n".join(f"[Page {page.page_number}]\n{page.text}" for page in pages)
        cleaned_text_path.write_text(cleaned_text, encoding="utf-8")
        summary_path.write_text(final_summary, encoding="utf-8")

        with connect(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO documents (file_name, file_path, page_count, cleaned_text_path)
                VALUES (?, ?, ?, ?)
                """,
                (pdf_path.name, str(pdf_path), len(pages), str(cleaned_text_path)),
            )
            document_id = int(cursor.lastrowid)

            connection.executemany(
                """
                INSERT INTO chunks
                    (document_id, chunk_index, chunk_text, token_count, start_page, end_page, section)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        document_id,
                        chunk.index,
                        chunk.text,
                        chunk.token_count,
                        chunk.start_page,
                        chunk.end_page,
                        chunk.section,
                    )
                    for chunk in chunks
                ],
            )

            cursor = connection.execute(
                """
                INSERT INTO summaries
                    (document_id, summary_type, model_name, chunk_strategy, prompt,
                     chunk_summaries, final_summary, summary_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    document_id,
                    summary_style,
                    model_name,
                    chunk_strategy,
                    SUMMARY_STYLES.get(summary_style, SUMMARY_STYLES["short"]),
                    json.dumps(chunk_summaries),
                    final_summary,
                    str(summary_path),
                ),
            )
            summary_id = int(cursor.lastrowid)

            cursor = connection.execute(
                """
                INSERT INTO evaluations
                    (summary_id, accuracy_score, completeness_score, clarity_score,
                     usefulness_score, coverage_score, hallucination_notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    summary_id,
                    evaluation.accuracy_score,
                    evaluation.completeness_score,
                    evaluation.clarity_score,
                    evaluation.usefulness_score,
                    evaluation.coverage_score,
                    evaluation.hallucination_notes,
                ),
            )
            evaluation_id = int(cursor.lastrowid)

        return SavedRun(
            document_id=document_id,
            summary_id=summary_id,
            evaluation_id=evaluation_id,
            cleaned_text_path=cleaned_text_path,
            summary_path=summary_path,
        )

    def get_evaluation(self, summary_id: int) -> dict[str, object] | None:
        with connect(self.database_path) as connection:
            row = connection.execute(
                """
                SELECT s.id AS summary_id, s.summary_type, s.model_name, s.chunk_strategy,
                       e.accuracy_score, e.completeness_score, e.clarity_score,
                       e.usefulness_score, e.coverage_score, e.hallucination_notes,
                       e.created_at
                FROM summaries s
                JOIN evaluations e ON e.summary_id = s.id
                WHERE s.id = ?
                """,
                (summary_id,),
            ).fetchone()
        return dict(row) if row else None


def _safe_stem(path: Path) -> str:
    stem = re.sub(r"[^a-zA-Z0-9._-]+", "_", path.stem).strip("_")
    return stem or "document"
