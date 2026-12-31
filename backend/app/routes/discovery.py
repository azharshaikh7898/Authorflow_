import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import sources
from ..db import Author
from ..deps import get_db, log
from ..schemas import AuthorIn

router = APIRouter(prefix="/discovery", tags=["discovery"])
logger = logging.getLogger("authorflow.discovery")


class Search(BaseModel):
    country: Literal["France", "Germany", "Mexico", "India"]
    limit: int = Field(default=10, ge=1, le=25)


@router.post("/wikidata")
def from_wikidata(data: Search, db: Session = Depends(get_db)):
    try:
        found = sources.search_wikidata(data.country, data.limit)
    except Exception as exc:
        logger.warning("Wikidata search failed: %r", exc)
        raise HTTPException(502, "Wikidata search failed. Try again in a minute.")
    seen = set(db.scalars(select(Author.profile_url)))
    created = 0
    for item in found:
        author = AuthorIn(**item).model_dump(mode="json")
        if author["profile_url"] in seen:
            continue
        seen.add(author["profile_url"])
        new = Author(**author)
        db.add(new)
        db.flush()
        log(db, new.id, "discovered", "wikidata")
        created += 1
    db.commit()
    return {"found": len(found), "created": created}
