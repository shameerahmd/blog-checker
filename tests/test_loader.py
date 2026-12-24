import pytest
from docx import Document

from checker.loader import load_text


def test_loads_txt_and_skips_blank_lines(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("First line\n\nThird line\n", encoding="utf-8")
    assert load_text(str(f)) == [(1, "First line"), (3, "Third line")]


def test_loads_docx_paragraphs(tmp_path):
    f = tmp_path / "a.docx"
    doc = Document()
    doc.add_paragraph("Hello world")
    doc.save(str(f))
    assert load_text(str(f)) == [(1, "Hello world")]


def test_rejects_unsupported_type(tmp_path):
    f = tmp_path / "a.pdf"
    f.write_text("x")
    with pytest.raises(ValueError):
        load_text(str(f))
