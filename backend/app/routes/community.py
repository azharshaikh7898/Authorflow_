from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import Conversation, ConversationMessage
from ..deps import fetch, get_db, row
from ..rules import analyse_message

router = APIRouter(prefix="/community", tags=["community"])


class Incoming(BaseModel):
    external_user: str = Field(min_length=1, max_length=100)
    text: str = Field(min_length=1, max_length=4000)
    channel: str = Field(default="mock", pattern="^(mock|discord|reddit|facebook)$")


class Reply(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


@router.post("/messages")
def incoming(data: Incoming, db: Session = Depends(get_db)):
    conv = db.scalar(select(Conversation).where(
        Conversation.external_user == data.external_user, Conversation.channel == data.channel))
    if not conv:
        conv = Conversation(external_user=data.external_user, channel=data.channel)
        db.add(conv)
        db.flush()
    result = analyse_message(data.text)
    db.add(ConversationMessage(conversation_id=conv.id, direction="in", text=data.text,
                               category=result["category"]))
    # An open human handoff stays open until a person replies.
    auto = not result["needs_human"] and conv.status != "needs_human"
    if auto:
        db.add(ConversationMessage(conversation_id=conv.id, direction="out",
                                   text=result["suggested_reply"], category="faq"))
    conv.status = "answered" if auto else "needs_human"
    db.commit()
    return {"conversation_id": conv.id, "auto_replied": auto, **result}


@router.get("/conversations")
def conversations(db: Session = Depends(get_db)):
    return [row(c) for c in db.scalars(select(Conversation).order_by(Conversation.id.desc()))]


@router.get("/conversations/{conversation_id}")
def messages(conversation_id: int, db: Session = Depends(get_db)):
    conv = fetch(db, Conversation, conversation_id)
    stmt = select(ConversationMessage).where(
        ConversationMessage.conversation_id == conv.id).order_by(ConversationMessage.id)
    return {"conversation": row(conv), "messages": [row(m) for m in db.scalars(stmt)]}


@router.post("/conversations/{conversation_id}/reply")
def reply(conversation_id: int, data: Reply, db: Session = Depends(get_db)):
    """Records a human reply. It is not delivered to Discord automatically."""
    conv = fetch(db, Conversation, conversation_id)
    db.add(ConversationMessage(conversation_id=conv.id, direction="out", text=data.text))
    conv.status = "answered"
    db.commit()
    return row(conv)
