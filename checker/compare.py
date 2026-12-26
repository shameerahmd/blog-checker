from collections import Counter
from dataclasses import dataclass

from checker.loader import load_text
from checker.metrics import compute_metrics
from checker.rules import run_rules
from checker.score import calculate_score


@dataclass
class Analysis:
    score: float
    rule_counts: Counter


def analyze_file(path: str) -> Analysis:
    """Load a draft and return its score and how many findings each rule produced."""
    lines = load_text(path)
    metrics = compute_metrics(lines)
    findings = run_rules(lines)
    score = calculate_score(findings, metrics["word_count"])
    return Analysis(score, Counter(f.rule_id for f in findings))


def compare_files(old_path: str, new_path: str) -> dict:
    """Compare two versions of a draft; rule_changes maps rule id to (before, after)."""
    old = analyze_file(old_path)
    new = analyze_file(new_path)
    rule_changes = {}
    for rule_id in sorted(set(old.rule_counts) | set(new.rule_counts)):
        before, after = old.rule_counts[rule_id], new.rule_counts[rule_id]
        if before != after:
            rule_changes[rule_id] = (before, after)
    return {
        "old_score": old.score,
        "new_score": new.score,
        "delta": round(new.score - old.score, 1),
        "rule_changes": rule_changes,
    }