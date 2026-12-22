# 📧 AI Email Automation Agent

[![Live Demo](https://img.shields.io/badge/demo-live-brightgreen?style=flat-square)](https://ayush-email-agent.streamlit.app)
[![CI](https://img.shields.io/github/actions/workflow/status/ayush-s-tomar/Email-agent/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/ayush-s-tomar/Email-agent/actions)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-FF4B4B?style=flat-square)](https://streamlit.io)
[![Groq](https://img.shields.io/badge/LLM-Groq%20GPT--OSS%20120B-orange?style=flat-square)](https://console.groq.com)

An AI agent that reads your Gmail inbox, classifies each email, drafts a reply with GPT-OSS 120B on Groq, and lets you review and approve everything from a live dashboard — no Google Cloud project, no OAuth screen, just a Gmail App Password and a free Groq API key.

**🔗 Live demo:** [ayush-email-agent.streamlit.app](https://ayush-email-agent.streamlit.app)

**TL;DR**
- 📬 **No OAuth setup required** — IMAP + a Gmail App Password instead of a Google Cloud project and consent screen, so anyone can replicate it from this README in minutes, not hours.
- 🔁 **Migrated architectures for a real reason, documented, not hidden** — moved off FastAPI + React + Render after Render's free tier started sleeping monthly and breaking the live demo; now a single-file Streamlit app that simply wakes on the next visit if it has been idle. Design reasoning is in [Design decisions](#-design-decisions).
- 🧪 **Safe public demo** — the hosted app runs on a fictional sample inbox and never touches a real mailbox or sends mail. Connecting a real inbox requires a password (see [Security notes](#-security-notes)).
- 🛠️ **Built for my own use** — for my own recruiter and client outreach — not a throwaway demo project.
- 🧠 **Model is configurable** — set `GROQ_MODEL` (default `openai/gpt-oss-120b`), so the next model retirement is a config change, not a code change.

---

## 📚 Contents

[Demo](#-demo) · [What It Does](#-what-it-does) · [Tech Stack](#️-tech-stack) · [Quick Start](#-quick-start-local) · [Deploy Your Own](#️-deploy-your-own-streamlit-community-cloud-free) · [How It Works](#-how-it-works) · [Security](#-security-notes) · [CI/CD](#-cicd) · [Design Decisions](#-design-decisions) · [Known Limitations](#-known-limitations) · [Roadmap](#-roadmap)

---

## 🎬 Demo

![Email Agent dashboard triaging an inbox with AI-drafted replies](docs/email_agent_demo.gif)

<details>
<summary><b>📷 Screenshot + 🎥 full video walkthrough</b></summary>
<br/>

![Email Agent dashboard screenshot showing categorized emails and draft replies](docs/screenshot.png)

<br/>

[![Watch the full demo](docs/screenshot.png)](https://github.com/user-attachments/assets/53d7090d-32b1-4956-84cb-5aa266a7aa19)

*Click the image above to watch the full captioned video ▶*

*(If the GIF doesn't render inline, [download it directly](docs/email_agent_demo.gif) or try the [live app](https://ayush-email-agent.streamlit.app) yourself.)*

</details>

---

## 🚀 What it does

- Reads unread emails from Gmail via IMAP
- Analyzes each one with Groq (GPT-OSS 120B) — category, priority, sentiment, summary, key info
- Drafts a professional reply, signed with your name
- Lets you rewrite the draft's tone (Professional / Friendly / Concise) with one click
- Approve & send, or reject, directly from the dashboard
- Groups related emails into threads
- Tracks cycle health — total runs, error counts, last successful sync
- Built-in analytics tab — category, sentiment, and status breakdowns
- Composes personalized cold outreach emails on demand
- Persists everything to SQLite, so nothing is lost on restart when running locally (on Streamlit Community Cloud the local filesystem is ephemeral — see [Known Limitations](#️-known-limitations))

---

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| AI / LLM | Groq API — `openai/gpt-oss-120b` (free tier), configurable with `GROQ_MODEL` |
| App | Python, Streamlit |
| Email | IMAP (read) + SMTP (send) — no Google Cloud needed |
| Storage | SQLite (WAL mode) |
| Logging | Rotating log files + in-app cycle health strip |

---

## 📁 Project structure

```
Email-agent/
├── streamlit_app.py          # The UI — inbox, analytics, compose
├── backend/
│   ├── agent.py                # Core logic — IMAP fetch, Groq analysis, SQLite, SMTP send, demo mode
│   ├── access.py               # Who may open the dashboard (demo / password / local)
│   ├── sample_inbox.py         # Fictional sample emails for demo mode
│   └── .env.example
├── tests/                      # pytest suite, including headless runs of the Streamlit app
├── .streamlit/
│   └── secrets.toml.example   # Template for Streamlit Cloud secrets
├── .github/workflows/
│   └── ci.yml                 # Lint, syntax check and tests (Python 3.11 and 3.12)
├── requirements.txt            # Runtime deps (also used by Streamlit Cloud)
├── requirements-dev.txt        # Adds pytest and flake8
└── docs/
    ├── screenshot.png
    └── email_agent_demo.gif
```

---

## ⚡ Quick start (local)

**1. Clone the repo**
```bash
git clone https://github.com/ayush-s-tomar/Email-agent.git
cd Email-agent
```

**2. Get your free API keys**

- **Groq API** (free, no credit card) — [console.groq.com](https://console.groq.com) → API Keys → Create key
- **Gmail App Password** (2 min) — [myaccount.google.com/security](https://myaccount.google.com/security) → enable 2-Step Verification → search "App Passwords" → create one named `email-agent` → copy the 16-character password

**3. Configure environment**
```bash
cd backend
cp .env.example .env   # Windows: copy .env.example .env
```
Fill in `.env`:
```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
GMAIL_ADDRESS=you@gmail.com
GMAIL_APP_PASS=abcd efgh ijkl mnop
YOUR_NAME=Your Full Name
YOUR_ROLE=Freelance AI Developer
```

**4. Install dependencies and run**
```bash
cd ..
pip install -r requirements.txt
streamlit run streamlit_app.py
```

**5. Open the dashboard**

Streamlit opens automatically at `http://localhost:8501`. Click **Run Now**.

No Gmail account handy? Leave the Gmail settings out of `.env` and the app starts in **demo mode** with a sample inbox.

**Run the tests**
```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

---

## ☁️ Deploy your own (Streamlit Community Cloud, free)

1. Fork this repo
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Repository: your fork · Branch: `main` · Main file path: `streamlit_app.py`
4. Under **Advanced settings → Secrets**, paste:
   ```toml
   GROQ_API_KEY = "gsk_..."
   ```
   That alone gives a public **demo** with a sample inbox. To connect your own inbox, also add `GMAIL_ADDRESS`, `GMAIL_APP_PASS`, `YOUR_NAME`, `YOUR_ROLE` **and an `APP_PASSWORD`**. Without a password, a deployment with real Gmail credentials refuses to show anything.
5. Deploy

No server to keep alive. Streamlit Community Cloud puts idle apps to sleep after roughly 12 hours without visitors (the threshold has been shortened over time), and the next visit wakes the app up.

---

## 🎯 How it works

```
Gmail inbox (IMAP)
      ↓
  Fetch unread emails
      ↓
  Groq API (GPT-OSS 120B)
  → category, priority, sentiment, summary, draft reply
      ↓
  Store in SQLite + session state
      ↓
  Streamlit dashboard
  → Review · Edit tone · Approve & Send / Reject
      ↓
  Gmail SMTP → reply sent
```

---

## 📊 Email categories

| Category | Description |
|---|---|
| 📈 Lead | Potential job/business opportunity |
| 🤝 Client | Existing client communication |
| 🛠️ Support | Help or technical requests |
| 📰 Newsletter | Newsletters and subscriptions |
| 🚫 Spam | Spam or unwanted email |
| 📬 Other | Everything else |

---

## 🔒 Security notes

- `.env` and `.streamlit/secrets.toml` are never committed to Git (see `.gitignore`)
- The Gmail App Password only grants email access — it cannot log into your full Google account
- **A public deployment never exposes a real inbox without a password.** With no Gmail credentials (or `DEMO_MODE=1`) the app shows fictional sample mail and cannot send; with credentials it requires `APP_PASSWORD` unless it runs on localhost
- All data stays local/session-scoped — nothing leaves your environment except the email content sent to Groq for analysis

---

## 🧪 CI/CD

Every push to `main` runs a GitHub Actions workflow (`.github/workflows/ci.yml`) that:
- Installs dependencies on Python 3.11 and 3.12
- Byte-compiles the Python files to catch syntax errors
- Runs `flake8` for basic linting
- Runs the pytest suite, including headless runs of the Streamlit app

See the [Actions tab](https://github.com/ayush-s-tomar/Email-agent/actions) for build status.

---

## 🧠 Design decisions

**What does it do?**
It's an AI agent that automates email triage. It connects to Gmail via IMAP, sends each unread email to a Groq-hosted model (GPT-OSS 120B) for analysis, gets back structured JSON with category/priority/summary/draft reply, and surfaces everything in a Streamlit dashboard where I can approve replies with one click.

**Why Groq instead of OpenAI?**
Groq has a completely free tier with no credit card required, and their inference speed is significantly faster — ideal for batch-processing emails. An open model of this size is more than sufficient for structured classification tasks, and the model ID is read from `GROQ_MODEL` so it can be swapped without code changes.

**Why IMAP instead of the Gmail API?**
IMAP works with just a Gmail App Password — no Google Cloud project, no OAuth consent screen, no `credentials.json`. Simpler to set up and easier for anyone to replicate from the README.

**Why Streamlit instead of FastAPI + React?**
The original build used FastAPI + React + Render, but Render's free tier sleeps monthly, which broke the live demo. Migrating to a single-file Streamlit app removed the separate backend/frontend split entirely, deploys for free (an idle app just wakes on the next visit), and still exposes the same triage/approve/analytics/compose functionality.

**What is the cold email composer?**
A built-in feature where you enter a recipient's name, company, and target role — the model generates a personalized ~80-word cold email instantly. It's the tool I use for my own recruiter and client outreach.

---

## ⚠️ Known Limitations

- **The hosted demo uses sample data.** It shows a fictional inbox so nobody can reach a real mailbox. The AI analysis is live when a Groq key is set, with a limit of 20 AI calls per visitor session. Demo state is shared between visitors; **Reset demo** clears it.
- **History doesn't persist on the hosted demo.** Streamlit Community Cloud's filesystem is ephemeral, so a SQLite file written at runtime is wiped when the app reboots or redeploys. SQLite persistence works as described when you run locally; for durable history on a hosted deployment, move storage to an external database.
- **No background polling** — new emails are only fetched when you open the app and click **Run Now**; there's no scheduler checking Gmail continuously in the background the way a server-side worker would.
- **No rate limiting on Groq calls** — a high-volume inbox could burn through Groq's free-tier request quota faster than expected, since there's currently no throttling layer between the app and the API.
- **Single-account, single-user by design** — one Gmail account per deployment, no login/accounts system. "Multi-account support" is on the [Roadmap](#-roadmap) below but isn't built yet.

---

## 📌 Roadmap

- [x] Migrate the LLM to `openai/gpt-oss-120b` and read the model ID from an environment variable, so the next Groq retirement is a config change
- [x] Safe public demo mode (sample inbox, nothing sent) and a password for deployments with a real inbox
- [ ] Move storage from local SQLite to an external Postgres (e.g. Supabase) so history survives reboots on the hosted demo
- [x] Deploy to Streamlit Community Cloud
- [x] Cold email composer
- [x] Persistent storage with SQLite
- [x] Email threading (reply-to-reply)
- [x] Tone rewriting (Professional / Friendly / Concise)
- [x] Cycle health tracking + rotating logs
- [ ] Slack/WhatsApp notification on high-priority emails
- [ ] Multi-account support in the Streamlit UI

---

## 📄 License

MIT — see [LICENSE](LICENSE).

## 👤 Author

**Ayush Singh Tomar**
GitHub: [@ayush-s-tomar](https://github.com/ayush-s-tomar)
LinkedIn: [linkedin.com/in/ayushsinghtomar](https://www.linkedin.com/in/ayushsinghtomar)
Portfolio: [ayush-s-tomar.vercel.app](https://ayush-s-tomar.vercel.app)

Built as part of my AI developer portfolio — this is the exact tool I use for managing recruiter and client outreach.
