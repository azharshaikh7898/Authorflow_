import secrets

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import config, llm
from .db import (ActivityLog, Author, AuthorResearch, AuthorScore, Base,
                 OutreachMessage, SessionLocal, engine)
from .schemas import AuthorIn, Decision, DraftEdit, DraftRequest, StageChange
from .workflow import build

Base.metadata.create_all(engine)


def require_key(x_api_key: str = Header(default="")):
    if not config.API_KEY or not secrets.compare_digest(x_api_key.encode(), config.API_KEY.encode()):
        raise HTTPException(401, "Invalid or missing API key")


def get_db():
    with SessionLocal() as session:
        yield session


app = FastAPI(title="AuthorFlow AI")
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS,
                   allow_methods=["*"], allow_headers=["*"])
api = {"dependencies": [Depends(require_key)]}


def row(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def fetch(db: Session, model, key: int):
    obj = db.get(model, key)
    if not obj:
        raise HTTPException(404, "Not found")
    return obj


def log(db, author_id, action, detail=""):
    db.add(ActivityLog(author_id=author_id, action=action, detail=detail))


def profile(a: Author) -> dict:
    keys = ["full_name", "country", "language", "genre", "bio", "profile_url", "work_url"]
    return {k: getattr(a, k) for k in keys}


@app.get("/health")
def health():
    return {"status": "ok", "demo_mode": not config.ANTHROPIC_API_KEY}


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


@app.get("/analytics", **api)
def analytics(db: Session = Depends(get_db)):
    def count(model, *where):
        return db.scalar(select(func.count()).select_from(model).where(*where))

    def grouped(column):
        return dict(db.execute(select(column, func.count()).group_by(column)).all())

    total = count(Author)
    onboarded = count(Author, Author.stage == "onboarded")
    return {
        "authors": total,
        "researched": db.scalar(select(func.count(func.distinct(AuthorResearch.author_id)))),
        "drafts": count(OutreachMessage),
        "approved": count(OutreachMessage, OutreachMessage.status == "approved"),
        "onboarded": onboarded,
        "conversion_rate": round(onboarded / total * 100, 1) if total else 0,
        "by_stage": grouped(Author.stage),
        "by_country": grouped(Author.country),
    }
