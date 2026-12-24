import pytest

from checker.rules import Finding
from checker.score import calculate_score


def finding(severity: str) -> Finding:
    return Finding("x", 1, "text", severity, "msg", "fix")


def test_no_findings_scores_100():
    assert calculate_score([], 500) == 100.0


def test_known_value():
    # 1 medium finding (3 points) in 100 words, scale 2: 100 - 3 * 2 = 94
    assert calculate_score([finding("medium")], 100) == 94.0


def test_high_severity_costs_more_than_low():
    assert calculate_score([finding("high")], 100) < calculate_score(
        [finding("low")], 100
    )


def test_score_never_below_zero():
    assert calculate_score([finding("high")] * 50, 20) == 0.0


def test_longer_text_with_same_findings_scores_higher():
    findings = [finding("medium")] * 3
    assert calculate_score(findings, 1000) > calculate_score(findings, 100)


def test_zero_words_scores_100():
    assert calculate_score([finding("high")], 0) == 100.0


def test_unknown_severity_raises():
    with pytest.raises(ValueError):
        calculate_score([finding("critical")], 100)
