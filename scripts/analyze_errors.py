"""
Phân tích lỗi chi tiết trên tập test (200 mẫu cuối của annotations.json).
Chạy từ thư mục gốc dự án:
    python scripts/analyze_errors.py
Hoặc từ thư mục scripts/:
    python analyze_errors.py
"""
import sys, os, json, pickle, torch
from collections import Counter

# ── Path setup ────────────────────────────────────────────────────────────────
SCRIPTS_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPTS_DIR, ".."))
sys.path.insert(0, SCRIPTS_DIR)

from model import TableSeq2Seq

ANNOTATIONS = os.path.join(PROJECT_ROOT, "data", "annotations.json")
MODEL_PATH  = os.path.join(PROJECT_ROOT, "models", "best_model.pth")
VOCAB_PATH  = os.path.join(PROJECT_ROOT, "models", "vocab.pkl")
REPORT_PATH = os.path.join(PROJECT_ROOT, "error_report.txt")
TEST_SIZE   = 200
IMG_SIZE    = 384
MAX_LEN     = 200


# ── Utility ───────────────────────────────────────────────────────────────────

def resolve_path(rel_path):
    """annotations.json dùng đường dẫn relative với scripts/. Hàm này tìm file thực."""
    if os.path.exists(rel_path):
        return rel_path
    # Thử relative to SCRIPTS_DIR (chuẩn khi chạy từ scripts/)
    p = os.path.normpath(os.path.join(SCRIPTS_DIR, rel_path))
    if os.path.exists(p):
        return p
    # Thử relative to PROJECT_ROOT
    p = os.path.normpath(os.path.join(PROJECT_ROOT, rel_path))
    if os.path.exists(p):
        return p
    return rel_path  # trả nguyên để PIL báo lỗi rõ ràng


def strip_special(tokens):
    """Bỏ <SOS> đầu và dừng trước <EOS>/<PAD>."""
    result = []
    for t in tokens:
        if t == "<SOS>":
            continue
        if t in ("<EOS>", "<PAD>"):
            break
        result.append(t)
    return result


# ── Error detection ───────────────────────────────────────────────────────────

def check_tag_balance(tokens):
    """Trả về dict các cặp tag bị mất cân bằng."""
    issues = {}
    for open_t, close_t in [("<table>", "</table>"), ("<row>", "</row>"), ("<cell>", "</cell>")]:
        n_open  = tokens.count(open_t)
        n_close = tokens.count(close_t)
        if n_open != n_close:
            issues[f"{open_t}/{close_t}"] = {"open": n_open, "close": n_close}
    return issues


def cell_counts_per_row(tokens):
    """Đếm số <cell> trong mỗi <row>...</row>."""
    counts = []
    in_row, cnt = False, 0
    for t in tokens:
        if t == "<row>":
            in_row, cnt = True, 0
        elif t == "</row>":
            if in_row:
                counts.append(cnt)
            in_row = False
        elif t == "<cell>" and in_row:
            cnt += 1
    return counts


def categorize_errors(gt, pred):
    """So sánh gt vs pred và trả về dict các loại lỗi."""
    errors = {}

    len_diff = len(pred) - len(gt)
    if len_diff < 0:
        errors["truncated_by"] = -len_diff
    elif len_diff > 0:
        errors["extra_tokens"] = len_diff

    tag_issues = check_tag_balance(pred)
    if tag_issues:
        errors["tag_mismatch"] = tag_issues

    col_counts = cell_counts_per_row(pred)
    if col_counts and len(set(col_counts)) > 1:
        errors["inconsistent_columns"] = col_counts

    gt_merged   = gt.count("MERGED")
    pred_merged = pred.count("MERGED")
    if gt_merged != pred_merged:
        errors["merge_diff"] = {"gt": gt_merged, "pred": pred_merged}

    # Số token sai (Hamming + length difference)
    min_len = min(len(gt), len(pred))
    wrong = sum(g != p for g, p in zip(gt[:min_len], pred[:min_len]))
    wrong += abs(len(gt) - len(pred))
    errors["wrong_tokens"] = wrong

    return errors


