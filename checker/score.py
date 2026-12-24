from checker.rules import Finding

SEVERITY_POINTS = {"high": 5, "medium": 3, "low": 1}
SCALE = 2.0


def calculate_score(
    findings: list[Finding], word_count: int, scale: float = SCALE
) -> float:
    """Return a 0-100 score. Findings cost points by severity, scaled per 100 words."""
    if word_count <= 0:
        return 100.0

    penalty = 0
    for finding in findings:
        if finding.severity not in SEVERITY_POINTS:
            raise ValueError(
                f"Unknown severity '{finding.severity}' in rule '{finding.rule_id}'"
            )
        penalty += SEVERITY_POINTS[finding.severity]

    density = penalty / (word_count / 100)  # penalty points per 100 words
    return round(max(0.0, 100 - density * scale), 1)
