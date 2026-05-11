"""CLI commands for the PDF summarizer."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel

from pdf_summarizer.app.config import DEFAULT_DB_PATH
from pdf_summarizer.app.main import summarize_pdf
from pdf_summarizer.chunking.factory import SUPPORTED_CHUNKING_STRATEGIES
from pdf_summarizer.storage.repository import SummaryRepository
from pdf_summarizer.summarization.prompts import SUMMARY_STYLES


app = typer.Typer(help="PDF summarization pipeline CLI.")
console = Console()


@app.command()
def summarize(
    pdf_path: Annotated[Path, typer.Argument(help="Path to a text-based PDF.")],
    style: Annotated[str, typer.Option("--style", help="Summary style.")] = "short",
    chunking: Annotated[str, typer.Option("--chunking", help="Chunking strategy.")] = "paragraph",
    model: Annotated[str, typer.Option("--model", help="Model adapter name.")] = "local-extractive",
    max_tokens: Annotated[int, typer.Option("--max-tokens", help="Maximum tokens per chunk.")] = 1000,
    overlap_tokens: Annotated[int, typer.Option("--overlap-tokens", help="Token overlap for supported strategies.")] = 200,
    database: Annotated[Path, typer.Option("--database", help="SQLite database path.")] = DEFAULT_DB_PATH,
) -> None:
    """Summarize a PDF and save the run."""

    _validate_choice(style, SUMMARY_STYLES.keys(), "style")
    _validate_choice(chunking, SUPPORTED_CHUNKING_STRATEGIES, "chunking")
    result = summarize_pdf(
        pdf_path=pdf_path,
        chunk_strategy=chunking,
        model_name=model,
        summary_style=style,
        max_tokens=max_tokens,
        overlap_tokens=overlap_tokens,
        database_path=database,
    )

    console.print(Panel(result["summary"], title=f"Summary #{result['summary_id']}", expand=False))
    console.print(
        f"[green]Saved[/green] {result['chunk_count']} chunks from {result['page_count']} pages "
        f"using [bold]{chunking}[/bold] chunking to {result['output_path']}"
    )
    console.print(f"Evaluation: {result['evaluation']}")


@app.command()
def evaluate(
    summary_id: Annotated[int, typer.Argument(help="Stored summary id.")],
    database: Annotated[Path, typer.Option("--database", help="SQLite database path.")] = DEFAULT_DB_PATH,
) -> None:
    """Show the stored evaluation for a summary."""

    repository = SummaryRepository(database)
    evaluation = repository.get_evaluation(summary_id)
    if evaluation is None:
        raise typer.BadParameter(f"No evaluation found for summary_id={summary_id}")
    console.print_json(data=evaluation)


def _validate_choice(value: str, allowed: object, label: str) -> None:
    choices = set(allowed)
    if value not in choices:
        raise typer.BadParameter(f"Unsupported {label}: {value}. Choose one of: {', '.join(sorted(choices))}")
