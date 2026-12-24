from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app.py"


def test_app_renders_without_error():
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not at.exception


def test_app_shows_hero_and_upload_prompt():
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    assert any("Check your blog draft" in m.value for m in at.markdown)
    assert len(at.info) == 1
