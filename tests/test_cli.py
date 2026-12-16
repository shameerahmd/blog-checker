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