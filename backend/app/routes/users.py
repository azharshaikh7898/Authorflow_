import secrets
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import User
from ..deps import get_db, hash_key, require_key

router = APIRouter(tags=["users"])


class UserIn(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)
    role: Literal["admin", "viewer"] = "viewer"


@router.post("/users", status_code=201)
def create_user(data: UserIn, db: Session = Depends(get_db), role: str = Depends(require_key)):
    key = secrets.token_urlsafe(32)
    db.add(User(email=data.email, role=data.role, key_hash=hash_key(key)))
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "User already exists")
    return {"email": data.email, "role": data.role, "api_key": key, "note": "Shown once"}
