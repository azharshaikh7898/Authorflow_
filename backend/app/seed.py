"""Insert 32 fictional authors with demo history. Safe to run twice."""
from datetime import timedelta

from sqlalchemy import select

from . import config, llm
from .db import (ActivityLog, Author, AuthorResearch, AuthorScore, Base, Conversation,
                 ConversationMessage, EngagementEvent, OutreachMessage, SessionLocal, engine, now)
from .deps import profile
from .rules import analyse_message
from .scoring import score_author
from .workflow_settings import QUALIFY_AT

MARKETS = [("France", "fr"), ("Germany", "de"), ("Mexico", "es"), ("India", "en")]
GENRES = ["romance", "thriller", "fantasy", "drama", "horror", "mystery", "poetry", "memoir"]
STAGES = ["discovered", "researching", "qualified", "outreach_drafted", "contacted",
          "responded", "interested", "onboarded", "rejected"]
MESSAGES = ["How do I submit my manuscript?", "When will my royalty payment arrive?",
            "I am interested to collaborate", "I cannot reset my password"]


def add_history(db, author, stage, when):
    """Research, score, draft and events that match the author's stage."""
    level = STAGES.index(stage)
    if level < 2:
        return
    report, _ = llm.research(profile(author))
    score = score_author(profile(author))
    db.add(AuthorResearch(author_id=author.id, report=report.model_dump(), simulated=True))
    db.add(AuthorScore(author_id=author.id, total=score["total"], detail=score))
    if level < 3 or score["total"] < QUALIFY_AT or stage == "rejected":
        return
    message, _ = llm.draft(profile(author), "invitation", author.language)
    db.add(OutreachMessage(author_id=author.id, objective="invitation", language=author.language,
                           simulated=True, status="draft" if level == 3 else "approved",
                           **message.model_dump()))
    if level >= 4:
        db.add(EngagementEvent(author_id=author.id, kind="sent", detail="mock",
                               created_at=when + timedelta(days=1)))
    if level >= 5:
        db.add(EngagementEvent(author_id=author.id, kind="response", detail="Demo reply",
                               created_at=when + timedelta(days=3)))


def main():
    # Demo data must never spend API credit.
    keys = config.ANTHROPIC_API_KEY, config.LLM_API_KEY
    config.ANTHROPIC_API_KEY = config.LLM_API_KEY = ""
    try:
        Base.metadata.create_all(engine)
        with SessionLocal() as db:
            if db.scalar(select(Author).where(Author.is_demo).limit(1)):
                print("Demo data already present")
                return
            for i in range(32):
                country, language = MARKETS[i % 4]
                genre = GENRES[(i + i // 4) % 8]
                stage = STAGES[i % 9]
                when = now() - timedelta(days=30 - i % 28)
                author = Author(
                    full_name=f"Demo Author {i + 1:02d}", country=country, language=language,
                    genre=genre, source="demo-seed", is_demo=True, stage=stage, created_at=when,
                    bio=f"Fictional demo profile. Writes {genre} stories. " * (1 + i % 5),
                    work_url=f"https://example.com/work/{i + 1}" if i % 5 else None,
                    profile_url=f"https://example.com/author/{i + 1}")
                db.add(author)
                db.flush()
                db.add(ActivityLog(author_id=author.id, action="discovered", created_at=when))
                add_history(db, author, stage, when)
            for i, text in enumerate(MESSAGES):
                result = analyse_message(text)
                conv = Conversation(external_user=f"demo-user-{i + 1}",
                                    status="needs_human" if result["needs_human"] else "answered")
                db.add(conv)
                db.flush()
                db.add(ConversationMessage(conversation_id=conv.id, direction="in", text=text,
                                           category=result["category"]))
                if not result["needs_human"]:
                    db.add(ConversationMessage(conversation_id=conv.id, direction="out",
                                               text=result["suggested_reply"], category="faq"))
            db.commit()
        print("Seeded 32 fictional authors with demo history")
    finally:
        config.ANTHROPIC_API_KEY, config.LLM_API_KEY = keys


if __name__ == "__main__":
    main()
