"""Runs the real Streamlit script headlessly in demo mode."""
import importlib
import sys
from pathlib import Path

import pytest

pytest.importorskip("streamlit.testing.v1")
from streamlit.testing.v1 import AppTest  # noqa: E402


@pytest.fixture
def demo_app(monkeypatch, tmp_path):
    for k in ("GMAIL_ADDRESS", "GMAIL_APP_PASS", "GMAIL_ACCOUNTS", "GROQ_API_KEY", "APP_PASSWORD"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("DEMO_MODE", "1")
    monkeypatch.setenv("LOG_FILE_PATH", str(tmp_path / "a.log"))
    monkeypatch.setenv("DB_FILE", str(tmp_path / "a.db"))
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: False)
    sys.modules.pop("agent", None)
    sys.modules.pop("access", None)
    importlib.invalidate_caches()
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "streamlit_app.py"), default_timeout=30)
    yield at
    sys.modules.pop("agent", None)


def test_demo_banner_and_empty_state(demo_app):
    at = demo_app.run()
    assert not at.exception
    assert any("fictional sample emails" in i.value for i in at.info)


def test_loading_the_sample_inbox_shows_six_emails(demo_app):
    at = demo_app.run()
    next(b for b in at.sidebar.button if "Load sample inbox" in b.label).click()
    at.run()
    assert not at.exception
    assert len(at.expander) >= 6
    assert at.metric[0].value == "6"


def _real_inbox_app(monkeypatch, tmp_path, password=""):
    for k in ("DEMO_MODE", "GROQ_API_KEY", "APP_PASSWORD"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("GMAIL_ADDRESS", "owner@gmail.com")
    monkeypatch.setenv("GMAIL_APP_PASS", "abcd efgh ijkl mnop")
    if password:
        monkeypatch.setenv("APP_PASSWORD", password)
    monkeypatch.setenv("LOG_FILE_PATH", str(tmp_path / "a.log"))
    monkeypatch.setenv("DB_FILE", str(tmp_path / "a.db"))
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: False)
    sys.modules.pop("agent", None)
    sys.modules.pop("access", None)
    path = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")
    return AppTest.from_file(path, default_timeout=30)


def test_real_inbox_without_password_is_blocked_on_a_public_host(monkeypatch, tmp_path):
    at = _real_inbox_app(monkeypatch, tmp_path).run()
    assert any("APP_PASSWORD" in e.value for e in at.error)
    assert len(at.metric) == 0 and len(at.expander) == 0
    sys.modules.pop("agent", None)


def test_real_inbox_with_password_asks_for_it(monkeypatch, tmp_path):
    at = _real_inbox_app(monkeypatch, tmp_path, password="s3cret-pass").run()
    assert len(at.text_input) == 1 and len(at.metric) == 0
    at.text_input[0].input("wrong").run()
    assert any("Wrong password" in e.value for e in at.error) and len(at.metric) == 0
    sys.modules.pop("agent", None)
