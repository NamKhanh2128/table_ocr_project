"""
FastAPI REST API cho table parsing.

Chạy:
    uvicorn app:app --host 0.0.0.0 --port 8000 --reload

Endpoint:
    GET  /health         → {"status": "ok", "vocab_size": N, "device": "cpu|cuda"}
    POST /parse-table    → upload ảnh → {"html": "...", "tokens": [...]}
"""
import sys
import os

# Thêm thư mục scripts/ vào sys.path để import model, preprocess, predict_to_html
SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts")
sys.path.insert(0, SCRIPTS_DIR)

import pickle
from contextlib import asynccontextmanager

import cv2
import numpy as np
import torch
from PIL import Image
from torchvision import transforms

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from model import TableSeq2Seq
from preprocess import preprocess_array
from predict_to_html import otsl_to_html

# ── Cấu hình ──────────────────────────────────────────────────────────────────

ROOT       = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(ROOT, "models", "best_model.pth")
VOCAB_PATH = os.path.join(ROOT, "models", "vocab.pkl")
IMG_SIZE   = 384
MAX_LEN    = 200

# State toàn cục — được điền khi server khởi động
_state: dict = {}

# ── Load assets (chỉ gọi một lần khi khởi động) ───────────────────────────────

def _load():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    with open(VOCAB_PATH, "rb") as f:
        vocab = pickle.load(f)
    token2idx = vocab["token2idx"]
    idx2token = vocab["idx2token"]

    model = TableSeq2Seq(len(token2idx), d_model=256, hidden_dim=512).to(device)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model.eval()

    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])

    return dict(model=model, token2idx=token2idx, idx2token=idx2token,
                device=device, transform=transform)


# ── Inference helper ──────────────────────────────────────────────────────────

def _predict_tokens(img_rgb: np.ndarray) -> list:
    """Greedy autoregressive decoding. Nhận RGB numpy array (H, W, 3)."""
    model     = _state["model"]
    token2idx = _state["token2idx"]
    idx2token = _state["idx2token"]
    device    = _state["device"]
    transform = _state["transform"]

    pil = Image.fromarray(img_rgb)
    tensor = transform(pil).unsqueeze(0).to(device)

    with torch.no_grad():
        enc = model.encoder(tensor)
        h = torch.zeros(1, model.hidden_dim, device=device)
        c = torch.zeros(1, model.hidden_dim, device=device)
        tok = torch.tensor([token2idx["<SOS>"]], device=device)
        pred = []

        for _ in range(MAX_LEN):
            out, h, c = model.decoder.forward_step(tok, enc, h, c)
            tok = out.argmax(1)
            tid = tok.item()
            if tid == token2idx["<EOS>"]:
                break
            pred.append(idx2token.get(tid, "<UNK>"))

    return pred


# ── App lifespan ──────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Đang load model và vocab...")
    _state.update(_load())
    dev = _state["device"]
    vocab_size = len(_state["token2idx"])
    print(f"Sẵn sàng! device={dev}, vocab_size={vocab_size}")
    yield
    _state.clear()


app = FastAPI(
    title="Table Parser API",
    description="Nhận ảnh bảng → trả về HTML cấu trúc bảng (OTSL → HTML)",
    version="1.0.0",
    lifespan=lifespan,
)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {
        "status": "ok",
        "device": str(_state.get("device", "not loaded")),
        "vocab_size": len(_state.get("token2idx", {})),
    }


@app.post("/parse-table")
async def parse_table(file: UploadFile = File(...)):
    """
    Upload ảnh bảng (PNG/JPG/…) → JSON {"html": "...", "tokens": [...]}.

    Ví dụ với curl:
        curl -X POST http://localhost:8000/parse-table \\
             -F "file=@my_table.png" | python -m json.tool
    """
    # Kiểm tra MIME type
    if not (file.content_type or "").startswith("image/"):
        raise HTTPException(status_code=400,
                            detail="File phải là ảnh (image/png, image/jpeg, …)")

    raw = await file.read()

    # Decode bytes → BGR array
    try:
        arr     = np.frombuffer(raw, dtype=np.uint8)
        img_bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img_bgr is None:
            raise ValueError("cv2.imdecode trả về None")
    except Exception as e:
        raise HTTPException(status_code=422,
                            detail=f"Không đọc được ảnh: {e}")

    # Tiền xử lý (CLAHE + denoise + deskew + resize)
    try:
        img_rgb = preprocess_array(img_bgr, target_size=IMG_SIZE)
    except Exception as e:
        raise HTTPException(status_code=422,
                            detail=f"Tiền xử lý ảnh thất bại: {e}")

    # Dự đoán
    try:
        tokens = _predict_tokens(img_rgb)
        html   = otsl_to_html(tokens)
    except Exception as e:
        raise HTTPException(status_code=500,
                            detail=f"Lỗi inference: {e}")

    return JSONResponse({"html": html, "tokens": tokens})
