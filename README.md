# AuthorFlow AI

A full-stack app that helps a content platform find writers, research and score them, draft outreach in four languages and track follow-ups, with a person approving every message.

**Live demo:** https://authorflow-eight.vercel.app (the free server can take about a minute to wake up). The demo is read-only; run it locally to try adding, approving and sending.

## The problem
Finding and contacting writers is slow, manual work: collecting profiles, judging fit, writing messages and remembering who to follow up. AuthorFlow AI puts that workflow in one place while keeping people in control of what gets sent.

## Features
- Add, search and filter authors; CSV import and export
- LangGraph workflow: research, score, then draft outreach for qualified authors
- Explainable 0-100 lead score with a reason for every category
- Drafts in English, French, German and Spanish with edit, approve and reject
- CRM-style pipeline with a reason recorded for each stage change
- Community inbox with FAQ replies and handoff to a human
- Follow-up automation that creates drafts and tasks without sending them
- Analytics with filters, funnel, country distribution and engagement trend
- Admin and read-only viewer API keys

## Architecture
```mermaid
flowchart LR
  UI[Next.js dashboard] --> API[FastAPI]
  API --> DB[(PostgreSQL or SQLite)]
  API --> G[LangGraph workflow]
  G --> R[Research] --> S[Scoring]
  S -->|60 or more| D[Outreach draft] --> H[Human approval]
  S -->|below 60| X[Stop]
  W[Celery worker] --> DB
  W --> Redis[(Redis)]
  Bot[Discord bot] --> API
```
## Discord community bot
A Discord bot answers common questions from an approved FAQ list and passes sensitive ones, such as refunds, to a person. Conversations appear on the Community page. I tested it on my own Discord server; it runs locally and is not part of the hosted demo.

![Discord bot replying](docs/screenshots/discord-bot.png)
## Tech stack
| Area | Tools |
|---|---|
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS, Recharts, Lucide |
| Backend | Python, FastAPI, Pydantic, SQLAlchemy, Alembic |
| AI | LangGraph, Groq or another OpenAI-compatible API, Claude API (all optional) |
| Data and jobs | PostgreSQL, SQLite, Redis, Celery |
| Testing and deploy | pytest, Vitest, Docker, Render, Neon, Vercel |

## Design decisions
- **Rule-based scoring.** Weights: genre 30, content quality 25, publishing activity 20, market and language 15, completeness 10. Every point can be explained. It is a triage aid, not a measure of writing quality.
- **Human approval.** Only approved drafts can be sent, each only once. Editing a draft removes its approval.
- **Demo mode.** Without an API key the app uses templates and labels the output as simulated, so it runs at no cost.
- **No scraping.** Data comes from manual entry, CSV or the API.

## Run locally
Needs Python 3.12+ and Node 20.9+.

```bash
git clone https://github.com/azharshaikh7898/Authorflow_.git
cd Authorflow_/backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # set API_KEY
set -a; source .env; set +a
python -m app.seed                # 32 fictional authors
uvicorn app.main:app --reload
```

In a second terminal:

```bash
cd Authorflow_/frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000 and enter your API key in Settings. API documentation is at http://localhost:8000/docs.

## Environment variables
| Name | Purpose |
|---|---|
| `DATABASE_URL` | Database connection (SQLite by default) |
| `API_KEY` | Admin key, required |
| `CORS_ORIGINS` | Allowed frontend addresses |
| `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` | Optional, AI output from Groq or a compatible provider |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | Optional, AI output from Claude (used if `LLM_API_KEY` is empty) |
| `NEXT_PUBLIC_DEMO_KEY` | Frontend, optional: public read-only viewer key for a live demo |
| `NEXT_PUBLIC_API_URL` | Frontend: backend address |

Follow-up, rate limit, Redis, SMTP, n8n and Discord settings are listed in `backend/.env.example`.

## Database, Docker and integrations
- Migrations, on an empty database: `alembic upgrade head`
- Docker (API, worker, PostgreSQL, Redis): `docker compose up --build` from `backend`
- Discord bot: `pip install -r requirements-discord.txt`, then `python discord_bot.py`

## Tests
```bash
cd backend && python -m pytest -q
cd frontend && npm test
```

## Demo walkthrough
1. **Discover Authors:** add an author with a biography and a published work link.
2. **AI Research:** run research and read the score breakdown.
3. **Outreach Studio:** edit and approve the draft, then send it (mock).
4. **Author profile:** record a response.
5. **Pipeline and Analytics:** move the author to Interested and see the numbers change.

## Deployment
Backend on Render (Docker, root `backend`), database on Neon, frontend on Vercel (root `frontend`). Set `CORS_ORIGINS` on Render to the Vercel address.

## Known limitations
- Live AI output (Groq or Claude), email sending, n8n, the Discord bot, the Celery worker and Docker Compose have not been tested end to end
- AI output is not fact-checked and needs human review
- No public data source adapters
- Message classification uses keywords, mostly English
- Human replies are recorded but not posted to Discord
- Rate limiting is per server process
- Free hosting has no background worker; run follow-ups from the Automations page

All demo authors are fictional. Seeded results are simulated.
