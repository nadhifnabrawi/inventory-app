# ─────────────────────────────────────────────
#  Dockerfile — Sistem Manajemen Inventaris
#  Base: Python 3.12 slim
# ─────────────────────────────────────────────

FROM python:3.12-slim

# Env: tidak cache bytecode, unbuffered stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install sistem deps (psycopg2-binary sudah include libpq)
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements dulu agar layer ini di-cache jika tidak berubah
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh source code
COPY . .

# Port yang diekspos
EXPOSE 8000

# Jalankan aplikasi dengan uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
