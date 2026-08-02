from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import ChatMessage, ChatSession, get_db
from app.engine_manager import hybrid_engine
from app.logger import get_logger
from app.schemas import ChatRequest, ChatResponse, SessionHistory

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])
logger = get_logger(__name__)


def _get_or_create_session(db: Session, session_id: str | None) -> ChatSession:
    if session_id:
        session = db.get(ChatSession, session_id)
        if session:
            return session
    session = ChatSession()
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.post("", response_model=ChatResponse)
def send_message(payload: ChatRequest, db: Session = Depends(get_db)):
    session = _get_or_create_session(db, payload.session_id)

    user_msg = ChatMessage(session_id=session.id, role="user", text=payload.message)
    db.add(user_msg)

    result = hybrid_engine.respond(payload.message)

    bot_msg = ChatMessage(
        session_id=session.id,
        role="bot",
        text=result.reply,
        engine=result.engine,
        confidence=result.confidence,
    )
    db.add(bot_msg)
    db.commit()

    logger.info(
        "session=%s engine=%s confidence=%s message=%r",
        session.id, result.engine, result.confidence, payload.message,
    )

    return ChatResponse(
        session_id=session.id,
        reply=result.reply,
        engine=result.engine,
        confidence=result.confidence,
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/history/{session_id}", response_model=SessionHistory)
def get_history(session_id: str, db: Session = Depends(get_db)):
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = session.messages[-settings.MAX_HISTORY_MESSAGES:]
    return SessionHistory(session_id=session.id, messages=messages)


@router.delete("/history/{session_id}", status_code=204)
def delete_history(session_id: str, db: Session = Depends(get_db)):
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(session)
    db.commit()