# ── Inference ─────────────────────────────────────────────────────────────────

def load_model_vocab(model_path, vocab_path, device):
    with open(vocab_path, "rb") as f:
        vocab = pickle.load(f)
    token2idx = vocab["token2idx"]
    idx2token = vocab["idx2token"]

    model = TableSeq2Seq(len(token2idx), d_model=256, hidden_dim=512).to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()
    return model, token2idx, idx2token


def predict_greedy(image_path, model, token2idx, idx2token, device):
    from PIL import Image
    from torchvision import transforms

    transform = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])
    img = Image.open(image_path).convert("RGB")
    tensor = transform(img).unsqueeze(0).to(device)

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


# ── Main analysis ─────────────────────────────────────────────────────────────

def analyze():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    model, token2idx, idx2token = load_model_vocab(MODEL_PATH, VOCAB_PATH, device)

    with open(ANNOTATIONS, encoding="utf-8") as f:
        data = json.load(f)

    test_data   = data[-TEST_SIZE:]
    wrong       = []
    global_errs = Counter()

    print(f"Analyzing {len(test_data)} test samples...\n")
    for i, sample in enumerate(test_data):
        img_path = resolve_path(sample["image_clean"])
        gt       = strip_special(sample["otsl_tokens"])

        try:
            pred = predict_greedy(img_path, model, token2idx, idx2token, device)
        except Exception as e:
            pred = []
            print(f"  [WARN] sample idx={sample.get('id', i)}: {e}")

        if pred == gt:
            pass  # exact match
        else:
            errs = categorize_errors(gt, pred)
            for k in errs:
                if k != "wrong_tokens":
                    global_errs[k] += 1
            wrong.append({
                "id":     sample.get("id", len(data) - TEST_SIZE + i),
                "image":  sample["image_clean"],
                "errors": errs,
                "gt":     gt,
                "pred":   pred,
            })

        if (i + 1) % 20 == 0:
            print(f"  {i + 1}/{len(test_data)} processed | wrong so far: {len(wrong)}")

    n_correct = len(test_data) - len(wrong)
    em_rate   = n_correct / len(test_data) * 100

    # ── Console summary ──
    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"{'='*60}")
    print(f"Test samples : {len(test_data)}")
    print(f"Exact match  : {n_correct}  ({em_rate:.2f}%)")
    print(f"Wrong        : {len(wrong)}")
    print(f"\nTop error categories:")
    for err_type, cnt in global_errs.most_common():
        print(f"  {err_type:<30s}: {cnt} samples")

    # ── Write report ──
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("ERROR ANALYSIS REPORT\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"Test samples  : {len(test_data)}\n")
        f.write(f"Exact matches : {n_correct} ({em_rate:.2f}%)\n")
        f.write(f"Wrong samples : {len(wrong)}\n\n")
        f.write("Error category counts:\n")
        for err_type, cnt in global_errs.most_common():
            f.write(f"  {err_type:<30s}: {cnt}\n")

        f.write("\n" + "=" * 70 + "\n")
        f.write("WRONG SAMPLES (detail)\n")
        f.write("=" * 70 + "\n\n")
        for s in wrong:
            f.write(f"ID     : {s['id']}\n")
            f.write(f"Image  : {s['image']}\n")
            f.write(f"Errors : {s['errors']}\n")
            gt_str   = " ".join(s["gt"])
            pred_str = " ".join(s["pred"])
            f.write(f"GT   ({len(s['gt'])} tokens): {gt_str[:200]}{'...' if len(gt_str) > 200 else ''}\n")
            f.write(f"Pred ({len(s['pred'])} tokens): {pred_str[:200]}{'...' if len(pred_str) > 200 else ''}\n")
            f.write("-" * 50 + "\n")

    print(f"\nReport saved: {REPORT_PATH}")


if __name__ == "__main__":
    analyze()
