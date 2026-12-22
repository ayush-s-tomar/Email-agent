import json
import types

import pytest


class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0
        self.kwargs = []
        self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls += 1
        self.kwargs.append(kwargs)
        text = self.replies.pop(0)
        msg = types.SimpleNamespace(content=text)
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])


GOOD = json.dumps({
    "category": "lead", "priority": "high", "summary": "s", "key_info": "k",
    "sentiment": "positive", "action_required": True, "draft_reply": "d", "confidence": 0.9,
})


def test_default_model_is_current(load_agent):
    agent = load_agent(GROQ_API_KEY="gsk_test")
    assert agent.GROQ_MODEL == "openai/gpt-oss-120b"
    assert "llama-3.3" not in agent.GROQ_MODEL


def test_model_comes_from_environment(load_agent):
    agent = load_agent(GROQ_API_KEY="gsk_test", GROQ_MODEL="some/other-model")
    assert agent.GROQ_MODEL == "some/other-model"


def test_no_gmail_credentials_means_demo_mode(load_agent):
    agent = load_agent(GROQ_API_KEY="gsk_test")
    assert agent.DEMO_MODE is True
    assert agent.ACCOUNTS == []


def test_demo_flag_overrides_credentials(load_agent):
    agent = load_agent(GMAIL_ADDRESS="me@gmail.com", GMAIL_APP_PASS="abcd efgh ijkl mnop", DEMO_MODE="1")
    assert agent.DEMO_MODE is True
    assert agent.ACCOUNTS == []


def test_real_mode_needs_credentials(load_agent):
    agent = load_agent(GMAIL_ADDRESS="me@gmail.com", GMAIL_APP_PASS="abcd efgh ijkl mnop")
    assert agent.DEMO_MODE is False
    assert agent.ACCOUNTS[0]["email"] == "me@gmail.com"


def test_import_works_without_groq_key(load_agent):
    agent = load_agent()
    assert agent.groq_client is None


def test_thread_key_strips_reply_prefixes(load_agent):
    agent = load_agent()
    assert agent.compute_thread_key("Re: RE: Fwd: Hello there") == "hello there"
    assert agent.compute_thread_key("   ") == "untitled"


def test_demo_cycle_without_ai_uses_sample_analysis(load_agent):
    agent = load_agent()
    items = agent.run_demo_cycle(use_ai=False)
    assert len(items) == 6
    cats = {i["analysis"]["category"] for i in items}
    assert {"lead", "client", "support", "newsletter", "spam", "other"} == cats
    # running twice does not duplicate
    assert len(agent.run_demo_cycle(use_ai=False)) == 6


def test_demo_cycle_uses_live_analysis_when_available(load_agent):
    agent = load_agent(GROQ_API_KEY="gsk_test")
    fake = FakeClient([GOOD] * 6)
    agent.groq_client = fake
    agent.run_demo_cycle(use_ai=True)
    assert fake.calls == 6
    assert all(k["model"] == "openai/gpt-oss-120b" for k in fake.kwargs)
    assert all(k["max_tokens"] >= 1000 for k in fake.kwargs)


def test_demo_cycle_falls_back_when_ai_fails(load_agent, monkeypatch):
    agent = load_agent(GROQ_API_KEY="gsk_test")
    agent.groq_client = FakeClient(["not json"] * 6)
    monkeypatch.setattr(agent.time, "sleep", lambda s: None)
    items = agent.run_demo_cycle(use_ai=True)
    assert len(items) == 6
    assert all(i["analysis"]["confidence"] > 0 for i in items)


def test_demo_stats_come_from_memory(load_agent):
    agent = load_agent()
    agent.run_demo_cycle(use_ai=False)
    stats = agent.get_db_stats()
    assert stats["total"] == 6 and stats["pending"] == 6 and stats["leads"] == 1


def test_demo_never_sends_mail(load_agent, monkeypatch):
    agent = load_agent()
    agent.run_demo_cycle(use_ai=False)

    def boom(*a, **k):
        raise AssertionError("SMTP must not be used in demo mode")

    monkeypatch.setattr(agent, "send_email", boom)
    monkeypatch.setattr(agent.smtplib, "SMTP", boom)
    eid = next(iter(agent.PROCESSED))
    assert agent.send_approved_reply(eid) is True
    assert agent.PROCESSED[eid]["status"] == "sent"
    assert agent.get_db_stats()["sent"] == 1


def test_reset_demo_clears_state(load_agent):
    agent = load_agent()
    agent.run_demo_cycle(use_ai=False)
    agent.reset_demo()
    assert agent.PROCESSED == {}


def test_analyze_email_parses_fenced_json(load_agent):
    agent = load_agent(GROQ_API_KEY="gsk_test")
    agent.groq_client = FakeClient(["```json\n" + GOOD + "\n```"])
    email = {"id": "x", "from": "a", "subject": "s", "date": "", "body": "b", "account_email": ""}
    result = agent.analyze_email(email, retries=1)
    assert result["category"] == "lead" and result["email_id"] == "x"


def test_analyze_email_falls_back_after_bad_json(load_agent, monkeypatch):
    agent = load_agent(GROQ_API_KEY="gsk_test")
    agent.groq_client = FakeClient(["nope", "nope"])
    monkeypatch.setattr(agent.time, "sleep", lambda s: None)
    email = {"id": "x", "from": "a", "subject": "s", "date": "", "body": "b", "account_email": ""}
    result = agent.analyze_email(email, retries=2)
    assert result["confidence"] == 0.0 and result["category"] == "other"


def test_database_round_trip(load_agent):
    agent = load_agent()
    agent.init_db()
    email = {"id": "a:1", "from": "x@example.com", "to": "me@example.com", "subject": "Hi",
             "date": "", "body": "body", "message_id": "<1>", "references": "", "thread_key": "hi"}
    analysis = {"category": "lead", "priority": "high", "sentiment": "neutral",
                "action_required": True, "summary": "s", "key_info": "", "draft_reply": "d", "confidence": 0.5}
    assert agent.save_to_db(email, analysis)
    assert agent.update_db_status("a:1", "sent")
    # In real mode the stats come from the database.
    real = load_agent(GMAIL_ADDRESS="me@gmail.com", GMAIL_APP_PASS="abcd efgh ijkl mnop")
    real.init_db()
    real.save_to_db(email, analysis)
    real.update_db_status("a:1", "sent")
    assert real.get_db_stats()["sent"] == 1
    assert real.load_all_from_db()[0]["status"] == "sent"


@pytest.mark.parametrize("category", ["lead", "client", "support", "newsletter", "spam", "other"])
def test_sample_inbox_is_valid(category):
    from sample_inbox import SAMPLE_EMAILS
    assert any(e["analysis"]["category"] == category for e in SAMPLE_EMAILS)
    for e in SAMPLE_EMAILS:
        assert e["from"].split("@")[-1].rstrip(">").endswith(".example")
        assert e["analysis"]["priority"] in {"high", "medium", "low"}
