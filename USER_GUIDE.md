# Blog Checker: User Guide for Writers

## Check a draft

1. Open the app. Ask the developer for the link, or run `streamlit run app.py`.
2. Click **Browse files** and choose your draft (.md, .txt or .docx).
3. Read your score and the findings list.

## Reading your score

| Score        | Meaning          |
| ------------ | ---------------- |
| 80 and above | Good to go       |
| 60 to 79     | Needs some edits |
| Below 60     | Needs work       |

Published Brite posts usually score between 85 and 92, so you don't need 100.

## Reading the findings

Each finding shows the line, how serious it is (high, medium or low), the text it found, and what to do. In the **Highlighted draft** tab, hover over a coloured highlight to see the suggestion.

## Download the report

Click **Download HTML report** to save a page you can open in any browser or share with your editor.

## When a finding looks wrong

The tool is a guide, not a judge. Passive voice detection in particular is an estimate. If a finding is wrong, ignore it and tell the developer, who can change the rules in `rules/style_guide.yaml`.

## Privacy

Your draft is checked on the computer running the app. It is not sent to any AI service.
