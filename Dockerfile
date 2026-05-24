# ── Build stage không cần thiết (app đơn giản, dùng một stage) ──────────────
FROM python:3.11-slim

# Thư viện hệ thống cho OpenCV (libGL, libGLib)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 \
        libglib2.0-0 \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── Cài dependencies ─────────────────────────────────────────────────────────
# PyTorch CPU riêng (file lớn, để layer riêng cho cache hiệu quả)
RUN pip install --no-cache-dir \
    torch==2.2.2 torchvision==0.17.2 \
    --index-url https://download.pytorch.org/whl/cpu

# Các thư viện còn lại
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# API + ONNX Runtime
RUN pip install --no-cache-dir \
    fastapi \
    "uvicorn[standard]" \
    python-multipart \
    onnxruntime

# ── Copy code & assets ────────────────────────────────────────────────────────
COPY scripts/   scripts/
COPY models/    models/
COPY app.py     .

# ── Runtime ──────────────────────────────────────────────────────────────────
EXPOSE 8000

# Đọc port từ env var PORT (mặc định 8000) — tiện dùng trên cloud
ENV PORT=8000

CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port $PORT"]
