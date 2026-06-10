"""
routers/inventory.py — API endpoints untuk inventaris
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RoleUser
from app.schemas import InventarisCreate, InventarisRead, InventarisUpdate
from app import crud

router = APIRouter(prefix="/api/inventory", tags=["Inventory"])


@router.get("/", response_model=List[InventarisRead])
def list_inventaris(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Ambil semua data inventaris."""
    return crud.get_all_inventaris(db, skip=skip, limit=limit)


@router.get("/{id_barang}", response_model=InventarisRead)
def get_inventaris(id_barang: int, db: Session = Depends(get_db)):
    """Ambil satu data inventaris berdasarkan ID."""
    item = crud.get_inventaris_by_id(db, id_barang)
    if not item:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")
    return item


@router.post("/", response_model=InventarisRead, status_code=201)
def create_inventaris(
    data: InventarisCreate,
    role: RoleUser = Query(RoleUser.Staff),
    db: Session = Depends(get_db),
):
    """Tambah data barang masuk atau keluar."""
    return crud.create_inventaris(db, data, role)


@router.put("/{id_barang}", response_model=InventarisRead)
def update_inventaris(
    id_barang: int,
    data: InventarisUpdate,
    role: RoleUser = Query(RoleUser.Staff),
    db: Session = Depends(get_db),
):
    """Update data inventaris."""
    item = crud.update_inventaris(db, id_barang, data, role)
    if not item:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")
    return item


@router.delete("/{id_barang}", status_code=204)
def delete_inventaris(
    id_barang: int,
    role: RoleUser = Query(RoleUser.Staff),
    db: Session = Depends(get_db),
):
    """Hapus data inventaris."""
    ok = crud.delete_inventaris(db, id_barang, role)
    if not ok:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")


@router.get("/valuation/stock", response_model=List[dict])
def get_valuation(
    method: str = Query("FIFO", regex="^(FIFO|LIFO)$"),
    db: Session = Depends(get_db),
):
    """
    Urutan pengeluaran stok berdasarkan metode FIFO atau LIFO.
    Hanya menampilkan barang berstatus 'Masuk'.
    """
    return crud.get_stock_valuation(db, method)
