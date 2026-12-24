import pytest

from checker.rules import load_rules, run_rules


def make_rule(**kwargs):
    rule = {"id": "t", "severity": "low", "message": "m", "suggestion": "s"}
    rule.update(kwargs)
    return rule


def test_style_guide_has_at_least_15_rules():
    assert len(load_rules()) >= 15


def test_word_list_reports_line_and_text():
    rule = make_rule(type="word_list", words=["very", "really"])
    found = run_rules([(1, "A clean line."), (4, "This is very good.")], [rule])
    assert len(found) == 1
    assert found[0].line == 4
    assert found[0].matched_text == "very"


def test_word_list_matches_whole_words_only():
    rule = make_rule(type="word_list", words=["just"])
    assert run_rules([(1, "Justice and adjust matter.")], [rule]) == []


def test_word_list_is_case_insensitive():
    rule = make_rule(type="word_list", words=["really"])
    assert len(run_rules([(1, "Really good.")], [rule])) == 1


def test_long_sentence_rule():
    rule = make_rule(type="max_sentence_words", limit=5)
    found = run_rules([(2, "One two three four five six. Short one.")], [rule])
    assert len(found) == 1
    assert found[0].line == 2


def test_long_paragraph_rule():
    rule = make_rule(type="max_paragraph_sentences", limit=2)
    assert len(run_rules([(1, "A. B. C.")], [rule])) == 1


def test_regex_rule_finds_passive_voice():
    rule = make_rule(type="regex", pattern=r"\b(was|were)\s+\w+ed\b")
    found = run_rules([(1, "It was implemented by the team.")], [rule])
    assert found[0].matched_text == "was implemented"


def test_repeated_openings_flags_three_in_a_row():
    rule = make_rule(type="repeated_openings", count=3)
    lines = [(1, "We built a tool."), (2, "We fixed bugs."), (3, "We shipped it.")]
    found = run_rules(lines, [rule])
    assert len(found) == 1
    assert found[0].line == 3


def test_repeated_openings_ignores_two_in_a_row():
    rule = make_rule(type="repeated_openings", count=3)
    assert run_rules([(1, "We built it."), (2, "We shipped it.")], [rule]) == []


def test_headings_are_skipped():
    rule = make_rule(type="word_list", words=["very"])
    assert run_rules([(1, "# Very big title")], [rule]) == []


def test_unknown_rule_type_raises():
    with pytest.raises(ValueError):
        run_rules([(1, "text")], [make_rule(type="nonsense")])


def test_real_style_guide_catches_bad_text():
    text = "We will leverage a really cutting-edge tool!"
    ids = {f.rule_id for f in run_rules([(1, text)])}
    assert {"buzzwords", "filler-words", "exclamation-marks"} <= ids
