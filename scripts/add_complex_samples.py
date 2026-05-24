"""
Thêm 100 mẫu bảng phức tạp vào dataset hiện có.
Mỗi mẫu: HTML label + ảnh sạch + ảnh augment + OTSL tokens → append annotations.json.

Chạy từ thư mục scripts/:
    python add_complex_samples.py

Hoặc từ thư mục gốc (sau khi cd vào scripts/ bên trong script):
    python scripts/add_complex_samples.py
"""
import os, sys, json
from tqdm import tqdm

# ── Path setup: script phải chạy với CWD = scripts/ vì render.py dùng đường dẫn tương đối ──
SCRIPTS_DIR  = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPTS_DIR, ".."))

# Đổi CWD về scripts/ để các import và path tương đối hoạt động đúng
os.chdir(SCRIPTS_DIR)
sys.path.insert(0, SCRIPTS_DIR)

from generate_complex_html import generate_complex_table
from render import html_to_image
from augment import augment_scan
from html_to_otsl import html_to_otsl_tokens

# ── Cấu hình ──────────────────────────────────────────────────────────────────
N_NEW_SAMPLES  = 100
DATA_DIR       = os.path.join(PROJECT_ROOT, "data")
ANNOTATIONS    = os.path.join(DATA_DIR, "annotations.json")
IMG_DIR        = os.path.join(DATA_DIR, "images")
IMG_AUG_DIR    = os.path.join(DATA_DIR, "images_aug")
LABEL_DIR      = os.path.join(DATA_DIR, "labels")


def main():
    # Tạo thư mục nếu chưa có
    for d in (IMG_DIR, IMG_AUG_DIR, LABEL_DIR):
        os.makedirs(d, exist_ok=True)

    # Đọc annotations hiện có, tìm ID lớn nhất
    if os.path.exists(ANNOTATIONS):
        with open(ANNOTATIONS, encoding="utf-8") as f:
            annotations = json.load(f)
        start_id = max(item["id"] for item in annotations) + 1
        print(f"Annotations hiện có: {len(annotations)} mẫu. ID mới bắt đầu từ: {start_id}")
    else:
        annotations = []
        start_id    = 0
        print("Không tìm thấy annotations.json, tạo mới.")

    new_entries = []
    errors      = []

    for i in tqdm(range(N_NEW_SAMPLES), desc="Sinh mẫu phức tạp"):
        sample_id = start_id + i

        # Đường dẫn dùng format giống create_dataset.py (relative từ scripts/)
        label_path    = f"../data/labels/{sample_id}.html"
        img_clean_path = f"../data/images/{sample_id}.png"
        img_aug_path   = f"../data/images_aug/{sample_id}.png"

        # Đường dẫn tuyệt đối để thao tác file
        label_abs     = os.path.join(LABEL_DIR,    f"{sample_id}.html")
        img_clean_abs = os.path.join(IMG_DIR,       f"{sample_id}.png")
        img_aug_abs   = os.path.join(IMG_AUG_DIR,   f"{sample_id}.png")

        try:
            # 1. Sinh HTML
            html = generate_complex_table()

            # 2. Lưu HTML label
            with open(label_abs, "w", encoding="utf-8") as f:
                f.write(html)

            # 3. Render HTML → ảnh sạch (render.py dùng os.path.abspath nên cần đúng CWD)
            html_to_image(html, img_clean_abs, width=1024, height=768)

            # 4. Augment → ảnh scan giả
            augment_scan(img_clean_abs, img_aug_abs)

            # 5. Chuyển HTML → OTSL tokens
            otsl_tokens = html_to_otsl_tokens(html)

            new_entries.append({
                "id":          sample_id,
                "image_clean": img_clean_path,
                "image_aug":   img_aug_path,
                "label_html":  label_path,
                "otsl_tokens": otsl_tokens,
                "complex":     True,          # flag để nhận biết mẫu phức tạp
            })

        except Exception as e:
            errors.append((sample_id, str(e)))
            print(f"\n[ERROR] sample {sample_id}: {e}")
            continue

    # Gộp và lưu annotations.json
    annotations.extend(new_entries)
    with open(ANNOTATIONS, "w", encoding="utf-8") as f:
        json.dump(annotations, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print(f"Hoàn thành!")
    print(f"  Mẫu mới thêm    : {len(new_entries)}")
    print(f"  Lỗi             : {len(errors)}")
    print(f"  Tổng annotations: {len(annotations)}")
    print(f"  Lưu tại         : {ANNOTATIONS}")

    if errors:
        print(f"\nDanh sách lỗi:")
        for sid, err in errors:
            print(f"  ID {sid}: {err}")


if __name__ == "__main__":
    main()
