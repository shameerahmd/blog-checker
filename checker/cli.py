import typer

from checker.loader import load_text
from checker.metrics import compute_metrics

app = typer.Typer(help="Blog post readability and tone checker.")


@app.callback()
def main() -> None:
    """Blog post readability and tone checker."""


@app.command()
def analyze(path: str = typer.Argument(..., help="Path to a .md, .txt or .docx draft")) -> None:
    """Print readability metrics for a draft."""
    try:
        lines = load_text(path)
    except (FileNotFoundError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error

    metrics = compute_metrics(lines)
    typer.echo(f"Readability report for {path}")
    typer.echo("-" * 44)
    for name, value in metrics.items():
        typer.echo(f"{name.replace('_', ' ').capitalize():<34}{value}")


if __name__ == "__main__":
    app()