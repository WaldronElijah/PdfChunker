from pdf_summarizer.chunking.models import TextChunk
from pdf_summarizer.summarization.reducer import combine_summaries
from pdf_summarizer.summarization.summarizer import summarize_chunks


def test_local_summarizer_returns_text():
    chunks = [TextChunk(index=0, text="This is a first point. This is a second point.", token_count=10)]

    summaries = summarize_chunks(chunks, model_name="local-extractive", style="short")

    assert summaries
    assert "first point" in summaries[0]


def test_reducer_formats_executive_summary():
    final = combine_summaries(["Revenue increased. Costs decreased."], style="executive")

    assert final.startswith("Executive Summary")
