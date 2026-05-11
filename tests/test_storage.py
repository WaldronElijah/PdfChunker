from pathlib import Path

from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.evaluation.metrics import EvaluationResult
from pdf_summarizer.extraction.pdf_reader import PageText
from pdf_summarizer.storage import repository as repository_module
from pdf_summarizer.storage.repository import SummaryRepository


def test_repository_saves_run_and_reads_evaluation(tmp_path, monkeypatch):
    monkeypatch.setattr(repository_module, "PROCESSED_TEXT_DIR", tmp_path / "processed_text")
    monkeypatch.setattr(repository_module, "SUMMARY_DIR", tmp_path / "summaries")
    (tmp_path / "processed_text").mkdir()
    (tmp_path / "summaries").mkdir()
    repository = SummaryRepository(tmp_path / "runs.sqlite3")

    saved = repository.save_run(
        pdf_path=Path("example.pdf"),
        pages=[PageText(page_number=1, text="Clean page text.")],
        chunks=[TextChunk(index=0, text="Clean page text.", token_count=4, start_page=1, end_page=1)],
        chunk_summaries=["Clean page summary."],
        final_summary="Clean final summary.",
        evaluation=EvaluationResult(
            accuracy_score=4,
            completeness_score=4,
            clarity_score=5,
            usefulness_score=4,
            coverage_score=0.5,
            hallucination_notes="None.",
        ),
        model_name="local-extractive",
        chunk_strategy="paragraph",
        summary_style="short",
    )

    evaluation = repository.get_evaluation(saved.summary_id)

    assert evaluation is not None
    assert evaluation["summary_id"] == saved.summary_id
    assert evaluation["coverage_score"] == 0.5
