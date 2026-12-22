import importlib
import sys

import pytest

ENV_KEYS = [
    "GROQ_API_KEY", "GROQ_MODEL", "GMAIL_ADDRESS", "GMAIL_APP_PASS", "GMAIL_ACCOUNTS",
    "DEMO_MODE", "APP_PASSWORD", "SLACK_WEBHOOK", "DASHBOARD_URL", "DB_FILE", "LOG_FILE_PATH",
]


@pytest.fixture
def load_agent(monkeypatch, tmp_path):
    """Import backend/agent.py fresh with a controlled environment."""
    def _load(**env):
        for k in ENV_KEYS:
            monkeypatch.delenv(k, raising=False)
        monkeypatch.setenv("LOG_FILE_PATH", str(tmp_path / "agent.log"))
        monkeypatch.setenv("DB_FILE", str(tmp_path / "agent.db"))
        for k, v in env.items():
            monkeypatch.setenv(k, v)
        monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: False)
        sys.modules.pop("agent", None)
        return importlib.import_module("agent")
    yield _load
    sys.modules.pop("agent", None)
