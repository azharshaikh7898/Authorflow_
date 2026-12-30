import hashlib
import secrets
import time
from collections import defaultdict, deque

from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config
from .db import ActivityLog, Author, SessionLocal, User

_hits: dict[str, deque] = defaultdict(deque)


def get_db():
    with SessionLocal() as session:
        yield session


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def rate_limit(request: Request):
    """Per-process limit; enough for a single free instance."""
    queue = _hits[request.client.host if request.client else "?"]
    cutoff = time.monotonic() - 60
    while queue and queue[0] < cutoff:
        queue.popleft()
    if len(queue) >= config.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(429, "Too many requests")
    queue.append(time.monotonic())


def require_key(request: Request, x_api_key: str = Header(default=""),
                db: Session = Depends(get_db)) -> str:
    """Env API_KEY is admin; other keys come from the users table. Viewers only read."""
    rate_limit(request)
    role = None
    if config.API_KEY and secrets.compare_digest(x_api_key.encode(), config.API_KEY.encode()):
        role = "admin"
    elif x_api_key:
        role = db.scalar(select(User.role).where(User.key_hash == hash_key(x_api_key)))
    if not role:
        raise HTTPException(401, "Invalid or missing API key")
    if role == "viewer" and request.method != "GET":
        raise HTTPException(403, "Viewer keys are read-only")
    return role


def row(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def fetch(db: Session, model, key: int):
    obj = db.get(model, key)
    if not obj:
        raise HTTPException(404, "Not found")
    return obj


def log(db: Session, author_id: int, action: str, detail: str = ""):
    db.add(ActivityLog(author_id=author_id, action=action, detail=detail))


def profile(a: Author) -> dict:
    keys = ["full_name", "country", "language", "genre", "bio", "profile_url", "work_url"]
    return {k: getattr(a, k) for k in keys}
