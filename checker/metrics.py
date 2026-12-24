import re

import textstat

LONG_SENTENCE_WORDS = 25
ABBREVIATIONS = ("e.g.", "i.e.", "etc.", "vs.", "Dr.", "Mr.", "Mrs.", "Ms.")
PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being)\s+\w+(ed|en)\b", re.IGNORECASE)


def split_sentences(text: str) -> list[str]:
    """Split a paragraph into sentences, ignoring dots in common abbreviations."""
    protected = text
    for abbr in ABBREVIATIONS:
        protected = protected.replace(abbr, abbr.replace(".", "<dot>"))
    parts = re.split(r"(?<=[.!?])\s+", protected)
    return [p.replace("<dot>", ".").strip() for p in parts if p.strip()]


def compute_metrics(lines: list[tuple[int, str]]) -> dict:
    """Return readability and structure numbers for a loaded draft."""
    headings = [text for _, text in lines if text.startswith("#")]
    paragraphs = [text for _, text in lines if not text.startswith("#")]
    prose = " ".join(paragraphs)

    sentences = [s for p in paragraphs for s in split_sentences(p)]
    word_counts = [len(s.split()) for s in sentences]
    total_words = sum(word_counts)
    sentence_count = len(sentences)
    long_count = sum(1 for c in word_counts if c > LONG_SENTENCE_WORDS)

    return {
        "word_count": total_words,
        "sentence_count": sentence_count,
        "avg_sentence_length": round(total_words / sentence_count, 1)
        if sentence_count
        else 0,
        "long_sentence_share": round(long_count / sentence_count, 2)
        if sentence_count
        else 0,
        "flesch_reading_ease": round(textstat.flesch_reading_ease(prose), 1)
        if prose
        else 0,
        "flesch_kincaid_grade": round(textstat.flesch_kincaid_grade(prose), 1)
        if prose
        else 0,
        "heading_count": len(headings),
        "paragraph_count": len(paragraphs),
        "longest_paragraph_sentences": max(
            (len(split_sentences(p)) for p in paragraphs), default=0
        ),
        "passive_count": len(PASSIVE.findall(prose)),
    }
