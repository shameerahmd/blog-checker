from collections import Counter, defaultdict
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

from checker.rules import Finding
from checker.score import SEVERITY_POINTS

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"


def score_label(score: float) -> tuple[str, str]:
    """Return (css class, text) for a score."""
    if score >= 80:
        return "good", "Good to go"
    if score >= 60:
        return "ok", "Needs some edits"
    return "bad", "Needs work"


def highlight_line(text: str, findings: list[Finding]) -> Markup:
    """Return the line as safe HTML with each finding's text wrapped in <mark>."""
    lowered = text.lower()
    spans: list[tuple[int, int, Finding]] = []

    # Most severe first, so a high-severity finding wins if two overlap.
    for finding in sorted(findings, key=lambda f: -SEVERITY_POINTS.get(f.severity, 0)):
        needle = finding.matched_text.removesuffix("...").lower()
        if not needle:
            continue
        position = lowered.find(needle)
        while position != -1:
            end = position + len(needle)
            if all(end <= s or position >= e for s, e, _ in spans):
                spans.append((position, end, finding))
                break
            position = lowered.find(needle, position + 1)

    spans.sort(key=lambda span: span[0])

    parts: list[Markup] = []
    cursor = 0
    for start, end, finding in spans:
        parts.append(escape(text[cursor:start]))
        parts.append(
            Markup('<mark class="sev-{}" title="{}: {}">{}</mark>').format(
                finding.severity, finding.message, finding.suggestion, text[start:end]
            )
        )
        cursor = end
    parts.append(escape(text[cursor:]))
    return Markup("").join(parts)


def build_report(
    title: str,
    lines: list[tuple[int, str]],
    metrics: dict,
    findings: list[Finding],
    score: float,
) -> str:
    """Render the full HTML report as a string."""
    by_line: dict[int, list[Finding]] = defaultdict(list)
    for finding in findings:
        by_line[finding.line].append(finding)

    blocks = []
    for number, text in lines:
        if text.startswith("#"):
            hashes = len(text) - len(text.lstrip("#"))
            blocks.append(
                {
                    "number": number,
                    "heading_level": min(hashes + 1, 4),
                    "html": escape(text.lstrip("#").strip()),
                }
            )
        else:
            blocks.append(
                {
                    "number": number,
                    "heading_level": None,
                    "html": highlight_line(text, by_line[number]),
                }
            )

    severity_counts = Counter(f.severity for f in findings)
    counts = {
        level: severity_counts.get(level, 0) for level in ("high", "medium", "low")
    }
    label_class, label_text = score_label(score)

    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR), autoescape=select_autoescape(["html"])
    )
    return env.get_template("report.html").render(
        title=title,
        score=score,
        label_class=label_class,
        label_text=label_text,
        counts=counts,
        metrics=[
            (name.replace("_", " ").capitalize(), value)
            for name, value in metrics.items()
        ],
        findings=findings,
        blocks=blocks,
    )
