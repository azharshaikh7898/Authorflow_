import csv
import io

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import (ActivityLog, Author, AuthorResearch, AuthorScore, EngagementEvent,
                  OutreachMessage)
from ..deps import fetch, get_db, log, row
from ..rules import parse_csv, safe_cell
from ..schemas import AuthorIn

router = APIRouter(tags=["authors"])
FIELDS = list(AuthorIn.model_fields)


class CsvIn(BaseModel):
    content: str = Field(max_length=500_000)


@router.post("/authors/import")
def import_csv(data: CsvIn, db: Session = Depends(get_db)):
    created, skipped, errors = 0, 0, []
    seen = {(a.full_name.lower(), a.country.lower()) for a in db.scalars(select(Author))}
    for line, item in parse_csv(data.content):
        try:
            item.setdefault("source", "csv")
            author = AuthorIn(**{k: v for k, v in item.items() if k in FIELDS})
        except ValidationError as exc:
            errors.append({"line": line, "fields": [str(e["loc"][0]) for e in exc.errors()]})
            continue
        key = (author.full_name.lower(), author.country.lower())
        if key in seen:
            skipped += 1
            continue
        seen.add(key)
        new = Author(**author.model_dump(mode="json"))
        db.add(new)
        db.flush()
        log(db, new.id, "discovered", "csv import")
        created += 1
    db.commit()
    return {"created": created, "duplicates": skipped, "errors": errors}


@router.get("/authors/export.csv")
def export_csv(db: Session = Depends(get_db)):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(FIELDS + ["stage"])
    for author in db.scalars(select(Author).order_by(Author.id)):
        writer.writerow([safe_cell(getattr(author, f)) for f in FIELDS + ["stage"]])
    return Response(out.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=authors.csv"})


@router.get("/authors/{author_id}")
def detail(author_id: int, db: Session = Depends(get_db)):
    author = fetch(db, Author, author_id)

    def related(model):
        stmt = select(model).where(model.author_id == author_id).order_by(model.id.desc())
        return [row(x) for x in db.scalars(stmt)]

    return {"author": row(author), "research": related(AuthorResearch),
            "scores": related(AuthorScore), "drafts": related(OutreachMessage),
            "events": related(EngagementEvent), "activity": related(ActivityLog)}
