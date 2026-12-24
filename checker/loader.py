from pathlib import Path

from docx import Document

SUPPORTED = {".md", ".txt", ".docx"}


def load_text(path: str) -> list[tuple[int, str]]:
    """Read a draft and return (line_number, text) pairs, skipping blank lines.

    For .docx files the number is the paragraph number, since Word has no lines.
    """
    file = Path(path)
    if not file.exists():
        raise FileNotFoundError(f"File not found: {path}")

    suffix = file.suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported file type '{suffix}'. Use .md, .txt or .docx")

    if suffix == ".docx":
        raw = [p.text for p in Document(str(file)).paragraphs]
    else:
        raw = file.read_text(encoding="utf-8").splitlines()

    return [
        (number, text.strip())
        for number, text in enumerate(raw, start=1)
        if text.strip()
    ]
