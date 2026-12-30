from datetime import datetime, timezone

from sqlalchemy import JSON, CheckConstraint, ForeignKey, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from .config import DATABASE_URL

args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=args, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def now():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(default=now)
    updated_at: Mapped[datetime] = mapped_column(default=now, onupdate=now)


class Author(Base):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    country: Mapped[str] = mapped_column(String(60), index=True)
    language: Mapped[str] = mapped_column(String(2), index=True)
    genre: Mapped[str] = mapped_column(String(60), index=True)
    bio: Mapped[str] = mapped_column(Text, default="")
    profile_url: Mapped[str | None]
    work_url: Mapped[str | None]
    source: Mapped[str] = mapped_column(String(60), default="manual")
    notes: Mapped[str] = mapped_column(Text, default="")
    stage: Mapped[str] = mapped_column(String(30), default="discovered", index=True)
    is_demo: Mapped[bool] = mapped_column(default=False)


class AuthorResearch(Base):
    __tablename__ = "author_research"
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"), index=True)
    report: Mapped[dict] = mapped_column(JSON)
    simulated: Mapped[bool]


class AuthorScore(Base):
    __tablename__ = "author_scores"
    __table_args__ = (CheckConstraint("total BETWEEN 0 AND 100"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"), index=True)
    total: Mapped[int]
    detail: Mapped[dict] = mapped_column(JSON)


class OutreachMessage(Base):
    __tablename__ = "outreach_messages"
    __table_args__ = (CheckConstraint("status IN ('draft','approved','rejected')"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"), index=True)
    objective: Mapped[str] = mapped_column(String(30))
    language: Mapped[str] = mapped_column(String(2))
    subject: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    reasoning: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10), default="draft")
    simulated: Mapped[bool]


class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="CASCADE"), index=True)
    action: Mapped[str] = mapped_column(String(60))
    detail: Mapped[str] = mapped_column(Text, default="")
