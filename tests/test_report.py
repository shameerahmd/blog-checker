from checker.report import build_report, highlight_line
from checker.rules import Finding


def finding(matched: str = "very", severity: str = "low") -> Finding:
    return Finding("filler-words", 1, matched, severity, "Filler word", "Delete it")


def test_highlight_wraps_match_in_mark():
    html = highlight_line("This is very good.", [finding()])
    assert '<mark class="sev-low" title="Filler word: Delete it">very</mark>' in html


def test_highlight_escapes_html_in_draft():
    html = highlight_line("<b>bold</b> very", [finding()])
    assert "&lt;b&gt;" in html
    assert "<b>" not in html


def test_highlight_marks_repeated_word_twice():
    html = highlight_line("very big and very small", [finding(), finding()])
    assert html.count("<mark") == 2


def test_report_has_score_heading_and_highlight():
    lines = [(1, "# Title"), (2, "This is very good.")]
    f = Finding("filler-words", 2, "very", "low", "Filler word", "Delete it")
    html = build_report("post.md", lines, {"word_count": 4}, [f], 97.0)
    assert "97.0" in html
    assert "<h2>Title</h2>" in html
    assert 'class="sev-low"' in html


def test_report_without_findings_says_so():
    html = build_report("post.md", [(1, "Clear text.")], {"word_count": 2}, [], 100.0)
    assert "No findings" in html
