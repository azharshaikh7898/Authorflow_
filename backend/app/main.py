from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config, llm
from .deps import fetch, get_db, log, profile, require_key, row
from .routes import analytics, authors, automations, community, discovery, outreach, users
from .db import (ActivityLog, Author, AuthorResearch, AuthorScore, Base,
                 OutreachMessage, SessionLocal, engine)
from .schemas import AuthorIn, Decision, DraftEdit, DraftRequest, StageChange
from .workflow import build

Base.metadata.create_all(engine)


app = FastAPI(title="AuthorFlow AI")
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS,
                   allow_methods=["*"], allow_headers=["*"])
api = {"dependencies": [Depends(require_key)]}


@app.get("/health")
def health():
    return {"status": "ok", "demo_mode": not llm.ai_enabled()}


@app.post("/authors", status_code=201, **api)
def create_author(data: AuthorIn, db: Session = Depends(get_db)):
    author = Author(**data.model_dump(mode="json"))
    db.add(author)
    db.flush()
    log(db, author.id, "discovered")
    db.commit()
    return row(author)


@app.get("/authors", **api)
def list_authors(country: str | None = None, language: str | None = None,
                 genre: str | None = None, stage: str | None = None, q: str | None = None,
                 db: Session = Depends(get_db)):
    stmt = select(Author).order_by(Author.id)
    for column, value in ((Author.country, country), (Author.language, language),
                          (Author.genre, genre), (Author.stage, stage)):
        if value:
            stmt = stmt.where(column == value)
    if q:
        stmt = stmt.where(Author.full_name.ilike(f"%{q}%"))
    return [row(a) for a in db.scalars(stmt)]


@app.post("/authors/{author_id}/run", **api)
def run_workflow(author_id: int, db: Session = Depends(get_db)):
    author = fetch(db, Author, author_id)
    if author.stage not in ("discovered", "researching", "qualified"):
        raise HTTPException(409, "Workflow already ran past this stage")
    try:
        result = build().invoke({"author": profile(author)})
    except Exception:
        raise HTTPException(502, "AI workflow failed; nothing was saved")
    sim = result["simulated"]
    db.add(AuthorResearch(author_id=author.id, report=result["research"], simulated=sim))
    db.add(AuthorScore(author_id=author.id, total=result["score"]["total"], detail=result["score"]))
    if "draft" in result:
        db.add(OutreachMessage(author_id=author.id, objective="invitation",
                               language=author.language, simulated=sim, **result["draft"]))
        author.stage = "outreach_drafted"
    log(db, author.id, "workflow_run", f"score={result['score']['total']}")
    db.commit()
    return result


@app.post("/authors/{author_id}/drafts", status_code=201, **api)
def create_draft(author_id: int, req: DraftRequest, db: Session = Depends(get_db)):
    author = fetch(db, Author, author_id)
    language = req.language or author.language
    try:
        message, sim = llm.draft(profile(author), req.objective, language)
    except Exception:
        raise HTTPException(502, "Draft generation failed")
    item = OutreachMessage(author_id=author.id, objective=req.objective, language=language,
                           simulated=sim, **message.model_dump())
    db.add(item)
    log(db, author.id, "draft_created", req.objective)
    db.commit()
    return row(item)


@app.get("/drafts", **api)
def list_drafts(db: Session = Depends(get_db)):
    return [row(m) for m in db.scalars(select(OutreachMessage).order_by(OutreachMessage.id))]


@app.put("/drafts/{draft_id}", **api)
def edit_draft(draft_id: int, edit: DraftEdit, db: Session = Depends(get_db)):
    item = fetch(db, OutreachMessage, draft_id)
    item.subject, item.body = edit.subject, edit.body
    item.status = "draft"  # edited text needs fresh approval
    log(db, item.author_id, "draft_edited")
    db.commit()
    return row(item)


@app.post("/drafts/{draft_id}/decision", **api)
def decide(draft_id: int, decision: Decision, db: Session = Depends(get_db)):
    item = fetch(db, OutreachMessage, draft_id)
    item.status = "approved" if decision.approve else "rejected"
    log(db, item.author_id, f"draft_{item.status}")
    db.commit()
    return row(item)


@app.patch("/authors/{author_id}/stage", **api)
def change_stage(author_id: int, change: StageChange, db: Session = Depends(get_db)):
    author = fetch(db, Author, author_id)
    author.stage = change.stage
    log(db, author.id, f"stage:{change.stage}", change.reason)
    db.commit()
    return row(author)


for module in (authors, outreach, community, automations, analytics, users, discovery):
    app.include_router(module.router, **api)
