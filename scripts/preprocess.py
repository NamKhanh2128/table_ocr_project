"""
Tiền xử lý ảnh scan thực tế trước khi đưa vào mô hình.

Các bước:
  1. CLAHE  – tăng độ tương phản cục bộ (tốt cho ảnh scan mờ/không đều sáng)
  2. Gaussian blur – lọc nhiễu nhẹ
  3. Deskew – chỉnh nghiêng tự động bằng Hough Line Transform
  4. Resize – về IMG_SIZE × IMG_SIZE (phải khớp với img_size trong dataset.py)

API:
    preprocess(image_path)       → np.ndarray (H, W, 3) uint8 RGB
    preprocess_array(img_bgr)    → np.ndarray (H, W, 3) uint8 RGB  (nhận BGR array)
"""
import cv2
import numpy as np

IMG_SIZE   = 384   # phải khớp với img_size trong dataset.py / model training
MAX_ANGLE  = 10.0  # không chỉnh nếu góc > 10°, tránh xoay sai


# ── Public API ────────────────────────────────────────────────────────────────

def preprocess(image_path: str, target_size: int = IMG_SIZE) -> np.ndarray:
    """
    Đọc ảnh từ đường dẫn và tiền xử lý.
    Returns: numpy array (H, W, 3) uint8 RGB.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Không đọc được ảnh: {image_path}")
    return _pipeline(img, target_size)


def preprocess_array(img_bgr: np.ndarray, target_size: int = IMG_SIZE) -> np.ndarray:
    """
    Tiền xử lý từ numpy array BGR (ví dụ: từ cv2.imdecode khi nhận bytes qua API).
    Returns: numpy array (H, W, 3) uint8 RGB.
    """
    if img_bgr is None or img_bgr.size == 0:
        raise ValueError("Input image array rỗng hoặc None.")
    return _pipeline(img_bgr, target_size)


# ── Internal pipeline ─────────────────────────────────────────────────────────

def _pipeline(img_bgr: np.ndarray, target_size: int) -> np.ndarray:
    img = _clahe(img_bgr)
    img = cv2.GaussianBlur(img, (3, 3), 0)
    img = _deskew(img)
    img = cv2.resize(img, (target_size, target_size),
                     interpolation=cv2.INTER_LINEAR)
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def _clahe(img_bgr: np.ndarray) -> np.ndarray:
    """CLAHE trên kênh L của không gian màu LAB."""
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    return cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)


def _deskew(img_bgr: np.ndarray) -> np.ndarray:
    """
    Phát hiện góc nghiêng bằng Hough Line Transform và xoay chỉnh.
    Bỏ qua nếu góc phát hiện > MAX_ANGLE (tránh xoay sai với ảnh phức tạp).
    """
    gray   = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    thresh = cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 11, 2,
    )
    lines = cv2.HoughLines(thresh, 1, np.pi / 180, threshold=80)
    if lines is None:
        return img_bgr

    angles = []
    for line in lines[:20]:
        rho, theta = line[0]
        angle = np.degrees(theta) - 90
        if abs(angle) <= MAX_ANGLE:
            angles.append(angle)

    if not angles:
        return img_bgr

    median_angle = float(np.median(angles))
    if abs(median_angle) < 0.5:   # góc quá nhỏ, không cần chỉnh
        return img_bgr

    h, w   = img_bgr.shape[:2]
    center = (w // 2, h // 2)
    M      = cv2.getRotationMatrix2D(center, median_angle, 1.0)
    return cv2.warpAffine(
        img_bgr, M, (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    )


# ── CLI test ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Dùng: python preprocess.py <đường_dẫn_ảnh>")
        sys.exit(1)

    img_path = sys.argv[1]
    result   = preprocess(img_path)
    out_path = img_path.replace(".", "_preprocessed.", 1)
    # Lưu lại để kiểm tra (lưu BGR)
    cv2.imwrite(out_path, cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
    print(f"Đã lưu ảnh tiền xử lý: {out_path}  shape={result.shape}")
