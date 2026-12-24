"""Strict domain models shared by the interview application."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from typing import Annotated
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints

NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, validate_assignment=True)


class Track(StrEnum):
    UPSC = "UPSC"
    SSB = "Army / Air Force / Navy SSB"
    BANKING = "Banking"
    CORPORATE = "Corporate"
    LEGAL = "Legal"


class PersonaId(StrEnum):
    BALANCED = "Balanced Panel"
    CHALLENGE = "Challenge Board"
    SUPPORTIVE = "Supportive Mentor"


class SessionStatus(StrEnum):
    CREATED = "created"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PersonaProfile(StrictModel):
    id: PersonaId
    title: NonEmptyText
    style: NonEmptyText
    members: list[NonEmptyText] = Field(min_length=1)
    prompt: NonEmptyText


class SourceReference(StrictModel):
    title: NonEmptyText
    url: HttpUrl
    snippet: str = Field(default="", max_length=2000)
    published_at: str | None = None


class InterviewQuestion(StrictModel):
    track: Track
    prompt: NonEmptyText
    competency: NonEmptyText
    domain_keywords: list[NonEmptyText] = Field(min_length=1)
    follow_up: NonEmptyText


class Evaluation(StrictModel):
    competency: int = Field(ge=0, le=100)
    domain_accuracy: int = Field(ge=0, le=100)
    composure: int = Field(ge=0, le=100)
    grounding_precision: int = Field(ge=0, le=100)
    overall: int = Field(ge=0, le=100)
    feedback: NonEmptyText
    assessed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatTurn(StrictModel):
    question: InterviewQuestion
    answer: NonEmptyText
    evaluation: Evaluation
    sources: list[SourceReference] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class InterviewSession(StrictModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    track: Track
    persona: PersonaId
    status: SessionStatus = SessionStatus.CREATED
    fee_inr: int = Field(default=2000, ge=0)
    turns: list[ChatTurn] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None

    def transition(self, status: SessionStatus) -> None:
        allowed = {
            SessionStatus.CREATED: {SessionStatus.ACTIVE, SessionStatus.CANCELLED},
            SessionStatus.ACTIVE: {SessionStatus.COMPLETED, SessionStatus.CANCELLED},
            SessionStatus.COMPLETED: set(),
            SessionStatus.CANCELLED: set(),
        }
        if status not in allowed[self.status]:
            raise ValueError(f"Invalid session transition: {self.status} -> {status}")
        self.status = status
        if status == SessionStatus.COMPLETED:
            self.completed_at = datetime.now(timezone.utc)


class LedgerEvent(StrictModel):
    session_id: NonEmptyText
    event: NonEmptyText
    amount_inr: int = Field(default=0, ge=0)
    status: SessionStatus
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SearchResult(StrictModel):
    query: NonEmptyText
    provider: NonEmptyText
    sources: list[SourceReference]
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
