from pathlib import Path
from typing import Annotated
import typer
from checker.compare import compare_files
from checker.loader import load_text
from checker.metrics import compute_metrics
from checker.report import build_report
from checker.rules import run_rules
from checker.score import calculate_score

app = typer.Typer(help="Blog post readability and tone checker.")


@app.callback()
def main() -> None:
    """Blog post readability and tone checker."""


@app.command()
def analyze(
    path: Annotated[str, typer.Argument(help="Path to a .md, .txt or .docx draft")],
    report_path: Annotated[
        Path | None, typer.Option("--report", help="Also write an HTML report to this file")
    ] = None,
) -> None:
    """Print the score, readability metrics and style findings for a draft."""
    try:
        lines = load_text(path)
    except (FileNotFoundError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error

    metrics = compute_metrics(lines)
    findings = run_rules(lines)
    score = calculate_score(findings, metrics["word_count"])

    typer.echo(f"Readability report for {path}")
    typer.echo("-" * 44)
    typer.echo(f"{'Overall score':<34}{score} / 100")
    for name, value in metrics.items():
        typer.echo(f"{name.replace('_', ' ').capitalize():<34}{value}")

    typer.echo("")
    typer.echo(f"Findings: {len(findings)}")
    typer.echo("-" * 44)
    for f in findings:
        typer.echo(f'Line {f.line} [{f.severity}] {f.rule_id}: "{f.matched_text}"')
        typer.echo(f"    -> {f.suggestion}")

    if report_path is not None:
        html = build_report(Path(path).name, lines, metrics, findings, score)
        report_path.write_text(html, encoding="utf-8")
        typer.echo("")
        typer.echo(f"HTML report written to {report_path}")

@app.command()
def compare(
    old: Annotated[str, typer.Argument(help="Earlier version of the draft")],
    new: Annotated[str, typer.Argument(help="Newer version of the draft")],
) -> None:
    """Compare two versions of a draft and show whether the score improved."""
    try:
        result = compare_files(old, new)
    except (FileNotFoundError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error

    delta = result["delta"]
    if delta > 0:
        verdict = f"Improved by {delta} points"
    elif delta < 0:
        verdict = f"Got worse by {abs(delta)} points"
    else:
        verdict = "No change in score"

    typer.echo(f"Old score: {result['old_score']}")
    typer.echo(f"New score: {result['new_score']}")
    typer.echo(verdict)
    for rule_id, (before, after) in result["rule_changes"].items():
        typer.echo(f"  {rule_id}: {before} -> {after}")        


if __name__ == "__main__":
    app()
