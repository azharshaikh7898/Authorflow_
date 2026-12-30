from collections import Counter
from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import (ActivityLog, Author, AuthorResearch, AuthorScore, EngagementEvent,
                  OutreachMessage)
from ..deps import get_db, row
from ..workflow_settings import QUALIFY_AT

router = APIRouter(tags=["analytics"])


@router.get("/analytics")
def analytics(start: date | None = None, end: date | None = None, country: str | None = None,
              language: str | None = None, genre: str | None = None,
              db: Session = Depends(get_db)):
    """Filters select authors by discovery date and attributes; all numbers describe them."""
    stmt = select(Author)
    for column, value in ((Author.country, country), (Author.language, language),
                          (Author.genre, genre)):
        if value:
            stmt = stmt.where(column == value)
    if start:
        stmt = stmt.where(Author.created_at >= datetime.combine(start, time.min))
    if end:
        stmt = stmt.where(Author.created_at < datetime.combine(end + timedelta(days=1), time.min))
    authors = db.scalars(stmt).all()
    ids = {a.id for a in authors}

    def rows(model):
        return [x for x in db.scalars(select(model)) if x.author_id in ids]

    drafts, events = rows(OutreachMessage), rows(EngagementEvent)
    logs = sorted(rows(ActivityLog), key=lambda x: x.id, reverse=True)
    funnel = {
        "discovered": len(authors),
        "researched": len({r.author_id for r in rows(AuthorResearch)}),
        "qualified": len({s.author_id for s in rows(AuthorScore) if s.total >= QUALIFY_AT}),
        "drafted": len({d.author_id for d in drafts}),
        "contacted": len({e.author_id for e in events if e.kind == "sent"}),
        "responded": len({e.author_id for e in events if e.kind == "response"}),
        "interested": sum(a.stage in ("interested", "onboarded") for a in authors),
        "onboarded": sum(a.stage == "onboarded" for a in authors),
    }
    trend = Counter(e.created_at.date().isoformat() for e in events)
    return {
        "authors": len(authors),
        "researched": funnel["researched"],
        "drafts": len(drafts),
        "approved": sum(d.status == "approved" for d in drafts),
        "responses": sum(e.kind == "response" for e in events),
        "onboarded": funnel["onboarded"],
        "conversion_rate": round(funnel["onboarded"] / len(authors) * 100, 1) if authors else 0,
        "funnel": funnel,
        "by_stage": Counter(a.stage for a in authors),
        "by_country": Counter(a.country for a in authors),
        "engagement_trend": [{"date": d, "events": n} for d, n in sorted(trend.items())],
        "recent_activity": [row(x) for x in logs[:20]],
    }
