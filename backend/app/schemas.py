from typing import Literal
from pydantic import BaseModel, Field, HttpUrl

Language = Literal["en", "fr", "de", "es"]
Objective = Literal["invitation", "introduction", "follow_up", "more_info", "welcome"]
Stage = Literal["discovered", "researching", "qualified", "outreach_drafted",
                "contacted", "responded", "interested", "onboarded", "rejected"]


class AuthorIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    country: str = Field(min_length=2, max_length=60)
    language: Language
    genre: str = Field(min_length=2, max_length=60)
    bio: str = Field(default="", max_length=2000)
    profile_url: HttpUrl | None = None
    work_url: HttpUrl | None = None
    source: str = Field(default="manual", max_length=60)
    notes: str = Field(default="", max_length=2000)


class Research(BaseModel):
    summary: str
    genre_classification: str
    content_niche: str
    relevant_experience: str
    potential_fit: str
    missing_information: list[str]
    confidence: float = Field(ge=0, le=1)


class Draft(BaseModel):
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=4000)
    reasoning: str


class StageChange(BaseModel):
    stage: Stage
    reason: str = Field(min_length=3, max_length=500)


class DraftRequest(BaseModel):
    objective: Objective
    language: Language | None = None


class DraftEdit(BaseModel):
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=4000)


class Decision(BaseModel):
    approve: bool
