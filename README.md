# AuthorFlow AI (Phase 1: backend)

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

## Known limitations (not built yet)
Frontend, Alembic migrations, users and roles, rate limiting, CSV import/export,
Celery/Redis automation, Discord, n8n, email, conversations, Docker Compose.
Nothing is ever sent to authors. Demo authors are fictional.
