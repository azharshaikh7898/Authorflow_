from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import Author, EngagementEvent, OutreachMessage
from ..deps import fetch, get_db, log, row
from ..integrations import notify_n8n, send_email

router = APIRouter(tags=["outreach"])


class SendIn(BaseModel):
    to_email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)


class ResponseIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


@router.post("/drafts/{draft_id}/send")
def send(draft_id: int, data: SendIn, db: Session = Depends(get_db)):
    item = fetch(db, OutreachMessage, draft_id)
    if item.status != "approved":
        raise HTTPException(409, "Only approved drafts can be sent")
    author = fetch(db, Author, item.author_id)
    event = EngagementEvent(author_id=author.id, kind="sent", ref=f"draft:{item.id}")
    db.add(event)
    try:
        db.flush()  # the unique constraint blocks a second send
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This draft was already sent")
    # A demo author is fictional, so never email a real address for one.
    try:
        mode = "mock" if author.is_demo else send_email(data.to_email, item.subject, item.body)
    except Exception:
        db.rollback()
        raise HTTPException(502, "Email server rejected the message")
    event.detail = mode
    if author.stage in ("discovered", "researching", "qualified", "outreach_drafted"):
        author.stage = "contacted"
    log(db, author.id, "outreach_sent", mode)
    db.commit()
    notify_n8n("outreach_sent", {"author_id": author.id})
    return {"mode": mode, "draft": row(item)}


@router.post("/authors/{author_id}/response")
def record_response(author_id: int, data: ResponseIn, db: Session = Depends(get_db)):
    author = fetch(db, Author, author_id)
    db.add(EngagementEvent(author_id=author.id, kind="response", detail=data.text))
    if author.stage not in ("interested", "onboarded"):
        author.stage = "responded"
    log(db, author.id, "response_received")
    db.commit()
    notify_n8n("response_received", {"author_id": author.id})
    return row(author)
