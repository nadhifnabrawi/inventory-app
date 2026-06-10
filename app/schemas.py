from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models import JenisBarang, StatusTransaksi, RoleUser


# ─────────────────────────────────────────────────────────────
#  Inventaris Schemas
# ─────────────────────────────────────────────────────────────

class InventarisBase(BaseModel):
    nama_barang:          str         = Field(..., min_length=1, max_length=255)
    jumlah_barang:        int         = Field(..., gt=0)
    jenis_barang:         JenisBarang
    tanggal_masuk_keluar: date
    status_transaksi:     StatusTransaksi


class InventarisCreate(InventarisBase):
    pass


class InventarisUpdate(BaseModel):
    nama_barang:          Optional[str]              = Field(None, min_length=1, max_length=255)
    jumlah_barang:        Optional[int]              = Field(None, gt=0)
    jenis_barang:         Optional[JenisBarang]      = None
    tanggal_masuk_keluar: Optional[date]             = None
    status_transaksi:     Optional[StatusTransaksi]  = None


class InventarisRead(InventarisBase):
    id_barang: int

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────
#  Audit Log Schemas
# ─────────────────────────────────────────────────────────────

class AuditLogRead(BaseModel):
    id_session:         int
    role_user:          RoleUser
    timestamp_activity: datetime
    date_session:       date
    aksi:               str
    id_barang_ref:      Optional[int] = None

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────────────────────
#  FIFO / LIFO Response
# ─────────────────────────────────────────────────────────────

class FifoLifoItem(BaseModel):
    urutan:               int
    id_barang:            int
    nama_barang:          str
    jumlah_barang:        int
    jenis_barang:         JenisBarang
    tanggal_masuk_keluar: date

    model_config = {"from_attributes": True}
