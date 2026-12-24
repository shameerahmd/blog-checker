from pathlib import Path

from checker.loader import load_text
from checker.metrics import compute_metrics
from checker.rules import run_rules
from checker.score import calculate_score

for path in sorted(Path("samples").glob("*")):
    if path.suffix.lower() not in {".md", ".txt", ".docx"}:
        continue
    lines = load_text(str(path))
    words = compute_metrics(lines)["word_count"]
    findings = run_rules(lines)
    score = calculate_score(findings, words)
    print(
        f"{path.name:<25}{words:>6} words {len(findings):>4} findings   score {score:>6}"
    )
