"""Headless smoke tests: every dashboard view renders from saved artifacts without an exception."""
import re

import pytest
from streamlit.testing.v1 import AppTest

from src import config as C

ENTRY = str(C.ROOT / "app" / "streamlit_app.py")
PAGES = ["views/methodology.py", "views/analyze.py", "views/performance.py", "views/explainability.py"]


def open_page(page):
    at = AppTest.from_file(ENTRY, default_timeout=180)
    at.run()
    at.switch_page(page).run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page):
    at = open_page(page)
    assert not at.exception, at.exception


def test_analyze_shows_probability_and_blocks_invalid_age():
    at = open_page("views/analyze.py")
    assert any("Estimated probability of default" in h.proto.body for h in at.get("html"))
    next(n for n in at.number_input if n.label.startswith("Age")).set_value(12).run()
    assert any("age must be between 18 and 100" in e.value for e in at.error)
    assert not any("Estimated probability of default" in h.proto.body for h in at.get("html"))


def test_edit_marks_whatif_change():
    at = open_page("views/analyze.py")
    next(n for n in at.number_input if n.label.startswith("Credit limit")).set_value(90000).run()
    assert not at.exception
    assert any(re.search(r'class="[^"]*\bchanged\b', h.proto.body) for h in at.get("html"))
    assert any(b.label.startswith("Reset 1 edited field") for b in at.button)
