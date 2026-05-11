from pdf_summarizer.extraction.pdf_reader import PageText
from pdf_summarizer.extraction.text_cleaner import clean_pages


def test_clean_pages_removes_repeated_headers_and_page_numbers():
    pages = [
        PageText(1, "Report Title\nThis is hyphen-\nated text\n1"),
        PageText(2, "Report Title\nMore body text\n2"),
        PageText(3, "Report Title\nFinal body text\n3"),
    ]

    cleaned = clean_pages(pages)

    assert "Report Title" not in cleaned[0].text
    assert "hyphenated text" in cleaned[0].text
    assert cleaned[1].text == "More body text"
