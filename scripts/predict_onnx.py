"""
Inference bằng ONNX Runtime (nhanh hơn PyTorch trên CPU).
Yêu cầu: chạy export_onnx.py trước để sinh encoder.onnx + decoder_step.onnx.

Dùng:
    # Dự đoán một ảnh
    python scripts/predict_onnx.py data/images_aug/0.png

    # Benchmark PyTorch vs ONNX (10 lần lặp)
    python scripts/predict_onnx.py data/images_aug/0.png --benchmark
"""
import sys, os, time, pickle, argparse, glob as _glob
import numpy as np
from PIL import Image
from torchvision import transforms

SCRIPTS_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPTS_DIR, ".."))
sys.path.insert(0, SCRIPTS_DIR)

try:
    import onnxruntime as ort
except ImportError:
    raise ImportError("Cài ONNX Runtime: pip install onnxruntime")

ENC_MODEL  = os.path.join(PROJECT_ROOT, "models", "encoder.onnx")
DEC_MODEL  = os.path.join(PROJECT_ROOT, "models", "decoder_step.onnx")
VOCAB_PATH = os.path.join(PROJECT_ROOT, "models", "vocab.pkl")
IMG_SIZE   = 384
HIDDEN_DIM = 512
MAX_LEN    = 200

_TRANSFORM = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225]),
])


# ── Load helpers ──────────────────────────────────────────────────────────────

def load_sessions(enc_path=ENC_MODEL, dec_path=DEC_MODEL):
    for p in (enc_path, dec_path):
        if not os.path.exists(p):
            raise FileNotFoundError(
                f"{p} không tồn tại. Chạy: python scripts/export_onnx.py"
            )
    opts = ort.SessionOptions()
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    enc = ort.InferenceSession(enc_path, opts, providers=["CPUExecutionProvider"])
    dec = ort.InferenceSession(dec_path, opts, providers=["CPUExecutionProvider"])
    return enc, dec


def load_vocab(vocab_path=VOCAB_PATH):
    with open(vocab_path, "rb") as f:
        vocab = pickle.load(f)
    return vocab["token2idx"], vocab["idx2token"]


# ── ONNX Predict ─────────────────────────────────────────────────────────────

def predict_onnx(image_path, enc_sess, dec_sess,
                 token2idx, idx2token, max_len=MAX_LEN):
    img    = Image.open(image_path).convert("RGB")
    tensor = _TRANSFORM(img).unsqueeze(0).numpy().astype(np.float32)

    # Encoder (chạy 1 lần)
    enc_out = enc_sess.run(["encoder_output"], {"image": tensor})[0]  # (1,144,256)

    # Decoder loop
    h     = np.zeros((1, HIDDEN_DIM), dtype=np.float32)
    c     = np.zeros((1, HIDDEN_DIM), dtype=np.float32)
    token = np.array([token2idx["<SOS>"]], dtype=np.int64)
    pred  = []

    for _ in range(max_len):
        logits, h, c = dec_sess.run(
            ["logits", "h_next", "c_next"],
            {"token": token, "encoder_outputs": enc_out, "h": h, "c": c},
        )
        next_id = int(np.argmax(logits[0]))
        token   = np.array([next_id], dtype=np.int64)
        if next_id == token2idx["<EOS>"]:
            break
        pred.append(idx2token.get(next_id, "<UNK>"))

    return pred


# ── PyTorch Predict (cho benchmark) ──────────────────────────────────────────

def _predict_pytorch(image_path, token2idx, idx2token):
    import torch
    from model import TableSeq2Seq

    model_path = os.path.join(PROJECT_ROOT, "models", "best_model.pth")
    model = TableSeq2Seq(len(token2idx), d_model=256, hidden_dim=HIDDEN_DIM)
    model.load_state_dict(torch.load(model_path, map_location="cpu"))
    model.eval()

    img    = Image.open(image_path).convert("RGB")
    tensor = _TRANSFORM(img).unsqueeze(0)

    with torch.no_grad():
        enc = model.encoder(tensor)
        h = torch.zeros(1, HIDDEN_DIM)
        c = torch.zeros(1, HIDDEN_DIM)
        tok = torch.tensor([token2idx["<SOS>"]])
        pred = []
        for _ in range(MAX_LEN):
            out, h, c = model.decoder.forward_step(tok, enc, h, c)
            tok = out.argmax(1)
            tid = tok.item()
            if tid == token2idx["<EOS>"]:
                break
            pred.append(idx2token.get(tid, "<UNK>"))
    return pred, model


def benchmark(image_path, n_runs=10):
    print(f"\nBenchmark ({n_runs} lần) trên: {image_path}")
    token2idx, idx2token = load_vocab()
    enc_sess, dec_sess   = load_sessions()

    # Load PyTorch model
    _, pt_model = _predict_pytorch(image_path, token2idx, idx2token)

    import torch
    img    = Image.open(image_path).convert("RGB")
    tensor = _TRANSFORM(img).unsqueeze(0)

    def run_pytorch():
        with torch.no_grad():
            enc = pt_model.encoder(tensor)
            h = torch.zeros(1, HIDDEN_DIM)
            c = torch.zeros(1, HIDDEN_DIM)
            tok = torch.tensor([token2idx["<SOS>"]])
            pred = []
            for _ in range(MAX_LEN):
                out, h, c = pt_model.decoder.forward_step(tok, enc, h, c)
                tok = out.argmax(1)
                if tok.item() == token2idx["<EOS>"]:
                    break
                pred.append(tok.item())

    def run_onnx():
        predict_onnx(image_path, enc_sess, dec_sess, token2idx, idx2token)

    # Warmup
    run_pytorch(); run_onnx()

    t0 = time.perf_counter()
    for _ in range(n_runs):
        run_pytorch()
    ms_pt = (time.perf_counter() - t0) / n_runs * 1000

    t0 = time.perf_counter()
    for _ in range(n_runs):
        run_onnx()
    ms_onnx = (time.perf_counter() - t0) / n_runs * 1000

    print(f"  PyTorch   : {ms_pt:.1f} ms/ảnh")
    print(f"  ONNX RT   : {ms_onnx:.1f} ms/ảnh")
    print(f"  Speedup   : {ms_pt / ms_onnx:.2f}×")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", nargs="?",
                        help="Đường dẫn ảnh (bỏ qua → tự tìm ảnh mẫu)")
    parser.add_argument("--benchmark", action="store_true",
                        help="So sánh tốc độ PyTorch vs ONNX (10 lần)")
    args = parser.parse_args()

    # Tìm ảnh mẫu nếu không cung cấp
    if args.image:
        img_path = args.image
    else:
        candidates = (
            _glob.glob(os.path.join(PROJECT_ROOT, "data", "images_aug", "*.png")) +
            _glob.glob(os.path.join(PROJECT_ROOT, "data", "images", "*.png"))
        )
        if not candidates:
            print("Không tìm thấy ảnh mẫu. Dùng: python predict_onnx.py <ảnh>")
            sys.exit(1)
        img_path = candidates[0]

    token2idx, idx2token = load_vocab()
    enc_sess, dec_sess   = load_sessions()

    print(f"Ảnh  : {img_path}")
    t0   = time.perf_counter()
    pred = predict_onnx(img_path, enc_sess, dec_sess, token2idx, idx2token)
    ms   = (time.perf_counter() - t0) * 1000
    print(f"Pred : {' '.join(pred[:30])}{'...' if len(pred) > 30 else ''}")
    print(f"Tokens: {len(pred)} | Time: {ms:.1f} ms")

    if args.benchmark:
        benchmark(img_path)


if __name__ == "__main__":
    main()
