"""Fictional sample inbox for demo mode. Every name and address here is made up."""


def _email(n: int, sender: str, subject: str, date: str, body: str) -> dict:
    return {
        "id": f"demo@example.com:{n}",
        "account_email": "demo@example.com",
        "from": sender,
        "to": "demo@example.com",
        "subject": subject,
        "date": date,
        "body": body,
        "message_id": f"<demo-{n}@example.com>",
        "references": "",
        "thread_key": subject.lower().removeprefix("re: ").strip(),
        "_imap_uid": str(n),
    }


def _analysis(category, priority, sentiment, action, summary, key_info, draft, confidence):
    return {
        "category": category, "priority": priority, "sentiment": sentiment,
        "action_required": action, "summary": summary, "key_info": key_info,
        "draft_reply": draft, "confidence": confidence,
    }


SAMPLE_EMAILS = [
    {
        **_email(1, "Priya Nair <priya.nair@brightlabs.example>", "AI Engineer role at BrightLabs",
                 "Mon, 21 Dec 2026 09:12:00 +0000",
                 "Hi, I'm a recruiter at BrightLabs. We are hiring an AI Engineer for a RAG team "
                 "and your portfolio stood out. Are you free for a 20 minute call this Thursday "
                 "or Friday? The role is remote and the range is 18-24 LPA."),
        "analysis": _analysis(
            "lead", "high", "positive", True,
            "A recruiter from BrightLabs invites you to a 20 minute call about a remote AI Engineer role.",
            "Call Thursday or Friday; remote; 18-24 LPA; RAG team",
            "Hi Priya,\n\nThank you for reaching out. I'd be glad to talk about the AI Engineer role. "
            "I'm free on Thursday afternoon or Friday morning. Please send a time that suits you.\n\nBest regards,\nDemo User",
            0.93),
    },
    {
        **_email(2, "Rahul Mehta <rahul@northwind.example>", "Invoice 1042 question",
                 "Mon, 21 Dec 2026 10:40:00 +0000",
                 "Hello, I noticed invoice 1042 lists 40 hours but we agreed on 32. Could you check "
                 "and send a corrected invoice before Friday? Thanks."),
        "analysis": _analysis(
            "client", "high", "neutral", True,
            "An existing client says invoice 1042 shows 40 hours instead of the agreed 32 and wants a corrected one.",
            "Invoice 1042; 40 vs 32 hours; deadline Friday",
            "Hi Rahul,\n\nThanks for flagging this. I'll check the hours against our agreement and "
            "send a corrected invoice before Friday.\n\nBest regards,\nDemo User",
            0.9),
    },
    {
        **_email(3, "Meera Iyer <meera@studio-loop.example>", "Can't log in to the dashboard",
                 "Mon, 21 Dec 2026 11:05:00 +0000",
                 "Hi, since this morning the dashboard says my session has expired every time I "
                 "sign in. I've tried two browsers. Can you help?"),
        "analysis": _analysis(
            "support", "medium", "negative", True,
            "A user cannot sign in to the dashboard: sessions expire immediately in two browsers.",
            "Session expired on every login; tried two browsers",
            "Hi Meera,\n\nSorry about the trouble. Could you tell me roughly when it started and "
            "which browsers you tried? I'll look into it today.\n\nBest regards,\nDemo User",
            0.86),
    },
    {
        **_email(4, "The Weekly Build <news@weeklybuild.example>", "This week in AI tooling",
                 "Sun, 20 Dec 2026 07:00:00 +0000",
                 "Your weekly roundup: five new open-source agents, a benchmark for tool use, "
                 "and a guide to evaluating RAG. Unsubscribe at the bottom."),
        "analysis": _analysis(
            "newsletter", "low", "neutral", False,
            "A weekly newsletter about AI tooling with agent releases and a RAG evaluation guide.",
            "", "", 0.97),
    },
    {
        **_email(5, "Prize Desk <winner@lucky-draw.example>", "You won a free phone!!!",
                 "Sun, 20 Dec 2026 02:14:00 +0000",
                 "Congratulations! Click here and enter your card details to claim your prize "
                 "within 24 hours."),
        "analysis": _analysis(
            "spam", "low", "neutral", False,
            "A prize scam asking for card details.", "Asks for card details; urgency", "", 0.99),
    },
    {
        **_email(6, "Arjun Rao <arjun@collegefriends.example>", "Re: Reunion dinner",
                 "Mon, 21 Dec 2026 18:30:00 +0000",
                 "Are we still on for Saturday 8 pm? Same place as last time unless you want to change it."),
        "analysis": _analysis(
            "other", "low", "positive", True,
            "A friend asks whether Saturday 8 pm dinner is still on at the same place.",
            "Saturday 8 pm; same place",
            "Hi Arjun,\n\nYes, Saturday at 8 pm works. Same place is fine.\n\nCheers,\nDemo User",
            0.88),
    },
]
