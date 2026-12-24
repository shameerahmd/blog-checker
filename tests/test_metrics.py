from checker.metrics import compute_metrics, split_sentences


def test_split_sentences_basic():
    assert split_sentences("One. Two! Three?") == ["One.", "Two!", "Three?"]


def test_split_sentences_keeps_abbreviations():
    assert len(split_sentences("Use tools, e.g. Git. Then commit.")) == 2


def test_counts_words_sentences_and_headings():
    lines = [(1, "# Title"), (2, "One two three. Four five.")]
    m = compute_metrics(lines)
    assert m["word_count"] == 5
    assert m["sentence_count"] == 2
    assert m["heading_count"] == 1
    assert m["avg_sentence_length"] == 2.5


def test_long_sentence_share():
    long_sentence = " ".join(["word"] * 26) + "."
    m = compute_metrics([(1, long_sentence + " Short one.")])
    assert m["long_sentence_share"] == 0.5


def test_passive_voice_estimate():
    assert (
        compute_metrics([(1, "The report was written by the team.")])["passive_count"]
        == 1
    )
    assert compute_metrics([(1, "The team wrote the report.")])["passive_count"] == 0


def test_empty_input_does_not_crash():
    m = compute_metrics([])
    assert m["word_count"] == 0
    assert m["flesch_reading_ease"] == 0


def test_simple_text_is_easier_to_read():
    simple = compute_metrics([(1, "The cat sat. The dog ran.")])
    hard = compute_metrics(
        [
            (
                1,
                "Organizational interoperability necessitates comprehensive infrastructural standardization.",
            )
        ]
    )
    assert simple["flesch_reading_ease"] > hard["flesch_reading_ease"]
