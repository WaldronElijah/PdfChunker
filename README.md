# PDF Summarization Engine

A document processing and summarization engine for long PDFs. It extracts text, normalizes noisy PDF output, splits documents with configurable chunking strategies, generates chunk-level summaries, combines them into a final summary, evaluates quality, and stores every run locally.

## Why This Exists

Long PDFs are hard to summarize well because they often contain repeated headers, page numbers, broken paragraphs, references, tables, and sections that should not be split mid-idea. This project treats summarization as a pipeline, not a single prompt.

## Architecture

```text
PDF input
-> extract text by page
-> clean and normalize text
-> split into chunks
-> summarize each chunk
-> combine chunk summaries
-> evaluate quality
-> save outputs
```

## V1 Scope

- Text-based PDF extraction with `pypdf`
- Page-aware plain text output
- Header/footer, page number, whitespace, and broken-line cleanup heuristics
- Fixed-size, paragraph-aware, and section-aware chunking
- Configurable summary styles
- Map-reduce summarization flow
- SQLite storage for documents, chunks, summaries, and evaluations
- CLI-first workflow

OCR for scanned PDFs, API routes, and a web UI are intentionally deferred.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py summarize data/raw_pdfs/example.pdf --style executive --chunking paragraph
```

The default summarizer is extractive and local so the pipeline runs without model credentials. Later, replace `LocalExtractiveModel` with an LLM-backed adapter.

## CLI

```bash
python main.py summarize myfile.pdf
python main.py summarize myfile.pdf --style executive
python main.py summarize myfile.pdf --style study_guide --chunking paragraph
python main.py summarize myfile.pdf --chunking section --model local-extractive
python main.py evaluate 1
```

## Chunking Strategies

- `fixed`: token-window baseline, default 1000 tokens with 200 token overlap
- `paragraph`: groups paragraphs up to a token limit to avoid splitting ideas
- `section`: detects headings such as Introduction, Methods, Results, Conclusion, and chunks by section

## Summary Styles

- `short`
- `detailed`
- `bullet`
- `executive`
- `study_guide`
- `qa`
- `technical`

## Storage

SQLite is used for v1. The default database path is `data/pdf_summarizer.sqlite3`.

Tables:

- `documents`: source file metadata and cleaned text path
- `chunks`: chunk text, index, page span, section label, and token count
- `summaries`: prompt, style, model, chunking strategy, chunk summaries, and final summary
- `evaluations`: accuracy, completeness, clarity, usefulness, coverage, and notes

Generated outputs are also saved under:

- `data/processed_text/`
- `data/summaries/`

## Testing

```bash
pytest
```

## Future Improvements

- Optional OCR extraction for scanned PDFs
- OpenAI/Anthropic/local model adapters
- Batch processing
- Strategy comparison reports
- FastAPI endpoints
- Evaluation dashboard
