"""
main.py — FastAPI application entry point
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app.models import Base
from app.routers import inventory as inv_router, audit as audit_router
from app import crud


# ─────────────────────────────────────────────────────────────
#  Startup: buat tabel jika belum ada
# ─────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Buat semua tabel di database (idempotent: skip jika sudah ada)
    Base.metadata.create_all(bind=engine)
    yield


# ─────────────────────────────────────────────────────────────
#  App Instance
# ─────────────────────────────────────────────────────────────

app = FastAPI(
    title="Sistem Manajemen Inventaris",
    description="Aplikasi inventaris berbasis FIFO/LIFO dengan audit log",
    version="1.0.0",
    lifespan=lifespan,
)

templates = Jinja2Templates(directory="templates")

# ─────────────────────────────────────────────────────────────
#  Include API Routers
# ─────────────────────────────────────────────────────────────

app.include_router(inv_router.router)
app.include_router(audit_router.router)


# ─────────────────────────────────────────────────────────────
#  Page Routes (HTML)
# ─────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def page_dashboard(request: Request, db: Session = Depends(get_db)):
    summary = crud.get_dashboard_summary(db)
    return templates.TemplateResponse(
        "index.html",
        {"request": request, **summary},
    )


@app.get("/inventory", response_class=HTMLResponse, include_in_schema=False)
async def page_inventory(request: Request, db: Session = Depends(get_db)):
    items = crud.get_all_inventaris(db)
    return templates.TemplateResponse(
        "inventory.html",
        {"request": request, "items": items},
    )


@app.get("/fifo-lifo", response_class=HTMLResponse, include_in_schema=False)
async def page_fifo_lifo(
    request: Request,
    method: str = "FIFO",
    db: Session = Depends(get_db),
):
    method = method.upper()
    if method not in ("FIFO", "LIFO"):
        method = "FIFO"
    valuation = crud.get_stock_valuation(db, method)
    return templates.TemplateResponse(
        "fifo_lifo.html",
        {"request": request, "valuation": valuation, "method": method},
    )


@app.get("/audit", response_class=HTMLResponse, include_in_schema=False)
async def page_audit(request: Request, db: Session = Depends(get_db)):
    logs = crud.get_all_audit_logs(db, limit=200)
    return templates.TemplateResponse(
        "audit.html",
        {"request": request, "logs": logs},
    )
