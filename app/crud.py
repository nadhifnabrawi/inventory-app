"""
crud.py — Database operations + FIFO/LIFO logic
"""
from datetime import date, datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models import Inventaris, AuditLog, StatusTransaksi, RoleUser
from app.schemas import InventarisCreate, InventarisUpdate


# ─────────────────────────────────────────────────────────────
#  Helper: buat audit log otomatis
# ─────────────────────────────────────────────────────────────

def _create_audit(db: Session, aksi: str, id_barang_ref: Optional[int], role: RoleUser):
    now = datetime.utcnow()
    log = AuditLog(
        role_user=role,
        timestamp_activity=now,
        date_session=now.date(),
        aksi=aksi,
        id_barang_ref=id_barang_ref,
    )
    db.add(log)
    # commit dilakukan oleh caller bersama entitas utama


# ─────────────────────────────────────────────────────────────
#  CRUD Inventaris
# ─────────────────────────────────────────────────────────────

def get_all_inventaris(db: Session, skip: int = 0, limit: int = 100) -> List[Inventaris]:
    return (
        db.query(Inventaris)
        .order_by(Inventaris.tanggal_masuk_keluar.desc(), Inventaris.id_barang.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_inventaris_by_id(db: Session, id_barang: int) -> Optional[Inventaris]:
    return db.query(Inventaris).filter(Inventaris.id_barang == id_barang).first()


def create_inventaris(
    db: Session,
    data: InventarisCreate,
    role: RoleUser = RoleUser.Staff,
) -> Inventaris:
    item = Inventaris(**data.model_dump())
    db.add(item)
    db.flush()   # dapatkan id_barang sebelum commit
    _create_audit(db, "CREATE", item.id_barang, role)
    db.commit()
    db.refresh(item)
    return item


def update_inventaris(
    db: Session,
    id_barang: int,
    data: InventarisUpdate,
    role: RoleUser = RoleUser.Staff,
) -> Optional[Inventaris]:
    item = get_inventaris_by_id(db, id_barang)
    if not item:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    _create_audit(db, "UPDATE", id_barang, role)
    db.commit()
    db.refresh(item)
    return item


def delete_inventaris(
    db: Session,
    id_barang: int,
    role: RoleUser = RoleUser.Staff,
) -> bool:
    item = get_inventaris_by_id(db, id_barang)
    if not item:
        return False
    _create_audit(db, "DELETE", None, role)  # ref jadi None setelah delete
    db.delete(item)
    db.commit()
    return True


# ─────────────────────────────────────────────────────────────
#  FIFO / LIFO — urutan pengeluaran stok
# ─────────────────────────────────────────────────────────────

def get_stock_valuation(db: Session, method: str = "FIFO") -> List[dict]:
    """
    Kembalikan daftar barang 'Masuk' yang belum dikeluarkan,
    diurutkan sesuai metode FIFO atau LIFO.

    FIFO → tanggal_masuk_keluar ASC  (yang pertama masuk, pertama keluar)
    LIFO → tanggal_masuk_keluar DESC (yang terakhir masuk, pertama keluar)
    """
    query = db.query(Inventaris).filter(
        Inventaris.status_transaksi == StatusTransaksi.Masuk
    )

    if method.upper() == "LIFO":
        query = query.order_by(
            Inventaris.tanggal_masuk_keluar.desc(),
            Inventaris.id_barang.desc(),
        )
    else:  # default FIFO
        query = query.order_by(
            Inventaris.tanggal_masuk_keluar.asc(),
            Inventaris.id_barang.asc(),
        )

    items = query.all()

    result = []
    for urutan, item in enumerate(items, start=1):
        result.append({
            "urutan":               urutan,
            "id_barang":            item.id_barang,
            "nama_barang":          item.nama_barang,
            "jumlah_barang":        item.jumlah_barang,
            "jenis_barang":         item.jenis_barang.value,
            "tanggal_masuk_keluar": item.tanggal_masuk_keluar.isoformat(),
        })
    return result


# ─────────────────────────────────────────────────────────────
#  Audit Log
# ─────────────────────────────────────────────────────────────

def get_all_audit_logs(db: Session, skip: int = 0, limit: int = 100) -> List[AuditLog]:
    return (
        db.query(AuditLog)
        .order_by(AuditLog.timestamp_activity.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


# ─────────────────────────────────────────────────────────────
#  Dashboard summary
# ─────────────────────────────────────────────────────────────

def get_dashboard_summary(db: Session) -> dict:
    total_masuk  = db.query(Inventaris).filter(Inventaris.status_transaksi == StatusTransaksi.Masuk).count()
    total_keluar = db.query(Inventaris).filter(Inventaris.status_transaksi == StatusTransaksi.Keluar).count()
    recent       = (
        db.query(Inventaris)
        .order_by(Inventaris.tanggal_masuk_keluar.desc(), Inventaris.id_barang.desc())
        .limit(5)
        .all()
    )
    return {
        "total_masuk":  total_masuk,
        "total_keluar": total_keluar,
        "recent":       recent,
    }
