# AuthorFlow AI 

Helps content platforms research, score and contact writers, with human approval.

```mermaid
flowchart LR
  A[Author] --> R[Research agent] --> S[Scoring] -->|score >= 60| O[Outreach draft] --> H[Human approval]
  S -->|below 60| X[Stop]
```

## Run on Ubuntu
    sudo apt update && sudo apt install -y python3 python3-venv python3-pip git unzip
    unzip authorflow.zip && cd authorflow/backend
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env        # edit API_KEY
    set -a; source .env; set +a
    python -m pytest -q
    python -m app.seed
    uvicorn app.main:app --reload

Open http://localhost:8000/docs for the API documentation.

## Demo walkthrough
In a second terminal, from `backend`:

    set -a; source .env; set +a
    curl -H "X-API-Key: $API_KEY" localhost:8000/authors
    curl -X POST -H "X-API-Key: $API_KEY" localhost:8000/authors/2/run
    curl -H "X-API-Key: $API_KEY" localhost:8000/drafts
    curl -X POST -H "X-API-Key: $API_KEY" -H "Content-Type: application/json" \
         -d '{"approve": true}' localhost:8000/drafts/1/decision
    curl -H "X-API-Key: $API_KEY" localhost:8000/analytics

## Deploy free (Render + Neon)
1. Push to GitHub:

        cd ..   # the authorflow folder
        git init && git add . && git commit -m "Phase 1 backend"
        git branch -M main
        git remote add origin https://github.com/YOUR_USER/authorflow.git
        git push -u origin main

2. Create a free Postgres database at neon.tech and copy its connection string.
3. On render.com: New > Web Service > your repo. Root Directory `backend`, Language `Docker`, Instance `Free`.
4. Environment variables: `DATABASE_URL` (from Neon), `API_KEY` (long random value,
   e.g. `openssl rand -hex 24`), and `CORS_ORIGINS`.
5. Deploy, then open `https://YOUR-APP.onrender.com/docs`.

Leave `ANTHROPIC_API_KEY` unset on a public demo so visitors cannot spend your credit.

## More features
- CSV: `POST /authors/import`, `GET /authors/export.csv`
- Sending: `POST /drafts/{id}/send` (approved drafts only, once; mock unless SMTP is set; demo authors are always mock)
- Community: `POST /community/messages`
- Follow-ups: `POST /automations/run?days=0`, or `celery -A app.worker worker --beat`
- Users: `POST /users` returns a key once. Give recruiters a `viewer` key (read-only).
- Docker: `docker compose up --build`
- Discord: `pip install -r requirements-discord.txt`, then `python discord_bot.py`

## Dashboard
    cd frontend
    npm install
    cp .env.example .env.local
    npm run dev          # http://localhost:3000, then add your API key in Settings
    npm test

Deploy the frontend on Vercel: import the repo, set Root Directory to `frontend`,
set `NEXT_PUBLIC_API_URL` to your Render URL, then add the Vercel URL to
`CORS_ORIGINS` on Render (no trailing slash).

## Migrations
    DATABASE_URL=sqlite:///./fresh.db alembic revision --autogenerate -m "initial"
    DATABASE_URL=sqlite:///./fresh.db alembic upgrade head

## Known limitations
Frontend uses hand-written shadcn-style components, not the shadcn CLI. No OpenAI provider or public-source adapters yet. Community classification
is keyword-based (mostly English), not AI. Human replies are recorded, not posted to Discord.
Rate limiting is per process. Free hosting has no Celery worker. Demo authors are fictional.
