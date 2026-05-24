"""
Xuất model PyTorch sang ONNX để tăng tốc inference với ONNX Runtime.

Chiến lược: xuất encoder và decoder_step thành 2 file ONNX riêng.
  • encoder.onnx      : image (1,3,384,384) → encoder_output (1,144,256)
  • decoder_step.onnx : (token, enc_out, h, c) → (logits, h_next, c_next)
Inference loop Python sẽ gọi decoder_step lặp lại (xem predict_onnx.py).

Chạy từ thư mục gốc:
    python scripts/export_onnx.py
Sinh ra: models/encoder.onnx  và  models/decoder_step.onnx
"""
import sys, os, pickle, torch
import torch.nn as nn

SCRIPTS_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPTS_DIR, ".."))
sys.path.insert(0, SCRIPTS_DIR)

from model import TableSeq2Seq

MODEL_PATH = os.path.join(PROJECT_ROOT, "models", "best_model.pth")
VOCAB_PATH = os.path.join(PROJECT_ROOT, "models", "vocab.pkl")
OUT_DIR    = os.path.join(PROJECT_ROOT, "models")

# Phải khớp với cấu hình lúc train
IMG_SIZE   = 384
D_MODEL    = 256
HIDDEN_DIM = 512
# ResNet18 với input 384×384 → feature map 12×12 → 144 spatial tokens
ENC_SEQ    = 12 * 12  # 144


# ── Wrapper modules ───────────────────────────────────────────────────────────

class _EncoderWrapper(nn.Module):
    """Bọc encoder để xuất ONNX độc lập."""
    def __init__(self, model: TableSeq2Seq):
        super().__init__()
        self.encoder = model.encoder

    def forward(self, image):           # (1, 3, 384, 384)
        return self.encoder(image)      # (1, 144, D_MODEL)


class _DecoderStepWrapper(nn.Module):
    """Bọc một bước decoder để xuất ONNX."""
    def __init__(self, model: TableSeq2Seq):
        super().__init__()
        self.decoder = model.decoder

    def forward(self, token, encoder_outputs, h, c):
        # token          : (1,)        int64
        # encoder_outputs: (1, 144, D_MODEL) float32
        # h, c           : (1, HIDDEN_DIM)   float32
        output, h_next, c_next = self.decoder.forward_step(
            token, encoder_outputs, h, c
        )
        return output, h_next, c_next   # (1, vocab), (1, 512), (1, 512)


# ── Export logic ──────────────────────────────────────────────────────────────

def export(model_path=MODEL_PATH, vocab_path=VOCAB_PATH, out_dir=OUT_DIR):
    os.makedirs(out_dir, exist_ok=True)

    with open(vocab_path, "rb") as f:
        vocab = pickle.load(f)
    vocab_size = len(vocab["token2idx"])
    sos_idx    = vocab["token2idx"]["<SOS>"]

    device = torch.device("cpu")  # ONNX export phải trên CPU
    model = TableSeq2Seq(vocab_size, d_model=D_MODEL, hidden_dim=HIDDEN_DIM)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()

    # ── 1. Encoder ──────────────────────────────────────────────────────────
    enc_wrapper = _EncoderWrapper(model)
    enc_wrapper.eval()

    dummy_img   = torch.randn(1, 3, IMG_SIZE, IMG_SIZE)
    enc_path    = os.path.join(out_dir, "encoder.onnx")

    torch.onnx.export(
        enc_wrapper,
        (dummy_img,),
        enc_path,
        input_names=["image"],
        output_names=["encoder_output"],
        dynamic_axes={"image": {0: "batch"}, "encoder_output": {0: "batch"}},
        opset_version=14,
        do_constant_folding=True,
    )
    print(f"Encoder     → {enc_path}")

    # ── 2. Decoder step ─────────────────────────────────────────────────────
    dec_wrapper = _DecoderStepWrapper(model)
    dec_wrapper.eval()

    dummy_tok  = torch.tensor([sos_idx], dtype=torch.long)
    dummy_enc  = torch.randn(1, ENC_SEQ, D_MODEL)
    dummy_h    = torch.zeros(1, HIDDEN_DIM)
    dummy_c    = torch.zeros(1, HIDDEN_DIM)
    dec_path   = os.path.join(out_dir, "decoder_step.onnx")

    torch.onnx.export(
        dec_wrapper,
        (dummy_tok, dummy_enc, dummy_h, dummy_c),
        dec_path,
        input_names=["token", "encoder_outputs", "h", "c"],
        output_names=["logits", "h_next", "c_next"],
        dynamic_axes={
            "encoder_outputs": {0: "batch"},
            "h":               {0: "batch"},
            "c":               {0: "batch"},
            "logits":          {0: "batch"},
            "h_next":          {0: "batch"},
            "c_next":          {0: "batch"},
        },
        opset_version=14,
        do_constant_folding=True,
    )
    print(f"Decoder step→ {dec_path}")

    # ── 3. Optional: verify với onnx package ────────────────────────────────
    try:
        import onnx
        for path in (enc_path, dec_path):
            onnx.checker.check_model(onnx.load(path))
            print(f"  [OK] ONNX check passed: {os.path.basename(path)}")
    except ImportError:
        print("  [SKIP] onnx package không có, bỏ qua verification. (pip install onnx)")

    print("\nXong! Tiếp theo chạy: python scripts/predict_onnx.py")
    return enc_path, dec_path


if __name__ == "__main__":
    export()
