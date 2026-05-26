"""
generate_html_merged.py
=======================
Gộp tất cả các file generate_html*.py thành một.

Gồm 3 nhóm generator:
  A) AdvancedTableGenerator  – bảng dữ liệu thực tế, merge ngẫu nhiên/header/column/row/complex
  B) SimpleTableGenerator    – bảng đơn giản, random rowspan/colspan vị trí start/middle/end
  C) Các template bảng nghiệp vụ phức tạp (ngân sách, lương, học tập, đầu tư xây dựng,
     dân số, doanh thu khu vực, sản xuất, ma trận năng lực, xuất-nhập khẩu, KPI) –
     đa tầng header, rowspan nhóm, dữ liệu giả thực tế.

Tất cả HTML chỉ chứa <table> thuần, KHÔNG có tiêu đề/h3/banner.
"""

import random

# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 1: HẰNG SỐ DÙNG CHUNG
# ═══════════════════════════════════════════════════════════════════════════════

COLOR_PALETTES = {
    "classic":   {"header_bg": "#ffffff", "header_text": "#000000", "border": "#000000", "row_even": "#ffffff", "row_odd": "#ffffff"},
    "gray":      {"header_bg": "#f2f2f2", "header_text": "#000000", "border": "#666666", "row_even": "#ffffff", "row_odd": "#f9f9f9"},
    "navy":      {"header_bg": "#1f4e79", "header_text": "#ffffff", "border": "#1f4e79", "row_even": "#ffffff", "row_odd": "#eef3f8"},
    "maroon":    {"header_bg": "#8b0000", "header_text": "#ffffff", "border": "#8b0000", "row_even": "#ffffff", "row_odd": "#fdf2f2"},
    "green":     {"header_bg": "#2e5c31", "header_text": "#ffffff", "border": "#2e5c31", "row_even": "#ffffff", "row_odd": "#f0f7f0"},
    "teal":      {"header_bg": "#006666", "header_text": "#ffffff", "border": "#006666", "row_even": "#ffffff", "row_odd": "#e6f2f2"},
    "purple":    {"header_bg": "#663399", "header_text": "#ffffff", "border": "#663399", "row_even": "#ffffff", "row_odd": "#f3e6ff"},
    "blue":      {"header_bg": "#003366", "header_text": "#ffffff", "border": "#003366", "row_even": "#ffffff", "row_odd": "#e6f0ff"},
    "orange":    {"header_bg": "#ff8c00", "header_text": "#ffffff", "border": "#ff8c00", "row_even": "#ffffff", "row_odd": "#fff5ee"},
    "crimson":   {"header_bg": "#dc143c", "header_text": "#ffffff", "border": "#dc143c", "row_even": "#ffffff", "row_odd": "#ffe4e1"},
    "forest":    {"header_bg": "#228b22", "header_text": "#ffffff", "border": "#228b22", "row_even": "#ffffff", "row_odd": "#f0fff0"},
    "steelblue": {"header_bg": "#4682b4", "header_text": "#ffffff", "border": "#4682b4", "row_even": "#ffffff", "row_odd": "#f0f8ff"},
    "indigo":    {"header_bg": "#4b0082", "header_text": "#ffffff", "border": "#4b0082", "row_even": "#ffffff", "row_odd": "#f0e6ff"},
    "darkred":   {"header_bg": "#8b0000", "header_text": "#ffffff", "border": "#8b0000", "row_even": "#ffffff", "row_odd": "#fff0f5"},
    "seagreen":  {"header_bg": "#2e8b57", "header_text": "#ffffff", "border": "#2e8b57", "row_even": "#ffffff", "row_odd": "#f0fff0"},
    "slate":     {"header_bg": "#708090", "header_text": "#ffffff", "border": "#708090", "row_even": "#ffffff", "row_odd": "#f8f8ff"},
    "chocolate": {"header_bg": "#d2691e", "header_text": "#ffffff", "border": "#d2691e", "row_even": "#ffffff", "row_odd": "#fff8f5"},
    "darkgreen": {"header_bg": "#006400", "header_text": "#ffffff", "border": "#006400", "row_even": "#ffffff", "row_odd": "#f0fff4"},
}

FONT_FAMILIES = [
    "'Times New Roman', serif",
    "'Arial', sans-serif",
    "'Tahoma', sans-serif",
    "'Verdana', sans-serif",
    "'Georgia', serif",
    "'Courier New', monospace",
]

# ── Dữ liệu nghiệp vụ ─────────────────────────────────────────────────────────
NAMES = [
    "Nguyễn Văn An", "Trần Thị Bích", "Lê Văn Cường", "Phạm Thị Dung",
    "Hoàng Văn Em", "Đỗ Thị Fương", "Bùi Văn Giang", "Vũ Thị Hà",
    "Đinh Văn Inh", "Phan Thị Kim", "Tô Văn Long", "Mai Thị My",
    "Ngô Văn Nam", "Lý Thị Oanh", "Trịnh Văn Phúc", "Dương Thị Quỳnh",
    "Nguyễn Văn A", "Trần Thị B", "Lê Văn C", "Phạm Thị D",
    "Hoàng Văn E", "Ngô Thị F", "Đỗ Văn G", "Bùi Thị H",
    "Vũ Văn I", "Dương Thị K", "Phan Văn L", "Trương Thị M",
    "Tạ Văn N", "Tô Thị O", "Đinh Văn P",
]

CITIES = ["Hà Nội", "TP HCM", "Đà Nẵng", "Hải Phòng", "Cần Thơ", "Nha Trang", "Quảng Ninh", "Hải Dương"]
STREETS = ["Đại Cồ Việt", "Trần Hưng Đạo", "Nguyễn Huệ", "Quang Trung", "Bà Triệu", "Chu Văn An"]

PRODUCTS = [
    "Laptop Dell", "HP ProBook", "MacBook Air", "Asus VivoBook", "Lenovo ThinkPad",
    "Máy in Canon", "Máy scan Xerox", "Router TP-Link", "Switch Cisco", "Camera Logitech",
    "Bàn phím Corsair", "Chuột Razer", "Màn hình LG", "Loa JBL", "Tai nghe Sony",
]

DEPARTMENTS = [
    "Phòng IT", "Phòng Kinh doanh", "Phòng Nhân sự", "Phòng Kế toán", "Phòng Hành chính",
    "Bộ phận Bán hàng", "Bộ phận Kỹ thuật", "Bộ phận Chất lượng", "Bộ phận Hỗ trợ",
]

STATUSES = ["Hoàn thành", "Đang xử lý", "Chờ duyệt", "Từ chối", "Hủy bỏ", "Tạm dừng"]

TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Hải Phòng", "Cần Thơ"]
HUYEN = [
    ["Ba Đình", "Đống Đa", "Hoàn Kiếm"],
    ["Quận 1", "Quận 3", "Quận 7"],
    ["Hải Châu", "Thanh Khê", "Sơn Trà"],
    ["Hồng Bàng", "Lê Chân", "Ngô Quyền"],
    ["Ninh Kiều", "Bình Thủy", "Cái Răng"],
]
PROVINCES = list(zip(TINH, HUYEN))


# ── Helper dữ liệu ngẫu nhiên ─────────────────────────────────────────────────
def rm(lo=100, hi=9999):
    """Random số (có dấu phẩy)."""
    return f"{random.randint(lo, hi):,}"

def rp(lo=60.0, hi=115.0):
    """Random phần trăm."""
    return f"{random.uniform(lo, hi):.1f}%"

def fmt_num(n):
    return f"{n:,}"


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 2: CSS BUILDER
# ═══════════════════════════════════════════════════════════════════════════════

def build_css(palette_key, font, font_size, width):
    p = COLOR_PALETTES[palette_key]
    return f"""<style>
table {{border-collapse: collapse; width: {width}; font-family: {font}; font-size: {font_size}px;}}
th, td {{border: 1px solid {p['border']}; padding: 5px 8px; vertical-align: middle;}}
th {{background-color: {p['header_bg']}; color: {p['header_text']}; font-weight: bold; text-align: center;}}
td {{background-color: {p['row_even']};}}
tr:nth-child(even) td {{background-color: {p['row_odd']};}}
.text-right {{text-align: right;}}
.text-center {{text-align: center;}}
.text-bold {{font-weight: bold;}}
</style>"""

