"""Runtime configuration for the PDF summarizer."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_PDF_DIR = DATA_DIR / "raw_pdfs"
PROCESSED_TEXT_DIR = DATA_DIR / "processed_text"
SUMMARY_DIR = DATA_DIR / "summaries"
DEFAULT_DB_PATH = DATA_DIR / "pdf_summarizer.sqlite3"


@dataclass(frozen=True)
class PipelineConfig:
    """Configuration for one summarization run."""

    chunk_strategy: str = "paragraph"
    model_name: str = "local-extractive"
    summary_style: str = "short"
    max_tokens: int = 1000
    overlap_tokens: int = 200
    database_path: Path = DEFAULT_DB_PATH


def ensure_data_dirs() -> None:
    """Create output directories needed by the pipeline."""

    for path in (DATA_DIR, RAW_PDF_DIR, PROCESSED_TEXT_DIR, SUMMARY_DIR):
        path.mkdir(parents=True, exist_ok=True)
