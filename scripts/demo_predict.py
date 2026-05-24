"""
Dự đoán trên 5 ảnh mẫu từ data/images_aug/ và lưu HTML vào outputs/.
Mỗi ảnh tạo ra 2 file:
    outputs/<name>_pred.html  — kết quả mô hình
    outputs/<name>_gt.html    — ground truth để so sánh

Chạy từ thư mục gốc dự án:
    python scripts/demo_predict.py
Hoặc từ thư mục scripts/:
    python demo_predict.py
"""
import sys, os, glob, json, pickle, torch

# ── Path setup ────────────────────────────────────────────────────────────────
SCRIPTS_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPTS_DIR, ".."))
sys.path.insert(0, SCRIPTS_DIR)

from model import TableSeq2Seq
from predict_to_html import predict_image, otsl_to_html

IMAGES_AUG  = os.path.join(PROJECT_ROOT, "data", "images_aug")
MODEL_PATH  = os.path.join(PROJECT_ROOT, "models", "best_model.pth")
VOCAB_PATH  = os.path.join(PROJECT_ROOT, "models", "vocab.pkl")
ANNOTATIONS = os.path.join(PROJECT_ROOT, "data", "annotations.json")
OUTPUT_DIR  = os.path.join(PROJECT_ROOT, "outputs")
N_SAMPLES   = 5


# ── Helpers ───────────────────────────────────────────────────────────────────

def resolve_path(rel_path):
    """annotations.json dùng path relative với scripts/."""
    if os.path.exists(rel_path):
        return rel_path
    p = os.path.normpath(os.path.join(SCRIPTS_DIR, rel_path))
    if os.path.exists(p):
        return p
    p = os.path.normpath(os.path.join(PROJECT_ROOT, rel_path))
    if os.path.exists(p):
        return p
    return rel_path


def strip_sos(tokens):
    return tokens[1:] if tokens and tokens[0] == "<SOS>" else tokens


def html_wrapper(table_html, title=""):
    """Bọc HTML bảng vào trang hoàn chỉnh có style."""
    return f"""<!DOCTYPE html>
<html><head>
<meta charset="UTF-8">
<title>{title}</title>
<style>
  body {{ font-family: sans-serif; padding: 20px; }}
  h2 {{ color: #333; }}
  table {{ border-collapse: collapse; margin-top: 10px; }}
  td, th {{ border: 1px solid #555; padding: 4px 10px; }}
</style>
</head><body>
<h2>{title}</h2>
{table_html}
</body></html>"""


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    # Load vocab
    with open(VOCAB_PATH, "rb") as f:
        vocab = pickle.load(f)
    token2idx = vocab["token2idx"]
    idx2token = vocab["idx2token"]

    # Load model
    model = TableSeq2Seq(len(token2idx), d_model=256, hidden_dim=512).to(device)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model.eval()
    print(f"Model loaded. Vocab size: {len(token2idx)}\n")

    # Load annotations (để lấy ground truth)
    with open(ANNOTATIONS, encoding="utf-8") as f:
        data = json.load(f)

    # Lấy 5 ảnh từ images_aug/
    all_imgs = sorted(glob.glob(os.path.join(IMAGES_AUG, "*.png")))
    samples  = all_imgs[:N_SAMPLES]
    if not samples:
        print(f"Không tìm thấy ảnh PNG trong: {IMAGES_AUG}")
        return

    print(f"Dự đoán {len(samples)} ảnh → lưu vào {OUTPUT_DIR}/\n")

    for img_path in samples:
        img_name = os.path.splitext(os.path.basename(img_path))[0]
        print(f"{'='*60}")
        print(f"Ảnh : {img_path}")

        # ── Predict ──
        pred_tokens = predict_image(img_path, model, token2idx, idx2token,
                                    device=str(device))
        pred_html   = otsl_to_html(pred_tokens)

        # Lưu predicted HTML
        pred_file = os.path.join(OUTPUT_DIR, f"{img_name}_pred.html")
        with open(pred_file, "w", encoding="utf-8") as f:
            f.write(html_wrapper(pred_html, title=f"Prediction: {img_name}"))
        print(f"Pred: {pred_file}")

        # ── Ground truth ──
        matched = None
        for item in data:
            # So sánh sau khi chuẩn hoá đường dẫn
            aug_path = resolve_path(item.get("image_aug", ""))
            if os.path.normpath(aug_path) == os.path.normpath(img_path):
                matched = item
                break

        if matched:
            gt_tokens = strip_sos(matched["otsl_tokens"])
            gt_html   = otsl_to_html(gt_tokens)
            gt_file   = os.path.join(OUTPUT_DIR, f"{img_name}_gt.html")
            with open(gt_file, "w", encoding="utf-8") as f:
                f.write(html_wrapper(gt_html, title=f"Ground Truth: {img_name}"))
            print(f"GT  : {gt_file}")
            print(f"GT   (30 token đầu): {' '.join(gt_tokens[:30])}...")
        else:
            print("[WARN] Không khớp annotation nào với ảnh này.")

        print(f"Pred (30 token đầu): {' '.join(pred_tokens[:30])}...")

    print(f"\nXong! Tất cả HTML lưu trong: {OUTPUT_DIR}")
    print("Mở file _pred.html và _gt.html cạnh nhau trong trình duyệt để so sánh.")


if __name__ == "__main__":
    main()
