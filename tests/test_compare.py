from typer.testing import CliRunner

from checker.cli import app
from checker.compare import compare_files

runner = CliRunner()


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_cleaner_draft_scores_higher(tmp_path):
    old = write(tmp_path, "old.md", "We will leverage a very cutting-edge tool!")
    new = write(tmp_path, "new.md", "We will use a new tool.")
    result = compare_files(old, new)
    assert result["delta"] > 0
    assert result["rule_changes"]["buzzwords"][1] == 0


def test_identical_drafts_show_no_change(tmp_path):
    path = write(tmp_path, "a.md", "We will use a new tool.")
    result = compare_files(path, path)
    assert result["delta"] == 0
    assert result["rule_changes"] == {}


def test_compare_command_reports_improvement(tmp_path):
    old = write(tmp_path, "old.md", "We will leverage a very cutting-edge tool!")
    new = write(tmp_path, "new.md", "We will use a new tool.")
    result = runner.invoke(app, ["compare", old, new])
    assert result.exit_code == 0
    assert "Improved" in result.output


def test_compare_missing_file_fails(tmp_path):
    result = runner.invoke(app, ["compare", "nope.md", "nope2.md"])
    assert result.exit_code == 1