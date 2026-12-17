import tempfile
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from checker.loader import load_text
from checker.metrics import compute_metrics
from checker import report as report_module
from checker.rules import run_rules
from checker.score import calculate_score


def _fallback_build_report(name, lines, metrics, findings, score):
    """Render a simple HTML report if the report module has no builder."""
    import html

    rows = "".join(
        "<li><strong>Line {line}</strong> [{severity}] {text} — {message}</li>".format(
            line=html.escape(str(finding.line)),
            severity=html.escape(str(finding.severity)),
            text=html.escape(str(finding.matched_text)),
            message=html.escape(str(finding.message)),
        )
        for finding in findings
    ) or "<li>No findings. Nice work.</li>"

    return """
    <!doctype html>
    <html><head><meta charset="utf-8"><title>{title}</title></head>
    <body>
      <h1>{title}</h1>
      <p>Score: {score} / 100</p>
      <h2>Findings</h2>
      <ul>{rows}</ul>
      <h2>Draft</h2>
      <ol>{draft}</ol>
    </body></html>
    """.format(
        title=html.escape(name),
        score=html.escape(str(score)),
        rows=rows,
        draft="".join("<li>{}</li>".format(html.escape(line)) for line in lines),
    )


build_report = getattr(report_module, "build_report", _fallback_build_report)
score_label = getattr(report_module, "score_label", lambda score: (
    ("good", "Excellent") if score >= 80 else
    ("ok", "Needs work") if score >= 60 else
    ("bad", "Needs significant work")
))

st.set_page_config(page_title="Blog Checker", layout="centered")

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
html, body, .stApp, p, h1, h2, h3, label, button { font-family: 'Poppins', sans-serif; }
.block-container { max-width: 860px; padding-top: 1.5rem; }
header[data-testid="stHeader"] { background: transparent; }
.nav { display: flex; justify-content: space-between; align-items: center; padding: .5rem 0 1rem; }
.brand { font-weight: 700; font-size: 1.4rem; color: #262626; display: flex; align-items: center; gap: .5rem; }
.dot { width: 14px; height: 14px; border-radius: 50%; background: #3C9B46; display: inline-block; }
.nav-links { color: #6b7280; font-size: .9rem; }
.hero { background: #F5F7FA; border-radius: 16px; padding: 2.5rem 2rem; margin-bottom: 1.5rem; }
.hero h1 { font-size: 2.6rem; line-height: 1.2; margin: 0 0 .75rem; color: #262626; font-weight: 600; }
.hero .accent { color: #3C9B46; }
.hero p { color: #6b7280; margin: 0; }
.score-card { text-align: center; padding: 1.5rem; border-radius: 16px; background: #F5F7FA; margin: 1rem 0; }
.score { font-size: 3.5rem; font-weight: 700; line-height: 1.1; }
.good { color: #1b7f3b; } .ok { color: #a56a00; } .bad { color: #b42318; }
.stDownloadButton > button, .stButton > button {
  background: #2A8434; color: #fff; border: 0; border-radius: 6px; padding: .5rem 1.4rem; font-weight: 500;
}
.stDownloadButton > button:hover, .stButton > button:hover { background: #226b2a; color: #fff; }
.note { color: #6b7280; font-size: .85rem; text-align: center; margin-top: 2rem; }
</style>
"""

HERO = """
<div class="nav">
  <span class="brand"><span class="dot"></span>Blog Checker</span>
  <span class="nav-links">Readability &middot; Tone &middot; Style guide</span>
</div>
<div class="hero">
  <h1>Check your blog draft<br><span class="accent">in seconds</span></h1>
  <p>Upload a draft and get a score plus the exact lines to fix.</p>
</div>
"""

NOTE = '<p class="note">Your draft is checked on this computer and is not sent to any AI service.</p>'


def analyze_upload(name: str, data: bytes):
    """Save the upload to a temporary file, then run the same pipeline as the CLI."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / Path(name).name
        path.write_bytes(data)
        lines = load_text(str(path))
    metrics = compute_metrics(lines)
    findings = run_rules(lines)
    score = calculate_score(findings, metrics["word_count"])
    return lines, metrics, findings, score


st.markdown(STYLE, unsafe_allow_html=True)
st.markdown(HERO, unsafe_allow_html=True)

uploaded = st.file_uploader("Upload a draft (.md, .txt or .docx)", type=["md", "txt", "docx"])

if uploaded is None:
    st.info("Upload a draft to see its score and the lines to fix.")
    st.markdown(NOTE, unsafe_allow_html=True)
    st.stop()

try:
    lines, metrics, findings, score = analyze_upload(uploaded.name, uploaded.getvalue())
except Exception as error:  # show any read problem to the writer instead of a traceback
    st.error(f"Could not read this file: {error}")
    st.stop()

if not lines:
    st.warning("No text found in this file.")
    st.stop()

css_class, label = score_label(score)
st.markdown(
    f'<div class="score-card"><div class="score {css_class}">{score}</div>'
    f"<div>out of 100 &middot; {label}</div></div>",
    unsafe_allow_html=True,
)

counts = {level: sum(1 for f in findings if f.severity == level) for level in ("high", "medium", "low")}
st.caption(f"{counts['high']} high  |  {counts['medium']} medium  |  {counts['low']} low")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Words", metrics["word_count"])
col2.metric("Findings", len(findings))
col3.metric("Reading ease", metrics["flesch_reading_ease"])
col4.metric("Grade level", metrics["flesch_kincaid_grade"])

html = build_report(uploaded.name, lines, metrics, findings, score)
st.download_button(
    "Download HTML report",
    data=html,
    file_name=f"{Path(uploaded.name).stem}_report.html",
    mime="text/html",
)

tab_findings, tab_draft, tab_metrics = st.tabs(["Findings", "Highlighted draft", "All metrics"])

with tab_findings:
    if findings:
        st.dataframe(
            [
                {
                    "Line": f.line,
                    "Severity": f.severity,
                    "Found": f.matched_text,
                    "What to do": f"{f.message}. {f.suggestion}",
                }
                for f in findings
            ],
            hide_index=True,
        )
    else:
        st.success("No findings. Nice work.")

with tab_draft:
    components.html(html, height=700, scrolling=True)

with tab_metrics:
    st.table(
        {
            "Metric": [name.replace("_", " ").capitalize() for name in metrics],
            "Value": [str(value) for value in metrics.values()],
        }
    )

st.markdown(NOTE, unsafe_allow_html=True)