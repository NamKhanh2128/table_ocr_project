import os
import json
from tqdm import tqdm
from generate_html import generate_diverse_table
from render import html_to_image
from augment import augment_scan
from html_to_otsl import html_to_otsl_tokens

def create_dataset(num_samples=1000, output_dir="../data"):
    os.makedirs(f"{output_dir}/images", exist_ok=True)
    os.makedirs(f"{output_dir}/images_aug", exist_ok=True)
    os.makedirs(f"{output_dir}/labels", exist_ok=True)

    annotations = []
    for i in tqdm(range(num_samples), desc="Sinh dữ liệu"):
        # Dùng template đa dạng mới
        html = generate_diverse_table()

        # Lưu HTML gốc
        label_path = f"{output_dir}/labels/{i}.html"
        with open(label_path, "w", encoding="utf-8") as f:
            f.write(html)

        # OTSL
        otsl_tokens = html_to_otsl_tokens(html)

        # Ảnh sạch
        img_clean_path = f"{output_dir}/images/{i}.png"
        html_to_image(html, img_clean_path)

        # Ảnh augment
        img_aug_path = f"{output_dir}/images_aug/{i}.png"
        augment_scan(img_clean_path, img_aug_path)

        annotations.append({
            "id": i,
            "image_clean": img_clean_path,
            "image_aug": img_aug_path,
            "label_html": label_path,
            "otsl_tokens": otsl_tokens
        })

    with open(f"{output_dir}/annotations.json", "w", encoding="utf-8") as f:
        json.dump(annotations, f, ensure_ascii=False, indent=2)

    print(f"Đã tạo {num_samples} mẫu trong {output_dir}")

if __name__ == "__main__":
    create_dataset(1000)   # Sinh 1000 mẫu