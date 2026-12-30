from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import automation, config
from ..db import AutomationJob
from ..deps import get_db, row

router = APIRouter(prefix="/automations", tags=["automations"])


@router.post("/run")
def run_now(days: int | None = Query(default=None, ge=0, le=90), db: Session = Depends(get_db)):
    """Runs without a Celery worker, which free hosting does not provide."""
    return automation.run(db, days)


@router.get("/jobs")
def jobs(db: Session = Depends(get_db)):
    stmt = select(AutomationJob).order_by(AutomationJob.id.desc()).limit(100)
    return {"follow_up_days": config.FOLLOW_UP_DAYS, "jobs": [row(j) for j in db.scalars(stmt)]}
