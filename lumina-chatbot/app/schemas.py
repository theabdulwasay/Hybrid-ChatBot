"""Pydantic schemas for request validation and response serialization."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="User's message")
    session_id: str | None = Field(None, description="Existing session id; omit to start a new one")


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    engine: str
    confidence: float | None = None
    timestamp: datetime


class MessageOut(BaseModel):
    role: str
    text: str
    engine: str | None = None
    confidence: float | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SessionHistory(BaseModel):
    session_id: str
    messages: list[MessageOut]


class KnowledgeCreate(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)
    answer: str = Field(..., min_length=1, max_length=4000)
    category: str | None = "general"


class KnowledgeUpdate(BaseModel):
    question: str | None = Field(None, min_length=1, max_length=500)
    answer: str | None = Field(None, min_length=1, max_length=4000)
    category: str | None = None


class KnowledgeOut(BaseModel):
    id: int
    question: str
    answer: str
    category: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class HealthOut(BaseModel):
    status: str
    version: str
    environment: str
    knowledge_base_size: int
