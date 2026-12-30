"""Follow-up engine. It creates drafts and tasks; it never sends anything."""
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config, llm
from .db import Author, AutomationJob, Conversation, EngagementEvent, OutreachMessage, now
from .deps import log, profile
from .integrations import notify_n8n


def _job(db: Session, key: str, kind: str) -> AutomationJob | None:
    """None if this work already succeeded or failed three times."""
    job = db.scalar(select(AutomationJob).where(AutomationJob.key == key))
    if job and (job.status == "done" or job.attempts >= 3):
        return None
    if not job:
        job = AutomationJob(key=key, kind=kind, status="pending", attempts=0)
        db.add(job)
    job.attempts += 1
    return job


def run(db: Session, days: int | None = None) -> dict:
    days = config.FOLLOW_UP_DAYS if days is None else days
    cutoff = now().replace(tzinfo=None) - timedelta(days=days)
    result = {"follow_ups": 0, "reply_tasks": 0, "failed": 0}
    overdue = db.execute(
        select(Author, EngagementEvent)
        .join(EngagementEvent, EngagementEvent.author_id == Author.id)
        .where(Author.stage == "contacted", EngagementEvent.kind == "sent",
               EngagementEvent.created_at <= cutoff)).all()
    for author, event in overdue:
        job = _job(db, f"follow_up:{event.id}", "follow_up")
        if not job:
            continue
        try:
            message, simulated = llm.draft(profile(author), "follow_up", author.language)
            db.add(OutreachMessage(author_id=author.id, objective="follow_up",
                                   language=author.language, simulated=simulated,
                                   **message.model_dump()))
            log(db, author.id, "follow_up_drafted")
            job.status, job.detail = "done", f"author {author.id}"
            result["follow_ups"] += 1
        except Exception as exc:
            job.status, job.detail = "failed", type(exc).__name__
            result["failed"] += 1
        db.commit()
    for conv in db.scalars(select(Conversation).where(Conversation.status == "needs_human")).all():
        job = _job(db, f"reply:{conv.id}", "reply_task")
        if job:
            job.status, job.detail = "done", f"Reply to {conv.external_user}"
            result["reply_tasks"] += 1
            db.commit()
            notify_n8n("unanswered_enquiry", {"conversation_id": conv.id})
    return result
