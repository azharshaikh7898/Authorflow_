"""celery -A app.worker worker --beat --loglevel=info"""
from celery import Celery

from . import automation, config
from .db import Base, SessionLocal, engine

celery = Celery("authorflow", broker=config.REDIS_URL)
celery.conf.beat_schedule = {"follow-ups": {"task": "authorflow.follow_ups", "schedule": 3600.0}}


@celery.task(name="authorflow.follow_ups", autoretry_for=(Exception,),
             retry_backoff=True, max_retries=3)
def follow_ups():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        return automation.run(db)
