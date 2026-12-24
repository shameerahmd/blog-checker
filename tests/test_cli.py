from typer.testing import CliRunner

from checker.cli import app

runner = CliRunner()


def test_analyze_prints_report(tmp_path):
    draft = tmp_path / "a.md"
    draft.write_text("# Title\n\nOne two three.\n", encoding="utf-8")
    result = runner.invoke(app, ["analyze", str(draft)])
    assert result.exit_code == 0
    assert "Word count" in result.output


def test_analyze_missing_file_fails():
    result = runner.invoke(app, ["analyze", "nope.md"])
    assert result.exit_code == 1


def test_analyze_writes_html_report(tmp_path):
    draft = tmp_path / "a.md"
    draft.write_text("# Title\n\nThis is very good.\n", encoding="utf-8")
    out = tmp_path / "report.html"
    result = runner.invoke(app, ["analyze", str(draft), "--report", str(out)])
    assert result.exit_code == 0
    assert "<html" in out.read_text(encoding="utf-8")
