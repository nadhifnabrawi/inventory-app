import enum
from datetime import date, datetime

from sqlalchemy import Column, Integer, String, Date, DateTime, Enum as SAEnum, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


# ─────────────────────────────────────────────────────────────
#  Enum Definitions
# ─────────────────────────────────────────────────────────────

class JenisBarang(str, enum.Enum):
    Liquid = "Liquid"
    Solid  = "Solid"
    Pack   = "Pack"


class StatusTransaksi(str, enum.Enum):
    Masuk  = "Masuk"
    Keluar = "Keluar"


class RoleUser(str, enum.Enum):
    Admin = "Admin"
    Staff = "Staff"


# ─────────────────────────────────────────────────────────────
#  Tabel Inventaris
# ─────────────────────────────────────────────────────────────

class Inventaris(Base):
    __tablename__ = "inventaris"

    id_barang             = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nama_barang           = Column(String(255), nullable=False)
    jumlah_barang         = Column(Integer, nullable=False)
    jenis_barang          = Column(SAEnum(JenisBarang), nullable=False)
    tanggal_masuk_keluar  = Column(Date, nullable=False, default=date.today)
    status_transaksi      = Column(SAEnum(StatusTransaksi), nullable=False)

    # relasi satu-ke-banyak ke audit log
    audit_logs = relationship("AuditLog", back_populates="inventaris_ref", cascade="all, delete-orphan")


# ─────────────────────────────────────────────────────────────
#  Tabel Audit Log (Session)
# ─────────────────────────────────────────────────────────────

class AuditLog(Base):
    __tablename__ = "audit_log"

    id_session         = Column(Integer, primary_key=True, index=True, autoincrement=True)
    role_user          = Column(SAEnum(RoleUser), nullable=False, default=RoleUser.Staff)
    timestamp_activity = Column(DateTime, nullable=False, default=datetime.utcnow)
    date_session       = Column(Date, nullable=False, default=date.today)
    aksi               = Column(String(100), nullable=False)        # e.g. "CREATE", "UPDATE", "DELETE"
    id_barang_ref      = Column(Integer, ForeignKey("inventaris.id_barang", ondelete="SET NULL"), nullable=True)

    inventaris_ref = relationship("Inventaris", back_populates="audit_logs")
