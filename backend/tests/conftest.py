import os

# Force an isolated test setup, even if your shell has loaded .env.
os.environ.update(DATABASE_URL="sqlite:///./test.db", API_KEY="test-key", ANTHROPIC_API_KEY="", LLM_API_KEY="",
                  SMTP_HOST="", N8N_WEBHOOK_URL="", SCORING_WEIGHTS="",
                  RATE_LIMIT_PER_MINUTE="10000")
