from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database import KnowledgeEntry, get_db
from app.schemas import HealthOut

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthOut)
def health(db: Session = Depends(get_db)):
    return HealthOut(
        status="ok",
        version=settings.APP_VERSION,
        environment=settings.ENV,
        knowledge_base_size=db.query(KnowledgeEntry).count(),
    )
