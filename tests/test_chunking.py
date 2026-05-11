from pdf_summarizer.chunking.factory import chunk_text
from pdf_summarizer.chunking.tokenizer import count_tokens


def test_fixed_chunking_uses_overlap():
    text = " ".join(f"word{i}" for i in range(30))

    chunks = chunk_text(text, strategy="fixed", max_tokens=10, overlap_tokens=2)

    assert len(chunks) == 4
    assert chunks[1].text.startswith("word8")


def test_paragraph_chunking_keeps_paragraphs_together():
    text = "First paragraph has words.\n\nSecond paragraph has different words."

    chunks = chunk_text(text, strategy="paragraph", max_tokens=20, overlap_tokens=0)

    assert len(chunks) == 1
    assert count_tokens(chunks[0].text) <= 20


def test_section_chunking_labels_sections():
    text = "Introduction\nThis is intro text.\n\nMethods\nThis is method text."

    chunks = chunk_text(text, strategy="section", max_tokens=20, overlap_tokens=0)

    assert [chunk.section for chunk in chunks] == ["Introduction", "Methods"]
