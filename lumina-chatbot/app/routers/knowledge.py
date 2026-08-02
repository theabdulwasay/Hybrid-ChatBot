from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import KnowledgeEntry, get_db
from app.engine_manager import refresh_index
from app.logger import get_logger
from app.schemas import KnowledgeCreate, KnowledgeOut, KnowledgeUpdate
from app.security import verify_api_key

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])
logger = get_logger(__name__)


@router.get("", response_model=list[KnowledgeOut])
def list_entries(category: str | None = None, db: Session = Depends(get_db)):
    query = db.query(KnowledgeEntry)
    if category:
        query = query.filter(KnowledgeEntry.category == category)
    return query.order_by(KnowledgeEntry.id).all()


@router.get("/{entry_id}", response_model=KnowledgeOut)
def get_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.get(KnowledgeEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    return entry


@router.post("", response_model=KnowledgeOut, status_code=201, dependencies=[Depends(verify_api_key)])
def create_entry(payload: KnowledgeCreate, db: Session = Depends(get_db)):
    entry = KnowledgeEntry(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    refresh_index(db)
    logger.info("Knowledge entry created: id=%s question=%r", entry.id, entry.question)
    return entry


@router.put("/{entry_id}", response_model=KnowledgeOut, dependencies=[Depends(verify_api_key)])
def update_entry(entry_id: int, payload: KnowledgeUpdate, db: Session = Depends(get_db)):
    entry = db.get(KnowledgeEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entry, field, value)

    db.commit()
    db.refresh(entry)
    refresh_index(db)
    logger.info("Knowledge entry updated: id=%s", entry.id)
    return entry


@router.delete("/{entry_id}", status_code=204, dependencies=[Depends(verify_api_key)])
def delete_entry(entry_id: int, db: Session = Depends(get_db)):
    entry = db.get(KnowledgeEntry, entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    db.delete(entry)
    db.commit()
    refresh_index(db)
    logger.info("Knowledge entry deleted: id=%s", entry_id)
