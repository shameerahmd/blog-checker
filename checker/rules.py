import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from checker.metrics import split_sentences

DEFAULT_RULES_PATH = (
    Path(__file__).resolve().parent.parent / "rules" / "style_guide.yaml"
)


@dataclass
class Finding:
    rule_id: str
    line: int
    matched_text: str
    severity: str
    message: str
    suggestion: str


def load_rules(path: Path | str = DEFAULT_RULES_PATH) -> list[dict]:
    """Read the rule list from the YAML style guide."""
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)["rules"]


def _finding(rule: dict, line: int, matched: str) -> Finding:
    return Finding(
        rule["id"], line, matched, rule["severity"], rule["message"], rule["suggestion"]
    )


def check_word_list(rule: dict, lines: list[tuple[int, str]]) -> list[Finding]:
    terms = "|".join(re.escape(word) for word in rule["words"])
    pattern = re.compile(rf"\b({terms})\b", re.IGNORECASE)
    return [
        _finding(rule, n, m.group(0))
        for n, text in lines
        for m in pattern.finditer(text)
    ]


def check_regex(rule: dict, lines: list[tuple[int, str]]) -> list[Finding]:
    pattern = re.compile(rule["pattern"], re.IGNORECASE)
    return [
        _finding(rule, n, m.group(0))
        for n, text in lines
        for m in pattern.finditer(text)
    ]


def check_max_sentence_words(rule: dict, lines: list[tuple[int, str]]) -> list[Finding]:
    findings = []
    for n, text in lines:
        for sentence in split_sentences(text):
            if len(sentence.split()) > rule["limit"]:
                findings.append(_finding(rule, n, sentence[:60] + "..."))
    return findings


def check_max_paragraph_sentences(
    rule: dict, lines: list[tuple[int, str]]
) -> list[Finding]:
    return [
        _finding(rule, n, text[:60] + "...")
        for n, text in lines
        if len(split_sentences(text)) > rule["limit"]
    ]


def _first_word(sentence: str) -> str:
    match = re.match(r"\W*(\w+)", sentence)
    return match.group(1).lower() if match else ""


def check_repeated_openings(rule: dict, lines: list[tuple[int, str]]) -> list[Finding]:
    count = rule.get("count", 3)
    sentences = [(n, s) for n, text in lines for s in split_sentences(text)]
    findings = []
    run = 1
    for i in range(1, len(sentences)):
        current = _first_word(sentences[i][1])
        run = run + 1 if current and current == _first_word(sentences[i - 1][1]) else 1
        if run == count:
            findings.append(_finding(rule, sentences[i][0], current))
    return findings


RULE_TYPES = {
    "word_list": check_word_list,
    "regex": check_regex,
    "max_sentence_words": check_max_sentence_words,
    "max_paragraph_sentences": check_max_paragraph_sentences,
    "repeated_openings": check_repeated_openings,
}


def run_rules(
    lines: list[tuple[int, str]], rules: list[dict] | None = None
) -> list[Finding]:
    """Run every rule over the draft's text (headings skipped) and return findings by line."""
    rules = load_rules() if rules is None else rules
    prose = [(n, text) for n, text in lines if not text.startswith("#")]
    findings: list[Finding] = []
    for rule in rules:
        check = RULE_TYPES.get(rule["type"])
        if check is None:
            raise ValueError(
                f"Unknown rule type '{rule['type']}' in rule '{rule['id']}'"
            )
        findings.extend(check(rule, prose))
    return sorted(findings, key=lambda f: (f.line, f.rule_id))
