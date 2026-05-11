"""Text extraction for text-based PDFs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass(frozen=True)
class PageText:
    """Extracted text for one PDF page."""

    page_number: int
    text: str


def extract_pdf_text(pdf_path: str | Path) -> list[PageText]:
    """Extract text from a text-based PDF, preserving page boundaries."""

    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {path}")

    reader = PdfReader(str(path))
    pages: list[PageText] = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(PageText(page_number=index, text=text))

    if not any(page.text.strip() for page in pages):
        raise ValueError(
            "No text could be extracted. This may be a scanned PDF; OCR is planned for a later version."
        )

    return pages
