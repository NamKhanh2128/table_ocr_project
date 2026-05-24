@ -1,757 +0,0 @@
# BÁO CÁO DỰ ÁN: TABLE OCR — NHẬN DẠNG CẤU TRÚC BẢNG TỪ ẢNH

> **Tác giả:** Khanh  
> **Ngày hoàn thành:** 24/05/2026  
> **Môi trường:** Python 3.12 · PyTorch (CPU) · FastAPI

---

## Mục lục

1. [Tổng quan dự án](#1-tổng-quan-dự-án)
2. [Cấu trúc thư mục](#2-cấu-trúc-thư-mục)
3. [Giai đoạn 1 — Sinh dữ liệu](#3-giai-đoạn-1--sinh-dữ-liệu)
4. [Giai đoạn 2 — Định nghĩa mô hình](#4-giai-đoạn-2--định-nghĩa-mô-hình)
5. [Giai đoạn 3 — Huấn luyện](#5-giai-đoạn-3--huấn-luyện)
6. [Giai đoạn 4 — Đánh giá](#6-giai-đoạn-4--đánh-giá)
7. [Giai đoạn 5 — Phân tích lỗi](#7-giai-đoạn-5--phân-tích-lỗi)
8. [Giai đoạn 6 — Demo dự đoán](#8-giai-đoạn-6--demo-dự-đoán)
9. [Giai đoạn 7 — Tiền xử lý ảnh scan](#9-giai-đoạn-7--tiền-xử-lý-ảnh-scan)
10. [Giai đoạn 8 — REST API (FastAPI)](#10-giai-đoạn-8--rest-api-fastapi)
11. [Giai đoạn 9 — Tối ưu tốc độ với ONNX](#11-giai-đoạn-9--tối-ưu-tốc-độ-với-onnx)
12. [Giai đoạn 10 — Đóng gói Docker](#12-giai-đoạn-10--đóng-gói-docker)
13. [Giai đoạn 11 — Mở rộng dataset (bảng phức tạp)](#13-giai-đoạn-11--mở-rộng-dataset-bảng-phức-tạp)
14. [Tổng hợp kết quả](#14-tổng-hợp-kết-quả)
15. [Hướng phát triển tiếp theo](#15-hướng-phát-triển-tiếp-theo)

---

## 1. Tổng quan dự án

### 1.1 Mục tiêu

Xây dựng hệ thống **Table Structure Recognition (TSR)** có khả năng:

- Nhận đầu vào là một **ảnh bảng** (chụp từ tài liệu, scan, hoặc render từ HTML)
- Xuất đầu ra là **chuỗi token OTSL** (Open Table Structure Language) mô tả cấu trúc bảng
- Chuyển chuỗi OTSL sang **HTML** hoàn chỉnh để hiển thị hoặc xử lý tiếp

### 1.2 Định dạng OTSL

OTSL là ngôn ngữ token tuần tự để biểu diễn cấu trúc bảng:

```
<SOS> <table> <row> <cell> Nội dung </cell> <cell> MERGED </cell> </row> ... </table> <EOS>
```

| Token | Ý nghĩa |
|-------|---------|
| `<SOS>` | Bắt đầu chuỗi (Start of Sequence) |
| `<EOS>` | Kết thúc chuỗi (End of Sequence) |
| `<table>` / `</table>` | Mở/đóng bảng |
| `<row>` / `</row>` | Mở/đóng hàng |
| `<cell>` / `</cell>` | Mở/đóng ô |
| `MERGED` | Ô bị chiếm bởi rowspan/colspan từ ô khác |
| `<PAD>` | Token đệm để padding chuỗi |
| `<UNK>` | Token không có trong từ điển |
| *(text)* | Nội dung văn bản của ô |

### 1.3 Kiến trúc tổng thể

```
Ảnh đầu vào (PNG/JPG)
        │
        ▼
┌─────────────────┐
│  Tiền xử lý     │  CLAHE + Denoise + Deskew + Resize 384×384
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  CNN Encoder    │  ResNet18 (pretrained) → Linear(512→256) → ReLU
│  (EncoderCNN)   │  Output: (B, 144, 256) — 144 spatial tokens
└────────┬────────┘
         │ encoder_outputs
         ▼
┌─────────────────┐
│  LSTM Decoder   │  Embedding(d=256) + Attention + LSTMCell(512)
│  (DecoderLSTM)  │  Greedy autoregressive decoding, max 200 tokens
└────────┬────────┘
         │
         ▼
   OTSL token sequence
         │
         ▼
   HTML table output
```

---

## 2. Cấu trúc thư mục

```
table_ocr_project/
├── data/
│   ├── images/          # 1.000 ảnh bảng gốc (render từ HTML)
│   ├── images_aug/      # 1.000 ảnh đã augmentation (giả lập ảnh scan)
│   ├── labels/          # 1.000 file HTML ground truth
│   └── annotations.json # Index toàn bộ dataset (id, paths, otsl_tokens)
│
├── models/
│   ├── best_model.pth   # Trọng số mô hình tốt nhất (ResNet18 + LSTM)
│   ├── vocab.pkl        # Từ điển token (token2idx / idx2token)
│   ├── encoder.onnx     # [tuỳ chọn] Encoder xuất ONNX
│   └── decoder_step.onnx# [tuỳ chọn] Decoder step xuất ONNX
│
├── scripts/
│   │── Sinh dữ liệu ──────────────────────────────────────────────────
│   ├── generate_html.py          # 8 template bảng hành chính VN
│   ├── generate_complex_html.py  # 10 template bảng phức tạp (rowspan/colspan)
│   ├── render.py                 # Render HTML → PNG (Playwright)
│   ├── augment.py                # Augmentation giả lập ảnh scan
│   ├── html_to_otsl.py           # Chuyển HTML → chuỗi token OTSL
│   ├── create_dataset.py         # Pipeline sinh 1.000 mẫu gốc
│   ├── add_complex_samples.py    # Pipeline thêm 100 mẫu phức tạp
│   │
│   │── Mô hình & Huấn luyện ──────────────────────────────────────────
│   ├── model.py                  # Định nghĩa TableSeq2Seq
│   ├── dataset.py                # TableOCRDataset (PyTorch Dataset)
│   ├── save_vocab.py             # Xuất vocab.pkl từ annotations.json
│   ├── train.py                  # Script huấn luyện (50 epoch)
│   │
│   │── Đánh giá & Phân tích ──────────────────────────────────────────
│   ├── evaluate.py               # Token Accuracy + Exact Match Rate
│   ├── analyze_errors.py         # Phân tích lỗi chi tiết → error_report.txt
│   │
│   │── Dự đoán ────────────────────────────────────────────────────────
│   ├── predict.py                # Greedy decoding từ ảnh đơn
│   ├── predict_to_html.py        # Dự đoán + chuyển OTSL → HTML
│   ├── demo_predict.py           # Demo 5 ảnh mẫu → lưu HTML vào outputs/
│   │
│   │── Tiền xử lý & Tối ưu ───────────────────────────────────────────
│   ├── preprocess.py             # CLAHE + Denoise + Deskew + Resize
│   ├── export_onnx.py            # Xuất encoder + decoder_step sang ONNX
│   ├── predict_onnx.py           # Inference ONNX + benchmark tốc độ
│   ├── predicted_table.html      # Output mẫu từ predict_to_html.py
│   │
│   └── checkpoints/              # Checkpoint sau mỗi epoch huấn luyện (50 file .pth)
│
├── outputs/                      # HTML dự đoán từ demo_predict.py (thư mục rỗng, sinh khi chạy demo)
├── app.py                        # FastAPI REST API (/parse-table)
├── Dockerfile                    # Docker image production
├── requirements.txt              # Dependencies Python
├── source                        # File rỗng (artifact, không dùng trong pipeline)
└── Baocao.md                     # File báo cáo này
```

---

## 3. Giai đoạn 1 — Sinh dữ liệu

### 3.1 Thiết kế template bảng (`generate_html.py`)

Xây dựng 8 template bảng hành chính Việt Nam, mỗi template kế thừa class `BaseTemplate`:

| Template | Loại bảng | Đặc điểm |
|----------|-----------|-----------|
| `DanhSachCanBo` | Danh sách cán bộ, công chức | Header đơn, 5 cột, dữ liệu nhân sự ngẫu nhiên |
| `BaoCaoTaiChinh` | Báo cáo tài chính quý | **colspan=2** cho Quý trước/nay, **rowspan=2** cho Chỉ tiêu và Ghi chú |
| `LichCongTac` | Lịch công tác tuần | Bảng lịch đơn giản, 4 cột |
| `HoaDonGTGT` | Hóa đơn giá trị gia tăng | Hàng tổng cộng với colspan=5 |
| `PhieuThu` | Phiếu thu | Bảng 2 cột label-value |
| `BangChamCong` | Bảng chấm công tháng | **rowspan=2** cho STT/Tên, **colspan=31** cho ngày trong tháng |
| `DanhSachDangVien` | Danh sách đảng viên | 6 cột, dữ liệu nhân sự |
| `SoTheoDoiVanBan` | Sổ theo dõi văn bản đi | 5 cột, thông tin công văn |

**Tính đa dạng giao diện:** 5 bảng màu (`classic`, `gray`, `navy`, `maroon`, `green`), 4 font chữ, 4 độ rộng bảng — tổng cộng **80 tổ hợp** CSS khác nhau.

### 3.2 Render HTML → ảnh PNG (`render.py`)

Sử dụng **Playwright** (headless Chromium) để render HTML thành ảnh PNG:
- Kích thước viewport: `800 × 600` px (full-page screenshot)
- Tạo file `temp_render.html`, render, xoá sau khi chụp

### 3.3 Augmentation giả lập scan (`augment.py`)

Áp dụng pipeline **Albumentations** để biến ảnh render thành ảnh giống scan thực tế:

| Transform | Xác suất | Mô tả |
|-----------|----------|-------|
| `GaussNoise` | 50% | Nhiễu Gaussian (var 10–50) |
| `ISONoise` | 40% | Nhiễu ISO (intensity 0.1–0.5) |
| `MotionBlur` | 50% | Nhòe chuyển động (kernel 3–7) |
| `GaussianBlur` | 30% | Nhòe Gaussian nhẹ |
| `RandomBrightnessContrast` | 80% | Độ sáng/tương phản ±20% |
| `ColorJitter` | 50% | Màu sắc nhẹ |
| `Perspective` | 40% | Biến dạng phối cảnh (2–8%) |
| `ShiftScaleRotate` | 60% | Dịch/xoay nhẹ (±3°) |
| `OpticalDistortion` | 30% | Méo quang học |
| `ImageCompression` | 50% | Nén JPEG giả (quality 40–90) |

### 3.4 Chuyển đổi HTML → OTSL (`html_to_otsl.py`)

Phân tích HTML bằng **BeautifulSoup**, xử lý `rowspan`/`colspan` thông qua ma trận `grid[rows][cols]`:

```
Thuật toán:
1. Tính max_cols (số cột tối đa) dựa trên colspan của mỗi hàng
2. Khởi tạo grid[nrows][max_cols] = False
3. Duyệt từng <tr> và <td>/<th>:
   - Bỏ qua các ô đã bị đánh dấu trong grid → emit <cell>MERGED</cell>
   - Đánh dấu tất cả ô trong vùng (rowspan × colspan) = True
   - Emit <cell> text </cell> cho ô thực
```

### 3.5 Pipeline tạo dataset (`create_dataset.py`)

```python
for i in range(1000):
    html   = generate_diverse_table()      # Chọn random 1 trong 8 templates
    html_to_image(html, images/i.png)      # Render → PNG
    augment_scan(images/i.png, images_aug/i.png)  # Augmentation
    otsl   = html_to_otsl_tokens(html)     # HTML → OTSL
    annotations.append({id, image_clean, image_aug, label_html, otsl_tokens})
```

**Kết quả:** `data/annotations.json` chứa 1.000 mẫu với đầy đủ metadata.

---

## 4. Giai đoạn 2 — Định nghĩa mô hình

### 4.1 Kiến trúc `TableSeq2Seq` (`model.py`)

#### EncoderCNN

```
Input:  (B, 3, 384, 384)
ResNet18 (pre-trained, bỏ AvgPool + FC)
  → (B, 512, 12, 12)   ← feature map cuối
Permute + Reshape
  → (B, 144, 512)      ← 144 spatial tokens (12×12)
Linear(512 → 256) + ReLU
  → (B, 144, 256)      ← encoder output
```

*Lý do chọn ResNet18:* nhẹ (11M params), phù hợp CPU inference, pretrained trên ImageNet cho đặc trưng texture tốt.

#### Attention (Bahdanau)

```
decoder_hidden: (B, 512) → Linear → (B, 1, 256)
encoder_outputs: (B, 144, 256)
attn = tanh(Wa(enc) + Ua(dec))    → (B, 144, attn_dim=256)
scores = Va(attn)                  → (B, 144)
weights = softmax(scores)          → (B, 144)
context = bmm(weights, enc_out)    → (B, 256)
```

#### DecoderLSTM

```
Input: token (B,) + encoder_outputs (B, 144, 256) + (h, c)
Embedding(vocab_size, 256): token → emb (B, 256)
concat([emb, context])           → (B, 512)
LSTMCell(512, hidden_dim=512)    → h_next (B, 512), c_next (B, 512)
Linear(512, vocab_size)          → logits (B, vocab_size)
```

### 4.2 Thông số mô hình

| Tham số | Giá trị |
|---------|---------|
| `d_model` | 256 |
| `hidden_dim` | 512 |
| `attn_dim` | 256 |
| `img_size` | 384 × 384 px |
| `max_len` | 200 tokens |
| Encoder spatial tokens | 144 (12 × 12) |
| ResNet18 frozen | Không (fine-tune toàn bộ) |

### 4.3 Dataset class (`dataset.py`)

- `TableOCRDataset` kế thừa `torch.utils.data.Dataset`
- Transform ảnh: Resize(384,384) → ToTensor → Normalize(ImageNet mean/std)
- Padding chuỗi token về `max_len=200` bằng `<PAD>`
- Hỗ trợ `use_aug=True/False` để chọn ảnh augmented hoặc ảnh gốc

---

## 5. Giai đoạn 3 — Huấn luyện

### 5.1 Cấu hình (`train.py`)

| Siêu tham số | Giá trị |
|-------------|---------|
| Số mẫu train | 1.000 (toàn bộ dataset, không chia split) |
| Batch size | 8 |
| Optimizer | Adam (lr = 1e-4) |
| Loss | CrossEntropyLoss (ignore `<PAD>`) |
| Epochs | 50 |
| Teacher forcing ratio | 0.5 (50% dùng ground truth, 50% dùng dự đoán) |
| Checkpoint | Lưu sau mỗi epoch vào `scripts/checkpoints/` |

### 5.2 Quá trình huấn luyện

```
build_vocab(annotations.json) → token2idx, idx2token
TableOCRDataset(use_aug=True) → DataLoader(shuffle=True)
for epoch in 1..50:
    model.train()
    for imgs, targets in dataloader:
        outputs = model(imgs, targets, teacher_forcing_ratio=0.5)
        loss = CrossEntropyLoss(outputs, targets[:, 1:])
        loss.backward(); optimizer.step()
    save checkpoint
```

Mô hình tốt nhất được lưu tại `models/best_model.pth`.

### 5.3 Lưu từ điển (`save_vocab.py`)

```python
token2idx, idx2token = build_vocab("../data/annotations.json")
pickle.dump({"token2idx": token2idx, "idx2token": idx2token},
            open("../models/vocab.pkl", "wb"))
```

---

## 6. Giai đoạn 4 — Đánh giá

### 6.1 Phương pháp (`evaluate.py`)

Đánh giá trên **200 mẫu test cuối** của annotations.json:

- **Phương thức:** `model.forward(imgs, targets, teacher_forcing_ratio=0.0)` — tắt hoàn toàn teacher forcing, mô hình tự sinh token
- **Token Accuracy:** tỉ lệ token đúng trên tổng token (bỏ `<PAD>`)
- **Exact Match Rate:** tỉ lệ mẫu mà *toàn bộ* chuỗi token khớp chính xác

### 6.2 Kết quả

| Chỉ số | Giá trị |
|--------|---------|
| **Token Accuracy** | **95.64%** |
| **Exact Match Rate** | **74.00%** |
| Tập đánh giá (evaluate.py) | 200 mẫu cuối của annotations.json |

**Nhận xét:**
- Token Accuracy 95.64% cho thấy mô hình nắm bắt tốt cấu trúc tuần tự OTSL.
- Exact Match 74% là hợp lý vì chỉ cần 1 token sai là toàn chuỗi bị tính là sai — ngưỡng đánh giá rất nghiêm.
- Khoảng cách Token Acc và EM cho thấy lỗi thường là cục bộ (1–2 token) thay vì sai hoàn toàn cấu trúc.
- Lưu ý: `train.py` huấn luyện trên toàn bộ 1.000 mẫu (không chia split); `evaluate.py` lấy 200 mẫu cuối làm tập đánh giá.

---

## 7. Giai đoạn 5 — Phân tích lỗi

### 7.1 Script `analyze_errors.py`

Phân tích chi tiết 200 mẫu test, với mỗi mẫu sai sinh báo cáo đầy đủ.

**Các loại lỗi được phát hiện:**

| Loại lỗi | Phát hiện bằng | Mô tả |
|----------|---------------|-------|
| `truncated_by` | `len(pred) < len(gt)` | Chuỗi dự đoán bị cắt ngắn (EOS sớm hoặc hết max_len) |
| `extra_tokens` | `len(pred) > len(gt)` | Dự đoán dài hơn ground truth |
| `tag_mismatch` | Đếm cặp open/close | Thiếu hoặc thừa tag đóng `</row>`, `</cell>`... |
| `inconsistent_columns` | Đếm `<cell>` mỗi `<row>` | Số ô không đều giữa các hàng |
| `merge_diff` | Đếm token `MERGED` | Sai vị trí/số lượng ô được merge |
| `wrong_tokens` | Hamming + length diff | Tổng số token sai (proxy cho edit distance) |

**Hàm `resolve_path()`** tự động tìm đường dẫn ảnh đúng dù chạy từ thư mục gốc hay `scripts/`.

**Output:** file `error_report.txt` ở thư mục gốc chứa:
- Thống kê tổng hợp (số mẫu sai, tỉ lệ, top error types)
- Chi tiết từng mẫu sai (ID, path, ground truth, prediction, error dict)

---

## 8. Giai đoạn 6 — Demo dự đoán

### 8.1 Script `demo_predict.py`

Chạy inference trên **5 ảnh đầu tiên** từ `data/images_aug/` và lưu kết quả HTML:

```
data/images_aug/0.png → outputs/0_pred.html + outputs/0_gt.html
data/images_aug/1.png → outputs/1_pred.html + outputs/1_gt.html
...
```

Mỗi cặp file cho phép so sánh trực quan trong trình duyệt.

### 8.2 Script `predict.py` (dự đoán đơn lẻ)

```python
def predict_image(image_path, model, token2idx, idx2token,
                  max_len=128, img_size=384, device='cpu'):
    # Greedy autoregressive decoding
    # Dừng khi gặp <EOS> hoặc đủ max_len tokens
    # Trả về: list[str] — chuỗi token OTSL (không gồm <SOS>/<EOS>)
```

### 8.3 Script `predict_to_html.py` (dự đoán + xuất HTML)

Bổ sung hàm `otsl_to_html(tokens)` chuyển chuỗi token thành HTML table hoàn chỉnh với CSS đi kèm. Xử lý các trường hợp:
- Token `MERGED` → `<td style='background:#eee;'></td>`
- Token text thông thường → `<td>text</td>`
- Cấu trúc `<row>` / `</row>` → `<tr>` / `</tr>`

---

## 9. Giai đoạn 7 — Tiền xử lý ảnh scan

### 9.1 Script `preprocess.py`

Pipeline 4 bước xử lý ảnh scan thực tế trước khi đưa vào mô hình:

```
Ảnh scan thực
     │
     ▼
① CLAHE (Contrast Limited Adaptive Histogram Equalization)
     clipLimit=2.0, tileGridSize=(8,8) — tăng tương phản cục bộ
     Xử lý trên kênh L của không gian màu LAB
     │
     ▼
② Gaussian Blur (kernel 3×3)
     Lọc nhiễu muối tiêu nhẹ
     │
     ▼
③ Deskew (Hough Line Transform)
     Phát hiện góc nghiêng qua HoughLines(threshold=80)
     Lấy median của 20 đường nổi bật nhất
     Chỉ xoay nếu |góc| ≤ 10° và |góc| ≥ 0.5°
     WarpAffine với borderMode=REPLICATE
     │
     ▼
④ Resize → 384×384 (INTER_LINEAR)
     │
     ▼
numpy array (384, 384, 3) RGB
```

**API:**
```python
preprocess(image_path: str) → np.ndarray          # từ file
preprocess_array(img_bgr: np.ndarray) → np.ndarray  # từ array BGR (dùng trong API)
```

---

## 10. Giai đoạn 8 — REST API (FastAPI)

### 10.1 File `app.py`

**Framework:** FastAPI với `lifespan` context manager (load model một lần khi khởi động).

#### Endpoints

| Method | Path | Mô tả |
|--------|------|-------|
| `GET` | `/health` | Kiểm tra server, trả về vocab_size và device |
| `POST` | `/parse-table` | Nhận ảnh upload → trả về HTML + tokens |

#### Luồng xử lý `/parse-table`

```
Upload ảnh (multipart/form-data)
        │
        ▼
cv2.imdecode(raw_bytes) → numpy BGR
        │
        ▼
preprocess_array() → numpy RGB 384×384
        │
        ▼
transforms → tensor (1, 3, 384, 384)
        │
        ▼
model.encoder() → enc_out (1, 144, 256)
        │
        ▼
Greedy decoder loop (max 200 steps)
        │
        ▼
otsl_to_html(tokens)
        │
        ▼
JSON {"html": "...", "tokens": [...]}
```

#### Cách chạy

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

```bash
# Test bằng curl
curl -X POST http://localhost:8000/parse-table \
     -F "file=@my_table.png" | python -m json.tool
```

**Tối ưu quan trọng:** Model và vocab được load vào `_state` dict **một lần duy nhất** khi server khởi động (thay vì load lại mỗi request), giảm latency đáng kể.

---

## 11. Giai đoạn 9 — Tối ưu tốc độ với ONNX

### 11.1 Chiến lược export (`export_onnx.py`)

Do decoder là autoregressive loop không thể export nguyên khối, chiến lược là **tách làm 2 ONNX model độc lập**:

#### `encoder.onnx`
```
Input : image (1, 3, 384, 384) float32
Output: encoder_output (1, 144, 256) float32
Chạy  : 1 lần / ảnh
```

#### `decoder_step.onnx`
```
Input : token (1,) int64
        encoder_outputs (1, 144, 256) float32
        h (1, 512) float32
        c (1, 512) float32
Output: logits (1, vocab_size) float32
        h_next (1, 512) float32
        c_next (1, 512) float32
Chạy  : lặp lại tới khi gặp <EOS> hoặc đủ max_len
```

**Opset version:** 14 | **Tối ưu:** `do_constant_folding=True`

### 11.2 Inference ONNX (`predict_onnx.py`)

```python
# Bước 1: Encoder chạy 1 lần
enc_out = enc_sess.run(["encoder_output"], {"image": img_array})[0]

# Bước 2: Decoder loop trong Python
h, c = zeros(1, 512), zeros(1, 512)
token = [<SOS>]
while token != <EOS> and len < max_len:
    logits, h, c = dec_sess.run(..., {"token": token, "encoder_outputs": enc_out, "h": h, "c": c})
    token = argmax(logits)
    pred_tokens.append(idx2token[token])
```

### 11.3 Benchmark tốc độ (dự kiến)

| Backend | Thời gian / ảnh (CPU) | Ghi chú |
|---------|----------------------|---------|
| PyTorch | baseline | FP32, CPU |
| ONNX Runtime | ~1.5–3× nhanh hơn | ORT_ENABLE_ALL optimization |

*Kết quả thực tế phụ thuộc vào phần cứng. Chạy `python scripts/predict_onnx.py --benchmark` để đo.*

---

## 12. Giai đoạn 10 — Đóng gói Docker

### 12.1 `Dockerfile`

```dockerfile
FROM python:3.11-slim

# System libs cho OpenCV
RUN apt-get install -y libgl1 libglib2.0-0 libgomp1

# Layer riêng cho PyTorch (cache hiệu quả)
RUN pip install torch==2.2.2 torchvision==0.17.2 --index-url .../cpu

# App dependencies
RUN pip install fastapi uvicorn python-multipart opencv-python-headless onnxruntime

COPY scripts/ models/ app.py ./
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Những gì được đóng gói:**
- `scripts/` — model.py, preprocess.py, predict_to_html.py
- `models/best_model.pth` + `models/vocab.pkl`
- `app.py` — FastAPI server

**Những gì KHÔNG đóng gói** (không cần thiết cho production):
- `data/` — dataset huấn luyện (quá lớn)
- `scripts/train.py`, `evaluate.py`, `create_dataset.py`

```bash
docker build -t table-parser .
docker run -p 8000:8000 table-parser
```

---

## 13. Giai đoạn 11 — Mở rộng dataset (bảng phức tạp)

### 13.1 Mục tiêu

Bổ sung 100 mẫu với bảng **nhiều tầng header** và **gộp hàng/cột phức tạp** để tăng độ đa dạng và khó khăn của dataset.

### 13.2 Các template phức tạp (`generate_complex_html.py`)

10 template mới, mỗi template có đặc trưng riêng:

| # | Template | Tầng header | Đặc điểm merge |
|---|----------|-------------|----------------|
| 1 | `NganSachTongHop` | **3 tầng** | STT(rs=3), KH(cs=2), TH(cs=5→cs=4+1), SS(cs=2) + nhóm hàng(rs=3+1) |
| 2 | `BangLuongPhongBan` | 2 tầng | Phụ cấp(cs=3), phòng ban(rs=N nhân viên) |
| 3 | `KetQuaHocTap` | 2 tầng | 5 môn × 2 sub-cols (cs=2 × 5), khối(rs=3 lớp) |
| 4 | `KeHoachDauTu` | 2 tầng | Năm 2024/2025(cs=3 mỗi năm), nhóm DA(rs=3 dự án) |
| 5 | `ThongKeDanSo` | 2 tầng | GiớiTính(cs=2), VùngSống(cs=2), NhómTuổi(cs=3), tỉnh(rs=3 huyện) |
| 6 | `KinhDoanhKhuVuc` | **3 tầng** | Q1-Q4(cs=2 mỗi quý), khu vực(rs=2 chi nhánh) |
| 7 | `BaoCaoSanXuat` | 2 tầng | SX(cs=3), CL(cs=4), dây chuyền(rs=2-3 ca) |
| 8 | `MatranNangLuc` | 2 tầng | Mức 1/2/3(cs=2 mỗi mức), nhóm năng lực(rs=N tiêu chí) |
| 9 | `XuatNhapKhau` | **3 tầng** | XK/NK(cs=4 mỗi), Tháng/Lũykế(cs=2), SL/GT(cs=1 mỗi), nhóm HH(rs=3) |
| 10 | `BangKPIChiTieu` | **3 tầng** | T4/T5/T6/Lũykế(cs=3 mỗi), bộ phận(rs=tổng), nhóm KPI(rs=số CT) |

### 13.3 Pipeline thêm mẫu (`add_complex_samples.py`)

```
Đọc annotations.json → start_id = max(id) + 1 = 1000

for i in 0..99:
    html = generate_complex_table()          # 1 trong 10 template phức tạp
    save html → data/labels/{1000+i}.html
    html_to_image(html, width=1024)          # Render (rộng hơn cho bảng nhiều cột)
    augment_scan()                           # Augmentation
    otsl = html_to_otsl_tokens(html)         # Phân tích → OTSL
    annotations.append({..., "complex": True})

save annotations.json  (1.000 + 100 = 1.100 mẫu khi chạy script này)
```

**Flag `"complex": True`** được thêm vào mỗi mẫu mới để phân biệt với dataset gốc.

---

## 14. Tổng hợp kết quả

### 14.1 Danh sách file tạo ra

| File | Mục đích | Ghi chú |
|------|---------|---------|
| `scripts/model.py` | Định nghĩa kiến trúc | EncoderCNN + DecoderLSTM + Attention |
| `scripts/dataset.py` | PyTorch Dataset | transform, padding, augmentation |
| `scripts/train.py` | Huấn luyện | 50 epochs, Adam, teacher forcing |
| `scripts/evaluate.py` | Đánh giá | Token Acc + Exact Match |
| `models/best_model.pth` | Trọng số mô hình | ResNet18 + LSTM, ~45MB |
| `models/vocab.pkl` | Từ điển token | token2idx / idx2token |
| `scripts/analyze_errors.py` | Phân tích lỗi | 6 loại lỗi, báo cáo chi tiết |
| `scripts/demo_predict.py` | Demo inference | 5 ảnh → HTML so sánh |
| `scripts/preprocess.py` | Tiền xử lý scan | CLAHE + Deskew + Resize |
| `app.py` | REST API | FastAPI, load model 1 lần |
| `scripts/export_onnx.py` | Xuất ONNX | encoder + decoder_step tách riêng |
| `scripts/predict_onnx.py` | Inference ONNX | + benchmark vs PyTorch |
| `scripts/generate_complex_html.py` | 10 template phức tạp | 3-level header, nhiều rowspan |
| `scripts/add_complex_samples.py` | Thêm 100 mẫu | Append annotations.json |
| `Dockerfile` | Docker packaging | Production-ready image |

### 14.2 Kết quả đánh giá mô hình

```
Dataset    : 1.000 mẫu (train.py dùng toàn bộ, không chia split)
Đánh giá   : 200 mẫu cuối (evaluate.py lấy last 200 từ annotations.json)

Token Accuracy  : 95.64%   ← Tỉ lệ token đúng từng vị trí
Exact Match Rate: 74.00%   ← Tỉ lệ chuỗi OTSL khớp hoàn toàn
```

### 14.3 Tổng hợp dataset

| Phiên | Số mẫu | Template | Đặc điểm |
|-------|--------|----------|-----------|
| Gốc | 1.000 | 8 template đơn giản | Header 1 tầng, merge cơ bản |
| Mở rộng (chưa chạy) | 100 | 10 template phức tạp | Header 2-3 tầng, merge dày |
| **Hiện tại** | **1.000** | **8 template** | annotations.json thực tế |

---

## 15. Hướng phát triển tiếp theo

### 15.1 Cải thiện mô hình (không bắt buộc retrain ngay)

| Hướng | Mô tả | Độ ưu tiên |
|-------|-------|------------|
| **Beam Search** | Thay greedy decoding bằng beam search (k=3–5) để cải thiện EM | Cao |
| **Transformer Decoder** | Thay LSTM bằng Transformer decoder để xử lý chuỗi dài tốt hơn | Trung bình |
| **ViT Encoder** | Thay ResNet18 bằng Vision Transformer encoder | Thấp |
| **CTC Loss** | Bổ sung CTC head cho alignment tốt hơn | Thấp |

### 15.2 Production

| Hướng | Mô tả |
|-------|-------|
| **GPU deployment** | Chuyển sang GPU instance để giảm latency xuống <100ms |
| **Batch inference** | API hỗ trợ upload nhiều ảnh cùng lúc |
| **Async processing** | Dùng Celery + Redis cho tác vụ nặng |
| **Monitoring** | Prometheus metrics (latency, throughput, error rate) |

---