def wrap_html(table_html, palette_key=None, font=None, font_size=None, width=None):
    """Bọc table trong HTML đầy đủ, KHÔNG có tiêu đề/banner."""
    if palette_key is None:
        palette_key = random.choice(list(COLOR_PALETTES.keys()))
    if font is None:
        font = random.choice(FONT_FAMILIES)
    if font_size is None:
        font_size = random.choice([9, 10, 11, 12, 13])
    if width is None:
        width = random.choice(["100%", "95%", "90%", "85%"])
    css = build_css(palette_key, font, font_size, width)
    return f"<html><head><meta charset='UTF-8'>{css}</head><body>{table_html}</body></html>"


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 3: MERGE ENGINE – occupancy map đảm bảo hợp quy chuẩn HTML
# ═══════════════════════════════════════════════════════════════════════════════

class MergeGrid:
    """
    Quản lý lưới ô bảng với occupancy map chính xác.

    Mỗi ô (r, c) gồm:
      - rowspan / colspan : kích thước span (mặc định 1)
      - content           : nội dung hiển thị
      - owner             : (r0, c0) chủ sở hữu của ô gộp; None nếu chính nó

    `occupied[r][c] = True` khi ô đã bị chiếm bởi span của ô khác
    (tức là ô đó sẽ KHÔNG được render ra HTML).

    Quy tắc hợp lệ:
      Để merge (r, c) với rowspan=rs, colspan=cs:
        - r+rs-1 < n_rows  và  c+cs-1 < n_cols
        - Tất cả (i, j) trong [r, r+rs) × [c, c+cs) đều occupied=False
        - rs > 1 hoặc cs > 1  (không cho merge 1×1)
    """

    def __init__(self, n_rows: int, n_cols: int):
        self.n_rows = n_rows
        self.n_cols = n_cols
        # Ma trận ô
        self.cells = [
            [
                {"rowspan": 1, "colspan": 1, "content": "", "owner": None}
                for c in range(n_cols)
            ]
            for r in range(n_rows)
        ]
        # Occupancy map: True = đã bị chiếm
        self.occupied = [[False] * n_cols for _ in range(n_rows)]

    # ── Kiểm tra và thực hiện merge ──────────────────────────────────────────
    def can_merge(self, r: int, c: int, rs: int, cs: int) -> bool:
        """Trả về True nếu vùng (r,c)→(r+rs-1, c+cs-1) hoàn toàn trống."""
        if rs < 1 or cs < 1:
            return False
        if rs == 1 and cs == 1:
            return False  # không merge 1×1
        if r + rs > self.n_rows or c + cs > self.n_cols:
            return False
        return all(
            not self.occupied[i][j]
            for i in range(r, r + rs)
            for j in range(c, c + cs)
        )

    def do_merge(self, r: int, c: int, rs: int, cs: int) -> bool:
        """Thực hiện merge; trả về True nếu thành công."""
        if not self.can_merge(r, c, rs, cs):
            return False
        self.cells[r][c]["rowspan"] = rs
        self.cells[r][c]["colspan"] = cs
        # Đánh dấu tất cả ô bị chiếm (trừ ô chủ)
        for i in range(r, r + rs):
            for j in range(c, c + cs):
                self.occupied[i][j] = True
                if i != r or j != c:
                    self.cells[i][j]["owner"] = (r, c)
        return True

    # ── Sinh merge ngẫu nhiên theo các chiến lược ─────────────────────────────
    def apply_merges(self, strategy: str = "random", count: int = 6,
                     max_rs: int = 5, max_cs: int = 5):
        """
        Áp dụng `count` lần thử merge theo chiến lược cho trước.

        strategy:
          "any"     – vị trí bất kỳ trong toàn bảng
          "random"  – vị trí bất kỳ (alias cho "any")
          "header"  – ưu tiên hàng đầu và gộp theo chiều ngang
          "column"  – ưu tiên gộp theo chiều dọc (rowspan)
          "row"     – ưu tiên gộp theo chiều ngang (colspan)
          "complex" – kết hợp cả chiều dọc và ngang, số lần thử nhiều hơn
          "corner"  – ưu tiên 4 góc của bảng
          "center"  – ưu tiên vùng giữa bảng
          "diagonal"– thử dọc theo đường chéo
        """
        R, C = self.n_rows, self.n_cols
        attempts = count * 6  # số lần thử tối đa để đạt `count` lần merge

        def rand_pos(strategy):
            """Trả về (r, c, rs, cs) theo chiến lược."""
            if strategy in ("any", "random"):
                r = random.randint(0, R - 1)
                c = random.randint(0, C - 1)
                rs = random.randint(2, max(2, min(max_rs, R - r)))
                cs = random.randint(2, max(2, min(max_cs, C - c)))
                # Thỉnh thoảng chỉ merge 1 chiều
                if random.random() < 0.35:
                    rs = 1
                if random.random() < 0.35:
                    cs = 1
                if rs == 1 and cs == 1:
                    rs = 2  # đảm bảo ít nhất 1 chiều > 1

            elif strategy == "header":
                r = random.randint(0, max(0, R // 4))
                c = random.randint(0, C - 2)
                rs = random.randint(1, min(2, R - r))
                cs = random.randint(2, min(max_cs, C - c))

            elif strategy == "column":
                r = random.randint(0, R - 2)
                c = random.randint(0, C - 1)
                rs = random.randint(2, min(max_rs, R - r))
                cs = random.randint(1, min(3, C - c))

            elif strategy == "row":
                r = random.randint(0, R - 1)
                c = random.randint(0, C - 2)
                rs = random.randint(1, min(3, R - r))
                cs = random.randint(2, min(max_cs, C - c))

            elif strategy == "complex":
                r = random.randint(0, R - 1)
                c = random.randint(0, C - 1)
                rs = random.randint(2, min(max_rs, max(2, R - r)))
                cs = random.randint(2, min(max_cs, max(2, C - c)))

            elif strategy == "corner":
                # Chọn ngẫu nhiên 1 trong 4 góc
                corner = random.choice(["tl", "tr", "bl", "br"])
                if corner == "tl":
                    r = random.randint(0, max(0, R // 3))
                    c = random.randint(0, max(0, C // 3))
                elif corner == "tr":
                    r = random.randint(0, max(0, R // 3))
                    c = random.randint(max(0, 2 * C // 3), C - 1)
                elif corner == "bl":
                    r = random.randint(max(0, 2 * R // 3), R - 1)
                    c = random.randint(0, max(0, C // 3))
                else:
                    r = random.randint(max(0, 2 * R // 3), R - 1)
                    c = random.randint(max(0, 2 * C // 3), C - 1)
                rs = random.randint(1, min(max_rs, max(1, R - r)))
                cs = random.randint(1, min(max_cs, max(1, C - c)))
                if rs == 1 and cs == 1:
                    rs = 2

            elif strategy == "center":
                r = random.randint(max(0, R // 4), min(R - 1, 3 * R // 4))
                c = random.randint(max(0, C // 4), min(C - 1, 3 * C // 4))
                rs = random.randint(1, min(max_rs, max(1, R - r)))
                cs = random.randint(1, min(max_cs, max(1, C - c)))
                if rs == 1 and cs == 1:
                    cs = 2

            elif strategy == "diagonal":
                idx = random.randint(0, min(R, C) - 1)
                r, c = min(idx, R - 1), min(idx, C - 1)
                rs = random.randint(1, min(3, max(1, R - r)))
                cs = random.randint(1, min(3, max(1, C - c)))
                if rs == 1 and cs == 1:
                    rs = 2

            else:  # fallback
                r = random.randint(0, R - 1)
                c = random.randint(0, C - 1)
                rs = random.randint(1, min(max_rs, max(1, R - r)))
                cs = random.randint(1, min(max_cs, max(1, C - c)))
                if rs == 1 and cs == 1:
                    rs = 2

            return r, c, rs, cs

        merged = 0
        for _ in range(attempts):
            if merged >= count:
                break
            r, c, rs, cs = rand_pos(strategy)
            if self.do_merge(r, c, rs, cs):
                merged += 1

    # ── Render sang HTML ──────────────────────────────────────────────────────
    def to_html(self, use_th_row0: bool = True) -> str:
        """Chuyển grid sang HTML <table>...</table>."""
        html = "<table>"
        for r in range(self.n_rows):
            html += "<tr>"
            for c in range(self.n_cols):
                if self.occupied[r][c] and self.cells[r][c]["owner"] is not None:
                    # Ô bị chiếm bởi span của ô khác → không render
                    continue
                cell = self.cells[r][c]
                rs = cell["rowspan"]
                cs = cell["colspan"]
                rs_attr = f" rowspan='{rs}'" if rs > 1 else ""
                cs_attr = f" colspan='{cs}'" if cs > 1 else ""
                tag = "th" if (use_th_row0 and r == 0) else "td"
                html += f"<{tag}{rs_attr}{cs_attr}>{cell['content']}</{tag}>"
            html += "</tr>"
        html += "</table>"
        return html


# ── Hàm tiện ích tạo MergeGrid với dữ liệu thực tế ──────────────────────────
_HEADER_POOL = [
    "Tên", "Mã số", "Địa chỉ", "Giá (VNĐ)", "Số lượng",
    "Trạng thái", "Chi tiết", "Phòng ban", "Sản phẩm", "Ngày",
    "Ghi chú", "Loại", "Nhóm", "Khu vực", "Cấp độ",
    "Mã hàng", "Đơn vị", "Tỉ lệ", "Kết quả", "Xếp hạng",
]

_DATA_POOL_FN = [
    lambda: random.choice(NAMES),
    lambda: random.choice(DEPARTMENTS),
    lambda: f"{random.randint(1, 999)} {random.choice(STREETS)}, {random.choice(CITIES)}",
    lambda: f"{random.randint(100_000, 99_999_999):,} VNĐ",
    lambda: str(random.randint(1, 500)),
    lambda: random.choice(STATUSES),
    lambda: random.choice(PRODUCTS),
    lambda: f"2025-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
    lambda: f"ID-{random.randint(1000, 9999)}",
    lambda: random.choice(["Cao", "Trung bình", "Thấp", "Bình thường", "Ưu tiên"]),
    lambda: f"{random.uniform(60, 115):.1f}%",
    lambda: f"{random.randint(1, 100)}/{random.randint(100, 200)}",
]


def _fill_real_data(grid: MergeGrid):
    """Điền nội dung thực tế vào MergeGrid."""
    used_headers: list = []
    for r in range(grid.n_rows):
        for c in range(grid.n_cols):
            cell = grid.cells[r][c]
            # Chỉ điền nội dung vào ô chủ (không bị chiếm bởi span khác)
            if cell["owner"] is not None:
                continue
            if r == 0:
                # Hàng đầu = header
                h = random.choice(_HEADER_POOL)
                # Tránh trùng header trong cùng hàng
                tries = 0
                while h in used_headers and tries < 10:
                    h = random.choice(_HEADER_POOL)
                    tries += 1
                used_headers.append(h)
                cell["content"] = h
            else:
                cell["content"] = random.choice(_DATA_POOL_FN)()


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 3B: ADVANCED TABLE GENERATOR – sử dụng MergeGrid
# ═══════════════════════════════════════════════════════════════════════════════

class AdvancedTableGenerator:
    """
    Sinh bảng với dữ liệu thực tế (tên, địa chỉ, sản phẩm, trạng thái…)
    và 5 chiến lược merge: random / header / column / row / complex.
    """

    """
    Sinh bảng với dữ liệu thực tế (tên, địa chỉ, sản phẩm, trạng thái…)
    và nhiều chiến lược merge hợp quy chuẩn HTML.
    Sử dụng MergeGrid để đảm bảo không có ô bị chiếm trùng lặp.
    """

    # Danh sách chiến lược phong phú hơn
    STRATEGIES = ["any", "random", "header", "column", "row",
                  "complex", "corner", "center", "diagonal"]

    def __init__(self):
        self.palette = random.choice(list(COLOR_PALETTES.keys()))
        self.font = random.choice(FONT_FAMILIES)
        self.font_size = random.choice([9, 10, 11, 12])
        self.width = random.choice(["100%", "95%", "90%", "85%"])

    def generate(self, n_rows: int, n_cols: int,
                 merge_strategy: str = "any",
                 merge_count: int | None = None) -> str:
        n_rows = max(2, min(50, n_rows))
        n_cols = max(2, min(15, n_cols))

        # Số lần merge tuỳ kích thước bảng
        if merge_count is None:
            merge_count = random.randint(
                max(2, (n_rows * n_cols) // 12),
                max(4, (n_rows * n_cols) // 5),
            )

        mg = MergeGrid(n_rows, n_cols)
        mg.apply_merges(
            strategy=merge_strategy,
            count=merge_count,
            max_rs=min(6, n_rows),
            max_cs=min(6, n_cols),
        )
        _fill_real_data(mg)
        table_html = mg.to_html(use_th_row0=True)
        return wrap_html(table_html, self.palette, self.font, self.font_size, self.width)


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 4: SIMPLE TABLE GENERATOR – nội dung R{r}C{c}, dùng MergeGrid
# ═══════════════════════════════════════════════════════════════════════════════

class SimpleTableGenerator:
    """
    Sinh bảng với nội dung đơn giản (nhãn R{r}C{c}).
    Vẫn dùng MergeGrid để đảm bảo merge hoàn toàn hợp lệ.
    Chiến lược có thể là bất kỳ chiến lược nào trong MergeGrid.apply_merges.
    """

    def __init__(self):
        self.palette = random.choice(list(COLOR_PALETTES.keys()))
        self.font = random.choice(FONT_FAMILIES)
        self.font_size = random.choice([10, 11, 12, 13])
        self.width = random.choice(["100%", "95%", "90%", "85%"])

    def generate(self, n_rows: int, n_cols: int, merge_count: int = 3,
                 strategy: str | None = None) -> str:
        n_rows = max(1, min(50, n_rows))
        n_cols = max(1, min(15, n_cols))

        if strategy is None:
            strategy = random.choice(["any", "corner", "center", "diagonal",
                                      "column", "row", "header"])

        mg = MergeGrid(n_rows, n_cols)
        if n_rows > 1 and n_cols > 1 and random.random() < 0.90:
            mg.apply_merges(strategy=strategy, count=merge_count,
                            max_rs=min(5, n_rows), max_cs=min(5, n_cols))

        # Điền nhãn R{r}C{c}
        for r in range(n_rows):
            for c in range(n_cols):
                if mg.cells[r][c]["owner"] is None:
                    mg.cells[r][c]["content"] = f"R{r}C{c}"

        table_html = mg.to_html(use_th_row0=False)
        return wrap_html(table_html, self.palette, self.font, self.font_size, self.width)


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 5: BASE CLASS CHO BẢNG NGHIỆP VỤ
# ═══════════════════════════════════════════════════════════════════════════════

class BaseTemplate:
    """
    Lớp cơ sở cho các bảng nghiệp vụ phức tạp.
    Gọi cls().generate() để lấy HTML đầy đủ (chỉ có <table>, không có tiêu đề).
    """

    def build_table(self) -> str:
        """Override trong lớp con – trả về đoạn HTML chứa <table>...</table>."""
        raise NotImplementedError

    def generate(self) -> str:
        palette_key = random.choice(list(COLOR_PALETTES.keys()))
        font = random.choice(FONT_FAMILIES)
        font_size = random.choice([10, 11, 12])
        width = random.choice(["100%", "95%"])
        table_html = self.build_table()
        # Bỏ các thẻ <h3> nếu lớp con có chèn vào
        import re
        table_html = re.sub(r"<h[1-6][^>]*>.*?</h[1-6]>", "", table_html, flags=re.IGNORECASE | re.DOTALL)
        return wrap_html(table_html, palette_key, font, font_size, width)


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 6: CÁC TEMPLATE NGHIỆP VỤ PHỨC TẠP (10 bảng)
# ═══════════════════════════════════════════════════════════════════════════════

# ── Template B1: Báo cáo ngân sách tổng hợp ──────────────────────────────────
class NganSachTongHop(BaseTemplate):
    """3 tầng header, rowspan nhóm, 12 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='3'>STT</th>"
                 "<th rowspan='3'>Chỉ tiêu</th>"
                 "<th colspan='2'>Kế hoạch</th>"
                 "<th colspan='5'>Thực hiện</th>"
                 "<th colspan='2'>So sánh (%)</th>"
                 "<th rowspan='3'>Ghi chú</th>"
                 "</tr>")
        html += ("<tr>"
                 "<th rowspan='2'>Năm trước</th>"
                 "<th rowspan='2'>Năm nay</th>"
                 "<th colspan='4'>Theo quý</th>"
                 "<th rowspan='2'>Cộng</th>"
                 "<th rowspan='2'>So KH</th>"
                 "<th rowspan='2'>So CK</th>"
                 "</tr>")
        html += "<tr><th>Quý I</th><th>Quý II</th><th>Quý III</th><th>Quý IV</th></tr>"
        html += "</thead><tbody>"

        groups = [
            ("I",   "Thu ngân sách nhà nước",
             [("1.", "Thu nội địa"), ("2.", "Thu từ dầu thô"), ("3.", "Thu xuất nhập khẩu"),
              ("4.", "Thu viện trợ"), ("5.", "Thu khác")]),
            ("II",  "Chi ngân sách nhà nước",
             [("1.", "Chi đầu tư phát triển"), ("2.", "Chi thường xuyên"),
              ("3.", "Chi trả nợ"), ("4.", "Chi dự phòng")]),
            ("III", "Bội chi / Thặng dư",
             [("1.", "Vay trong nước"), ("2.", "Vay nước ngoài"), ("3.", "Phát hành trái phiếu")]),
        ]

        def data_row(label, bold=False):
            cols = [rm(500, 8000), rm(600, 9000),
                    rm(100, 2000), rm(150, 2500), rm(120, 2200), rm(130, 2400),
                    rm(500, 9000), rp(85, 115), rp(90, 120), ""]
            s = " class='text-bold'" if bold else ""
            return "".join(f"<td{s}>{c}</td>" for c in [label] + cols)

        for stt, group_name, items in groups:
            n = len(items)
            html += (f"<tr><td rowspan='{n+1}' class='text-center text-bold'>{stt}</td>"
                     f"{data_row(group_name, True)}</tr>")
            for sub_stt, sub_name in items:
                html += f"<tr>{data_row(sub_name)}</tr>"

        html += "</tbody></table>"
        return html


# ── Template B2: Bảng lương theo phòng ban ───────────────────────────────────
class BangLuongPhongBan(BaseTemplate):
    """2 tầng header, rowspan phòng ban, 13 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='2'>Phòng ban</th>"
                 "<th rowspan='2'>STT</th>"
                 "<th rowspan='2'>Họ và tên</th>"
                 "<th rowspan='2'>Chức danh</th>"
                 "<th rowspan='2'>Lương CB<br/>(đồng)</th>"
                 "<th colspan='3'>Phụ cấp</th>"
                 "<th rowspan='2'>Tổng PC</th>"
                 "<th rowspan='2'>Thưởng</th>"
                 "<th rowspan='2'>Tổng TN</th>"
                 "<th rowspan='2'>Thuế TNCN</th>"
                 "<th rowspan='2'>Thực lĩnh</th>"
                 "</tr>")
        html += "<tr><th>Chức vụ</th><th>Thâm niên</th><th>Độc hại</th></tr>"
        html += "</thead><tbody>"

        dept_data = [
            ("Phòng Kế hoạch",  ["Trưởng phòng", "Phó phòng", "Chuyên viên", "Nhân viên"], 4),
            ("Phòng Tài chính", ["Kế toán trưởng", "Kế toán viên", "Thủ quỹ"], 3),
            ("Phòng Kỹ thuật",  ["Trưởng phòng", "Kỹ sư cao cấp", "Kỹ sư", "Kỹ thuật viên"], 4),
            ("Phòng Hành chính",["Trưởng phòng", "Văn thư", "Lái xe", "Bảo vệ"], 4),
        ]

        stt_global = 1
        for dept_name, roles, n_people in dept_data:
            people = random.sample(NAMES, min(n_people, len(NAMES)))
            html += f"<tr><td rowspan='{n_people}' class='text-bold'>{dept_name}</td>"
            for i, (person, role) in enumerate(zip(people, roles)):
                lcb   = random.randint(5_000_000, 18_000_000)
                pc_cv = random.randint(300_000, 3_000_000)
                pc_tn = random.randint(100_000, 800_000)
                pc_dh = random.randint(0, 500_000)
                tong_pc   = pc_cv + pc_tn + pc_dh
                thuong    = random.randint(0, 2_000_000)
                tong_tn   = lcb + tong_pc + thuong
                thue      = int(tong_tn * random.uniform(0.05, 0.15))
                thuc_linh = tong_tn - thue
                row = (f"<td class='text-center'>{stt_global}</td>"
                       f"<td>{person}</td><td>{role}</td>"
                       f"<td class='text-right'>{fmt_num(lcb)}</td>"
                       f"<td class='text-right'>{fmt_num(pc_cv)}</td>"
                       f"<td class='text-right'>{fmt_num(pc_tn)}</td>"
                       f"<td class='text-right'>{fmt_num(pc_dh)}</td>"
                       f"<td class='text-right'>{fmt_num(tong_pc)}</td>"
                       f"<td class='text-right'>{fmt_num(thuong)}</td>"
                       f"<td class='text-right text-bold'>{fmt_num(tong_tn)}</td>"
                       f"<td class='text-right'>{fmt_num(thue)}</td>"
                       f"<td class='text-right text-bold'>{fmt_num(thuc_linh)}</td>")
                html += (row + "</tr>") if i == 0 else f"<tr>{row}</tr>"
                stt_global += 1
        html += "</tbody></table>"
        return html


# ── Template B3: Kết quả học tập toàn trường ─────────────────────────────────
class KetQuaHocTap(BaseTemplate):
    """2 tầng header, rowspan khối lớp, 13 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='2'>Khối</th>"
                 "<th rowspan='2'>Lớp</th>"
                 "<th rowspan='2'>Số HS</th>"
                 "<th colspan='2'>Toán</th>"
                 "<th colspan='2'>Ngữ văn</th>"
                 "<th colspan='2'>Tiếng Anh</th>"
                 "<th colspan='2'>Khoa học TN</th>"
                 "<th colspan='2'>Khoa học XH</th>"
                 "<th rowspan='2'>Hạnh kiểm TB</th>"
                 "</tr>")
        html += "<tr>" + "<th>ĐTB</th><th>Xếp loại</th>" * 5 + "</tr>"
        html += "</thead><tbody>"

        blocks = {
            10: ["10A1", "10A2", "10A3", "10A4"],
            11: ["11A1", "11B1", "11C1", "11D1"],
            12: ["12A1", "12A2", "12B1", "12B2"],
        }
        for khoi, lops in blocks.items():
            html += f"<tr><td rowspan='{len(lops)}' class='text-center text-bold'>{khoi}</td>"
            for j, lop in enumerate(lops):
                hs = random.randint(30, 45)
                cells = (f"<td class='text-center'>{lop}</td>"
                         f"<td class='text-center'>{hs}</td>")
                for _ in range(5):
                    dtb = round(random.uniform(5.0, 9.5), 1)
                    xl = ("Giỏi" if dtb >= 8 else
                          "Khá" if dtb >= 6.5 else
                          "TB Khá" if dtb >= 5.0 else "Trung bình")
                    cells += (f"<td class='text-center'>{dtb}</td>"
                              f"<td class='text-center'>{xl}</td>")
                hk = random.choice(["Tốt", "Khá", "Trung bình"])
                cells += f"<td class='text-center'>{hk}</td>"
                html += (cells + "</tr>") if j == 0 else f"<tr>{cells}</tr>"
        html += "</tbody></table>"
        return html


# ── Template B4: Kế hoạch đầu tư xây dựng ───────────────────────────────────
class KeHoachDauTu(BaseTemplate):
    """2 tầng header, rowspan nhóm dự án, 11 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='2'>Nhóm dự án</th>"
                 "<th rowspan='2'>Tên dự án</th>"
                 "<th rowspan='2'>Địa điểm</th>"
                 "<th rowspan='2'>Tổng mức đầu tư<br/>(triệu đồng)</th>"
                 "<th colspan='3'>Năm 2024</th>"
                 "<th colspan='3'>Năm 2025</th>"
                 "<th rowspan='2'>Trạng thái</th>"
                 "</tr>")
        html += ("<tr>"
                 "<th>KH vốn</th><th>Giải ngân</th><th>Tỉ lệ%</th>"
                 "<th>KH vốn</th><th>Giải ngân</th><th>Tỉ lệ%</th>"
                 "</tr>")
        html += "</thead><tbody>"

        groups = [
            ("Nhóm A – Giao thông", [
                ("Đường tỉnh lộ 7", "Tỉnh Bình Dương", (15000, 2000, 1850, 3000, 2100)),
                ("Cầu vượt nút Bình Phước", "TP. HCM", (45000, 5000, 4200, 8000, 7500)),
                ("Mở rộng QL1A đoạn km45-km60", "Đồng Nai", (30000, 4000, 3800, 6000, 5500)),
                ("Hầm chui Ngã tư Vũng Tàu", "BR-VT", (22000, 3000, 2700, 5000, 4500)),
            ]),
            ("Nhóm B – Thủy lợi", [
                ("Hồ chứa nước Suối Vàng", "Lâm Đồng", (20000, 3000, 2700, 4500, 4000)),
                ("Kè bờ sông Vàm Cỏ Tây", "Long An", (12000, 1500, 1400, 2000, 1800)),
                ("Trạm bơm tưới tiêu vùng A", "Tiền Giang", (8000, 1200, 1100, 1500, 1350)),
            ]),
            ("Nhóm C – Trường học, y tế", [
                ("Trường THPT Nguyễn Du", "Đắk Lắk", (25000, 3500, 3200, 5000, 4800)),
                ("Bệnh viện đa khoa 500 giường", "Nghệ An", (80000, 10000, 8500, 15000, 14000)),
                ("Trung tâm y tế huyện Bảo Lâm", "Lâm Đồng", (10000, 1500, 1300, 2000, 1900)),
            ]),
        ]

        tt_list = ["Đang thi công", "Hoàn thành", "Khởi công mới", "Chuẩn bị ĐT"]
        for group_name, projects in groups:
            n = len(projects)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{group_name}</td>"
            for k, (ten, dia, nums) in enumerate(projects):
                tong, kh24, gn24, kh25, gn25 = nums
                tl24 = f"{gn24/kh24*100:.1f}%"
                tl25 = f"{gn25/kh25*100:.1f}%"
                tt = random.choice(tt_list)
                row = (f"<td>{ten}</td>"
                       f"<td class='text-center'>{dia}</td>"
                       f"<td class='text-right'>{tong:,}</td>"
                       f"<td class='text-right'>{kh24:,}</td>"
                       f"<td class='text-right'>{gn24:,}</td>"
                       f"<td class='text-center'>{tl24}</td>"
                       f"<td class='text-right'>{kh25:,}</td>"
                       f"<td class='text-right'>{gn25:,}</td>"
                       f"<td class='text-center'>{tl25}</td>"
                       f"<td class='text-center'>{tt}</td>")
                html += (row + "</tr>") if k == 0 else f"<tr>{row}</tr>"
        html += "</tbody></table>"
        return html


# ── Template B5: Thống kê dân số ─────────────────────────────────────────────
class ThongKeDanSo(BaseTemplate):
    """2 tầng header, rowspan tỉnh/thành, 10 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='2'>Tỉnh / Thành phố</th>"
                 "<th rowspan='2'>Huyện / Quận</th>"
                 "<th rowspan='2'>Tổng dân số</th>"
                 "<th colspan='2'>Phân theo giới tính</th>"
                 "<th colspan='2'>Phân theo vùng sống</th>"
                 "<th colspan='3'>Phân theo nhóm tuổi</th>"
                 "</tr>")
        html += ("<tr>"
                 "<th>Nam</th><th>Nữ</th>"
                 "<th>Thành thị</th><th>Nông thôn</th>"
                 "<th>&lt; 15 tuổi</th><th>15–60 tuổi</th><th>&gt; 60 tuổi</th>"
                 "</tr>")
        html += "</thead><tbody>"

        for tinh, huyen_list in random.sample(PROVINCES, len(PROVINCES)):
            n = len(huyen_list)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{tinh}</td>"
            for j, huyen in enumerate(huyen_list):
                ds  = random.randint(80_000, 500_000)
                nam = int(ds * random.uniform(0.48, 0.52))
                nu  = ds - nam
                tt  = int(ds * random.uniform(0.25, 0.80))
                nt  = ds - tt
                d0  = int(ds * random.uniform(0.15, 0.22))
                d60 = int(ds * random.uniform(0.08, 0.15))
                d15 = ds - d0 - d60
                row = (f"<td>{huyen}</td>"
                       f"<td class='text-right'>{ds:,}</td>"
                       f"<td class='text-right'>{nam:,}</td>"
                       f"<td class='text-right'>{nu:,}</td>"
                       f"<td class='text-right'>{tt:,}</td>"
                       f"<td class='text-right'>{nt:,}</td>"
                       f"<td class='text-right'>{d0:,}</td>"
                       f"<td class='text-right'>{d15:,}</td>"
                       f"<td class='text-right'>{d60:,}</td>")
                html += (row + "</tr>") if j == 0 else f"<tr>{row}</tr>"
        html += "</tbody></table>"
        return html


# ── Template B6: Doanh thu theo khu vực ──────────────────────────────────────
class KinhDoanhKhuVuc(BaseTemplate):
    """3 tầng header, rowspan khu vực, 12 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='3'>Khu vực</th>"
                 "<th rowspan='3'>Chi nhánh</th>"
                 "<th colspan='8'>Doanh thu theo quý (Triệu đồng)</th>"
                 "<th rowspan='3'>Tổng cả năm</th>"
                 "<th rowspan='3'>Tăng trưởng<br/>so cùng kỳ</th>"
                 "</tr>")
        html += ("<tr>"
                 "<th colspan='2'>Quý I</th>"
                 "<th colspan='2'>Quý II</th>"
                 "<th colspan='2'>Quý III</th>"
                 "<th colspan='2'>Quý IV</th>"
                 "</tr>")
        html += "<tr>" + "<th>KH</th><th>TH</th>" * 4 + "</tr>"
        html += "</thead><tbody>"

        regions = [
            ("Miền Bắc",   ["CN Hà Nội", "CN Hải Phòng", "CN Quảng Ninh"]),
            ("Miền Trung", ["CN Đà Nẵng", "CN Huế", "CN Vinh"]),
            ("Miền Nam",   ["CN TP.HCM", "CN Cần Thơ", "CN Đồng Nai"]),
        ]
        for khu_vuc, branches in regions:
            n = len(branches)
            html += f"<tr><td rowspan='{n}' class='text-bold text-center'>{khu_vuc}</td>"
            for j, branch in enumerate(branches):
                quarters = []
                tong_th = 0
                for _ in range(4):
                    kh = random.randint(800, 4000)
                    th = int(kh * random.uniform(0.80, 1.20))
                    quarters += [f"{kh:,}", f"<b>{th:,}</b>"]
                    tong_th += th
                tang = rp(88, 120)
                row = (f"<td>{branch}</td>"
                       + "".join(f"<td class='text-right'>{q}</td>" for q in quarters)
                       + f"<td class='text-right text-bold'>{tong_th:,}</td>"
                       + f"<td class='text-center'>{tang}</td>")
                html += (row + "</tr>") if j == 0 else f"<tr>{row}</tr>"
        html += "</tbody></table>"
        return html


# ── Template B7: Báo cáo sản xuất + chất lượng ───────────────────────────────
class BaoCaoSanXuat(BaseTemplate):
    """2 tầng header, rowspan dây chuyền, 11 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='2'>Dây chuyền</th>"
                 "<th rowspan='2'>Ca SX</th>"
                 "<th rowspan='2'>SL kế hoạch<br/>(sản phẩm)</th>"
                 "<th colspan='3'>Kết quả sản xuất</th>"
                 "<th colspan='4'>Chất lượng sản phẩm</th>"
                 "<th rowspan='2'>Đánh giá KPI</th>"
                 "</tr>")
        html += ("<tr>"
                 "<th>Đạt KH</th><th>Vượt KH</th><th>Hụt KH</th>"
                 "<th>Đạt tiêu chuẩn</th><th>Lỗi nhẹ</th><th>Hỏng</th><th>Tỉ lệ lỗi%</th>"
                 "</tr>")
        html += "</thead><tbody>"

        lines = [
            ("Dây chuyền A1", ["Ca 1", "Ca 2", "Ca 3"]),
            ("Dây chuyền B2", ["Ca 1", "Ca 2"]),
            ("Dây chuyền C3", ["Ca 1", "Ca 2", "Ca 3"]),
            ("Dây chuyền D4", ["Ca 1", "Ca 2"]),
            ("Dây chuyền E5", ["Ca 1", "Ca 2", "Ca 3"]),
        ]
        for dc_name, cas in lines:
            n = len(cas)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{dc_name}</td>"
            for j, ca in enumerate(cas):
                kh      = random.randint(500, 1500)
                dat     = int(kh * random.uniform(0.85, 1.05))
                vuot    = max(0, dat - kh)
                hut     = max(0, kh - dat)
                dat_sl  = int(kh * random.uniform(0.88, 0.99))
                loi_nhe = int(kh * random.uniform(0.01, 0.05))
                hong    = int(kh * random.uniform(0.001, 0.02))
                tl_loi  = f"{(loi_nhe + hong) / kh * 100:.2f}%"
                kpi     = "Đạt" if hut == 0 and (loi_nhe + hong) / kh < 0.05 else "Chưa đạt"
                kpi_s   = " style='color:green'" if kpi == "Đạt" else " style='color:red'"
                row = (f"<td class='text-center'>{ca}</td>"
                       f"<td class='text-center'>{kh:,}</td>"
                       f"<td class='text-center'>{dat:,}</td>"
                       f"<td class='text-center'>{vuot:,}</td>"
                       f"<td class='text-center'>{hut:,}</td>"
                       f"<td class='text-center'>{dat_sl:,}</td>"
                       f"<td class='text-center'>{loi_nhe:,}</td>"
                       f"<td class='text-center'>{hong:,}</td>"
                       f"<td class='text-center'>{tl_loi}</td>"
                       f"<td class='text-center'{kpi_s}>{kpi}</td>")
                html += (row + "</tr>") if j == 0 else f"<tr>{row}</tr>"
        html += "</tbody></table>"
        return html


# ── Template B8: Ma trận năng lực nhân viên ──────────────────────────────────
class MatranNangLuc(BaseTemplate):
    """2 tầng header, rowspan nhóm tiêu chí, 10 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='2'>Nhóm năng lực</th>"
                 "<th rowspan='2'>Tiêu chí</th>"
                 "<th rowspan='2'>Mô tả</th>"
                 "<th colspan='2'>Mức 1 (1–2 điểm)</th>"
                 "<th colspan='2'>Mức 2 (3–4 điểm)</th>"
                 "<th colspan='2'>Mức 3 (5 điểm)</th>"
                 "<th rowspan='2'>Điểm tối đa</th>"
                 "</tr>")
        html += ("<tr>"
                 "<th>Chưa đạt</th><th>Cơ bản</th>"
                 "<th>Trung bình</th><th>Khá</th>"
                 "<th>Tốt</th><th>Xuất sắc</th>"
                 "</tr>")
        html += "</thead><tbody>"

        groups = [
            ("Năng lực chuyên môn", [
                ("Kiến thức nghề",    "Nắm vững kiến thức chuyên ngành",
                 "Thiếu cơ bản", "Biết cơ bản", "Áp dụng được", "Thành thạo", "Sáng tạo", "Chuyên gia"),
                ("Kỹ năng thực hành", "Khả năng thực hiện công việc",
                 "Cần hướng dẫn", "Làm được", "Độc lập", "Hiệu quả", "Tối ưu", "Dẫn dắt"),
                ("Cập nhật kiến thức","Chủ động học hỏi, cập nhật",
                 "Không cập nhật", "Thỉnh thoảng", "Định kỳ", "Chủ động", "Chia sẻ", "Nghiên cứu"),
            ]),
            ("Kỹ năng mềm", [
                ("Giao tiếp",         "Khả năng trình bày, lắng nghe",
                 "Khó giao tiếp", "Cơ bản", "Rõ ràng", "Thuyết phục", "Xuất sắc", "Truyền cảm hứng"),
                ("Làm việc nhóm",     "Hợp tác, hỗ trợ đồng nghiệp",
                 "Cá nhân", "Ít hợp tác", "Hợp tác được", "Tích cực", "Dẫn dắt", "Xây dựng team"),
                ("Quản lý thời gian", "Ưu tiên, hoàn thành đúng hạn",
                 "Thường trễ", "Đôi khi trễ", "Đúng hạn", "Trước hạn", "Tối ưu hóa", "Mentor"),
            ]),
            ("Thái độ & Cam kết", [
                ("Trách nhiệm",        "Hoàn thành nhiệm vụ được giao",
                 "Né tránh", "Làm đủ", "Chủ động", "Vượt mong đợi", "Gương mẫu", "Lan tỏa"),
                ("Đạo đức nghề nghiệp","Trung thực, minh bạch",
                 "Vi phạm", "Đôi khi", "Cơ bản", "Tốt", "Mẫu mực", "Hình mẫu"),
            ]),
        ]
        for group_name, criteria in groups:
            n = len(criteria)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{group_name}</td>"
            for j, (tc, mo_ta, *levels) in enumerate(criteria):
                diem = random.choice([4, 5])
                row = (f"<td>{tc}</td>"
                       f"<td style='font-size:11px'>{mo_ta}</td>"
                       + "".join(f"<td style='font-size:10px'>{lv}</td>" for lv in levels)
                       + f"<td class='text-center text-bold'>{diem}</td>")
                html += (row + "</tr>") if j == 0 else f"<tr>{row}</tr>"
        html += "</tbody></table>"
        return html


# ── Template B9: Xuất nhập khẩu ──────────────────────────────────────────────
class XuatNhapKhau(BaseTemplate):
    """3 tầng header, rowspan nhóm hàng hoá, 11 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='3'>Nhóm hàng hóa</th>"
                 "<th rowspan='3'>Tên hàng hóa</th>"
                 "<th colspan='4'>Xuất khẩu</th>"
                 "<th colspan='4'>Nhập khẩu</th>"
                 "<th rowspan='3'>Cân đối<br/>(XK–NK)</th>"
                 "</tr>")
        html += ("<tr>"
                 "<th colspan='2'>Tháng này</th>"
                 "<th colspan='2'>Lũy kế từ đầu năm</th>"
                 "<th colspan='2'>Tháng này</th>"
                 "<th colspan='2'>Lũy kế từ đầu năm</th>"
                 "</tr>")
        html += ("<tr>"
                 + "<th>Số lượng<br/>(tấn)</th><th>Giá trị<br/>(nghìn USD)</th>" * 4
                 + "</tr>")
        html += "</thead><tbody>"

        groups = [
            ("Nông – Lâm – Thuỷ sản", ["Gạo xuất khẩu", "Cà phê nhân", "Tôm đông lạnh", "Gỗ chế biến"]),
            ("Công nghiệp chế biến",  ["Dệt may – giày dép", "Điện tử – linh kiện", "Máy móc thiết bị"]),
            ("Khoáng sản – Năng lượng",["Than đá", "Dầu thô", "Quặng sắt", "Khí tự nhiên"]),
        ]
        for group_name, items in groups:
            n = len(items)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{group_name}</td>"
            for j, item_name in enumerate(items):
                xk_sl_t  = random.randint(500, 50_000)
                xk_gt_t  = random.randint(200, 5_000)
                xk_sl_lk = xk_sl_t * random.randint(4, 6)
                xk_gt_lk = xk_gt_t * random.randint(4, 6)
                nk_sl_t  = random.randint(100, 40_000)
                nk_gt_t  = random.randint(100, 4_000)
                nk_sl_lk = nk_sl_t * random.randint(4, 6)
                nk_gt_lk = nk_gt_t * random.randint(4, 6)
                can_doi  = xk_gt_lk - nk_gt_lk
                color    = "color:green" if can_doi >= 0 else "color:red"
                row = (f"<td>{item_name}</td>"
                       f"<td class='text-right'>{xk_sl_t:,}</td>"
                       f"<td class='text-right'>{xk_gt_t:,}</td>"
                       f"<td class='text-right'>{xk_sl_lk:,}</td>"
                       f"<td class='text-right'>{xk_gt_lk:,}</td>"
                       f"<td class='text-right'>{nk_sl_t:,}</td>"
                       f"<td class='text-right'>{nk_gt_t:,}</td>"
                       f"<td class='text-right'>{nk_sl_lk:,}</td>"
                       f"<td class='text-right'>{nk_gt_lk:,}</td>"
                       f"<td class='text-right' style='{color}'>{can_doi:,}</td>")
                html += (row + "</tr>") if j == 0 else f"<tr>{row}</tr>"
        html += "</tbody></table>"
        return html


# ── Template B10: KPI đa chiều ────────────────────────────────────────────────
class BangKPIChiTieu(BaseTemplate):
    """3 tầng header, rowspan bộ phận + nhóm, 18 cột."""

    def build_table(self):
        html = "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='3'>Bộ phận</th>"
                 "<th rowspan='3'>Nhóm chỉ tiêu</th>"
                 "<th rowspan='3'>Chỉ tiêu đánh giá</th>"
                 "<th rowspan='3'>Đơn vị</th>"
                 "<th rowspan='3'>Trọng số</th>"
                 "<th colspan='3'>Tháng 4</th>"
                 "<th colspan='3'>Tháng 5</th>"
                 "<th colspan='3'>Tháng 6</th>"
                 "<th colspan='3'>Lũy kế Q2</th>"
                 "<th rowspan='3'>Điểm KPI</th>"
                 "</tr>")
        html += "<tr>" + "<th>Mục tiêu</th><th>Thực hiện</th><th>Tỉ lệ%</th>" * 4 + "</tr>"
        html += "</thead><tbody>"

        dept_data = [
            ("Kinh doanh", [
                ("Doanh thu",    [("Doanh thu bán hàng", "Tỷ đ", "15%"),
                                  ("Số khách hàng mới",  "KH",   "10%")]),
                ("Chăm sóc KH", [("Tỉ lệ hài lòng KH",  "%",    "10%"),
                                  ("Thời gian phản hồi",  "Giờ",  "5%")]),
            ]),
            ("Kỹ thuật", [
                ("Vận hành",    [("Uptime hệ thống",      "%",    "15%"),
                                  ("SLA giải quyết sự cố","Giờ",  "10%")]),
                ("Chất lượng",  [("Tỉ lệ lỗi sản phẩm",  "%",    "10%"),
                                  ("CSAT nội bộ",          "Điểm", "5%")]),
            ]),
            ("Nhân sự", [
                ("Tuyển dụng",  [("Tỉ lệ lấp đầy vị trí","%" ,   "8%"),
                                  ("Thời gian tuyển dụng", "Ngày", "7%")]),
            ]),
        ]

        for dept_name, groups in dept_data:
            dept_rows = sum(len(items) for _, items in groups)
            first_dept = True
            for group_name, items in groups:
                n_items = len(items)
                first_group = True
                for j, (chi_tieu, unit, weight) in enumerate(items):
                    row_start = ""
                    if first_dept:
                        row_start += f"<td rowspan='{dept_rows}' class='text-bold'>{dept_name}</td>"
                        first_dept = False
                    if first_group:
                        row_start += f"<td rowspan='{n_items}'>{group_name}</td>"
                        first_group = False
                    cells = ""
                    lk_kh = lk_th = 0
                    for _ in range(3):
                        kh = random.randint(80, 500)
                        th = int(kh * random.uniform(0.75, 1.25))
                        tl = f"{th/kh*100:.0f}%"
                        lk_kh += kh; lk_th += th
                        cells += (f"<td class='text-right'>{kh:,}</td>"
                                  f"<td class='text-right'>{th:,}</td>"
                                  f"<td class='text-center'>{tl}</td>")
                    lk_tl = f"{lk_th/lk_kh*100:.0f}%"
                    cells += (f"<td class='text-right'>{lk_kh:,}</td>"
                               f"<td class='text-right text-bold'>{lk_th:,}</td>"
                               f"<td class='text-center'>{lk_tl}</td>")
                    kpi_score = round(lk_th / lk_kh * float(weight.strip('%')), 1)
                    cells += f"<td class='text-center text-bold'>{kpi_score}</td>"
                    html += (f"<tr>{row_start}"
                             f"<td>{chi_tieu}</td>"
                             f"<td class='text-center'>{unit}</td>"
                             f"<td class='text-center'>{weight}</td>"
                             f"{cells}</tr>")

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 7: TEMPLATE FUNCTIONS – 50+ từ AdvancedTableGenerator
# ═══════════════════════════════════════════════════════════════════════════════

def _adv(r, c, s): return AdvancedTableGenerator().generate(r, c, s)
def _sim(r, c, m): return SimpleTableGenerator().generate(r, c, m)

# Advanced templates (50 biến thể)
def adv_t1():  return _adv(5,  8,  "any")
def adv_t2():  return _adv(10, 6,  "header")
def adv_t3():  return _adv(15, 8,  "column")
def adv_t4():  return _adv(3,  15, "row")
def adv_t5():  return _adv(20, 3,  "complex")
def adv_t6():  return _adv(8,  12, "any")
def adv_t7():  return _adv(6,  9,  "corner")
def adv_t8():  return _adv(12, 7,  "center")
def adv_t9():  return _adv(4,  14, "diagonal")
def adv_t10(): return _adv(18, 5,  "complex")
def adv_t11(): return _adv(7,  11, "any")
def adv_t12(): return _adv(25, 4,  "header")
def adv_t13(): return _adv(9,  9,  "column")
def adv_t14(): return _adv(5,  15, "row")
def adv_t15(): return _adv(30, 3,  "complex")
def adv_t16(): return _adv(11, 6,  "any")
def adv_t17(): return _adv(6,  10, "corner")
def adv_t18(): return _adv(16, 7,  "center")
def adv_t19(): return _adv(8,  13, "diagonal")
def adv_t20(): return _adv(35, 5,  "complex")
def adv_t21(): return _adv(4,  6,  "any")
def adv_t22(): return _adv(14, 8,  "header")
def adv_t23(): return _adv(10, 5,  "column")
def adv_t24(): return _adv(7,  12, "row")
def adv_t25(): return _adv(22, 4,  "complex")
def adv_t26(): return _adv(6,  7,  "any")
def adv_t27(): return _adv(13, 9,  "corner")
def adv_t28(): return _adv(8,  11, "center")
def adv_t29(): return _adv(5,  14, "diagonal")
def adv_t30(): return _adv(28, 6,  "complex")
def adv_t31(): return _adv(9,  8,  "any")
def adv_t32(): return _adv(12, 5,  "header")
def adv_t33(): return _adv(11, 7,  "column")
def adv_t34(): return _adv(6,  13, "row")
def adv_t35(): return _adv(32, 4,  "complex")
def adv_t36(): return _adv(3,  9,  "any")
def adv_t37(): return _adv(16, 6,  "corner")
def adv_t38(): return _adv(7,  10, "center")
def adv_t39(): return _adv(4,  15, "diagonal")
def adv_t40(): return _adv(40, 5,  "complex")
def adv_t41(): return _adv(10, 8,  "any")
def adv_t42(): return _adv(11, 7,  "corner")
def adv_t43(): return _adv(9,  6,  "center")
def adv_t44(): return _adv(8,  12, "diagonal")
def adv_t45(): return _adv(26, 5,  "complex")
def adv_t46(): return _adv(5,  10, "any")
def adv_t47(): return _adv(15, 8,  "header")
def adv_t48(): return _adv(10, 9,  "column")
def adv_t49(): return _adv(7,  11, "row")
def adv_t50(): return _adv(45, 4,  "complex")

# Simple templates (20 biến thể)
def sim_t1():  return _sim(random.randint(3, 8),   random.randint(5, 10),  1)
def sim_t2():  return _sim(random.randint(8, 15),  random.randint(4, 7),   2)
def sim_t3():  return _sim(random.randint(12, 20), random.randint(6, 10),  2)
def sim_t4():  return _sim(random.randint(2, 5),   random.randint(12, 15), 3)
def sim_t5():  return _sim(random.randint(15, 25), random.randint(1, 4),   4)
def sim_t6():  return _sim(random.randint(6, 12),  random.randint(10, 15), 2)
def sim_t7():  return _sim(random.randint(4, 8),   random.randint(7, 11),  2)
def sim_t8():  return _sim(random.randint(10, 18), random.randint(5, 9),   3)
def sim_t9():  return _sim(random.randint(3, 6),   random.randint(12, 15), 3)
def sim_t10(): return _sim(random.randint(15, 25), random.randint(4, 6),   4)
def sim_t11(): return _sim(random.randint(5, 10),  random.randint(9, 13),  2)
def sim_t12(): return _sim(random.randint(20, 30), random.randint(3, 5),   3)
def sim_t13(): return _sim(random.randint(7, 12),  random.randint(7, 12),  2)
def sim_t14(): return _sim(random.randint(3, 7),   random.randint(13, 15), 2)
def sim_t15(): return _sim(random.randint(25, 35), random.randint(2, 4),   4)
def sim_t16(): return _sim(random.randint(9, 14),  random.randint(5, 8),   2)
def sim_t17(): return _sim(random.randint(4, 8),   random.randint(8, 12),  2)
def sim_t18(): return _sim(random.randint(12, 20), random.randint(6, 9),   3)
def sim_t19(): return _sim(random.randint(6, 11),  random.randint(11, 15), 3)
def sim_t20(): return _sim(random.randint(30, 45), random.randint(4, 6),   4)

# Business templates (10 bảng nghiệp vụ)
def biz_t1():  return NganSachTongHop().generate()
def biz_t2():  return BangLuongPhongBan().generate()
def biz_t3():  return KetQuaHocTap().generate()
def biz_t4():  return KeHoachDauTu().generate()
def biz_t5():  return ThongKeDanSo().generate()
def biz_t6():  return KinhDoanhKhuVuc().generate()
def biz_t7():  return BaoCaoSanXuat().generate()
def biz_t8():  return MatranNangLuc().generate()
def biz_t9():  return XuatNhapKhau().generate()
def biz_t10(): return BangKPIChiTieu().generate()


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 8: REGISTRY TỔNG HỢP + PUBLIC API
# ═══════════════════════════════════════════════════════════════════════════════

ADVANCED_TEMPLATES = [
    adv_t1, adv_t2, adv_t3, adv_t4, adv_t5,
    adv_t6, adv_t7, adv_t8, adv_t9, adv_t10,
    adv_t11, adv_t12, adv_t13, adv_t14, adv_t15,
    adv_t16, adv_t17, adv_t18, adv_t19, adv_t20,
    adv_t21, adv_t22, adv_t23, adv_t24, adv_t25,
    adv_t26, adv_t27, adv_t28, adv_t29, adv_t30,
    adv_t31, adv_t32, adv_t33, adv_t34, adv_t35,
    adv_t36, adv_t37, adv_t38, adv_t39, adv_t40,
    adv_t41, adv_t42, adv_t43, adv_t44, adv_t45,
    adv_t46, adv_t47, adv_t48, adv_t49, adv_t50,
]

SIMPLE_TEMPLATES = [
    sim_t1, sim_t2, sim_t3, sim_t4, sim_t5,
    sim_t6, sim_t7, sim_t8, sim_t9, sim_t10,
    sim_t11, sim_t12, sim_t13, sim_t14, sim_t15,
    sim_t16, sim_t17, sim_t18, sim_t19, sim_t20,
]

BUSINESS_TEMPLATES = [
    biz_t1, biz_t2, biz_t3, biz_t4, biz_t5,
    biz_t6, biz_t7, biz_t8, biz_t9, biz_t10,
]

ALL_TEMPLATES = ADVANCED_TEMPLATES + SIMPLE_TEMPLATES + BUSINESS_TEMPLATES
# 50 + 20 + 10 = 80 templates


def generate_table(category: str = "all") -> str:
    """
    Sinh ngẫu nhiên 1 bảng HTML.

    Parameters
    ----------
    category : str
        "all"      – chọn ngẫu nhiên trong tất cả 80 template (mặc định)
        "advanced" – chỉ nhóm Advanced (dữ liệu thực tế, 5 merge strategy)
        "simple"   – chỉ nhóm Simple (vị trí start/middle/end)
        "business" – chỉ nhóm Business (nghiệp vụ, đa tầng header)
    """
    pool = {
        "all":      ALL_TEMPLATES,
        "advanced": ADVANCED_TEMPLATES,
        "simple":   SIMPLE_TEMPLATES,
        "business": BUSINESS_TEMPLATES,
    }.get(category, ALL_TEMPLATES)
    return random.choice(pool)()


def generate_diverse_table() -> str:
    """Alias tương thích với code cũ – chọn ngẫu nhiên trong tất cả template."""
    return generate_table("all")


def generate_multiple_tables(count: int = 5, category: str = "all") -> list[str]:
    """Sinh `count` bảng HTML ngẫu nhiên."""
    return [generate_table(category) for _ in range(count)]


# ── Backward-compat: hàm từ generate_complex_html.py ─────────────────────────
COMPLEX_TEMPLATES = BUSINESS_TEMPLATES  # alias

def generate_complex_table() -> str:
    """Alias tương thích với generate_complex_html.py."""
    return generate_table("business")


# ═══════════════════════════════════════════════════════════════════════════════
# PHẦN 9: MAIN – chạy trực tiếp để test
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import os

    out_dir = os.path.join(os.path.dirname(__file__), "..", "outputs", "merged_test")
    os.makedirs(out_dir, exist_ok=True)

    categories = [
        ("advanced",  10, ADVANCED_TEMPLATES),
        ("simple",    10, SIMPLE_TEMPLATES),
        ("business",  10, BUSINESS_TEMPLATES),
    ]

    idx = 1
    for cat_name, n, pool in categories:
        for i in range(n):
            html = random.choice(pool)()
            path = os.path.join(out_dir, f"{idx:03d}_{cat_name}_{i+1}.html")
            with open(path, "w", encoding="utf-8") as f:
                f.write(html)
            print(f"Saved [{cat_name}]: {path}")
            idx += 1

    msg = f"\nDone! Exported {idx-1} files to: {out_dir}"
    print(msg)
