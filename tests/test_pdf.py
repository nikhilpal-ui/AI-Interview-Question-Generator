from io import BytesIO

import pytest
from conftest import question, question_set
from pypdf import PdfReader

from modules.pdf_generator import generate_pdf


def read(data):
    reader = PdfReader(BytesIO(data))
    return reader, "\n".join(page.extract_text() for page in reader.pages)


def test_pdf_contains_required_details():
    data = generate_pdf("Python Developer", "Beginner", "Technical",
                        question_set(2)["questions"], "Fresher", "2026-01-15 10:00")
    assert data.startswith(b"%PDF")
    _, text = read(data)
    for part in ["AI-Based Interview Question Generator", "Python Developer", "Beginner",
                 "Technical", "2026-01-15 10:00", "Q1.", "Q2.", "Suggested answer"]:
        assert part in text


def test_long_content_breaks_across_pages():
    long = question("lists")
    long["suggested_answer"] = "This is a long sentence about lists. " * 400
    reader, text = read(generate_pdf("Dev", "Advanced", "Mixed", [long] * 3))
    assert len(reader.pages) > 2
    assert "Q3." in text and "Page 2" in text


def test_special_characters_do_not_break_the_pdf():
    odd = question("generics")
    odd["suggested_answer"] = "Use List<T> & <b>unclosed  a → b\n    indented() ✓ 中文"
    _, text = read(generate_pdf("C++ <Dev> & Co", "Beginner", "Technical", [odd]))
    assert "List<T>" in text and "a -> b" in text


def test_no_questions_is_an_error():
    with pytest.raises(ValueError):
        generate_pdf("Dev", "Beginner", "HR", [])
