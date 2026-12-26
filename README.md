# Blog Checker

A Python tool that reads a blog draft (.md, .txt or .docx), scores it from 0 to 100 against a style guide, and points to the exact lines that need work. It has a command-line tool and a Streamlit web app, and it produces a downloadable HTML report.

## What it checks

- Readability: Flesch Reading Ease and Flesch-Kincaid grade level
- Sentence length, long paragraphs and repeated sentence openings
- Passive voice (an estimate, see limitations)
- Filler words, buzzwords, jargon, hedging, banned phrases, unsupported praise, vague claims, exclamation marks and more (17 rules in `rules/style_guide.yaml`)

## Setup

Requires Python 3.12 or newer.

Windows (PowerShell):

```powershell
git clone https://github.com/shameerahmd/blog-checker.git
cd blog-checker
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Mac or Linux:

```bash
git clone https://github.com/shameerahmd/blog-checker.git
cd blog-checker
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Command line:

```bash
python -m checker analyze samples/post1.md
python -m checker analyze samples/post1.md --report report.html
python -m checker compare old_draft.md new_draft.md
```

Web app:

```bash
streamlit run app.py
```

Upload a draft, see the score and findings, and download the HTML report.

## Changing the rules

Rules live in `rules/style_guide.yaml`, so no Python is needed. Example:

```yaml
- id: filler-words
  type: word_list # word_list | regex | max_sentence_words | max_paragraph_sentences | repeated_openings
  words: [very, really, just, actually]
  severity: low # low | medium | high
  message: "Filler word"
  suggestion: "Delete it or use a stronger word"
```

## How the score works

Each finding costs points by severity (high 5, medium 3, low 1). The total is divided by the word count per 100 words, multiplied by a scale of 2, and subtracted from 100. The score never goes below 0. Dividing by length means long posts are not punished just for being long.

## Calibration notes

Scores on the 5 published sample posts and one deliberately bad draft:

| File         | Words | Findings | Score |
| ------------ | ----- | -------- | ----- |
| bad_draft.md | 61    | 12       | 14.8  |
| post1.md     | 1071  | 19       | 90.8  |
| post2.md     | 1341  | 23       | 90.9  |
| post3.md     | 1320  | 21       | 91.7  |
| post4.md     | 1156  | 19       | 91.5  |
| post5.md     | 1424  | 42       | 84.8  |

Published posts score above 80 and the bad draft scores far lower, so the weights and scale were kept. Run `python calibrate.py` to reproduce this table.

## Tests

```bash
pytest
pytest --cov=checker --cov-report=term-missing
```

Coverage: 97%

## Project structure

```text
checker/
  loader.py      read .md / .txt / .docx into numbered lines
  metrics.py     readability and structure numbers
  rules.py       loads the YAML and runs the rules
  score.py       findings to a 0-100 score
  report.py      HTML report (template in checker/templates/)
  cli.py         command-line tool
app.py           Streamlit web app
rules/           editable style guide
tests/           pytest tests
samples/         sample drafts
```

## Known limitations

- Passive voice detection is a pattern-based estimate. It can flag phrases such as "is often" and miss some real passives.
- In .docx files, "line" means paragraph number, because Word has no lines.
- For long-sentence and long-paragraph findings, the report highlights only the first 60 characters.
- The optional AI rewrite step (`--suggest`) is not built.
