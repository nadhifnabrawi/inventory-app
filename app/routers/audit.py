"""
routers/audit.py — API endpoints untuk audit log
"""
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AuditLogRead
from app import crud

router = APIRouter(prefix="/api/audit", tags=["Audit"])


@router.get("/", response_model=List[AuditLogRead])
def list_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Ambil semua audit log, diurutkan dari terbaru."""
    return crud.get_all_audit_logs(db, skip=skip, limit=limit)
