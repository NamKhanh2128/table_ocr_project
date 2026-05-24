import random
from abc import ABC, abstractmethod

# ============================================
# BẢNG MÀU DÙNG TRONG VĂN BẢN NHÀ NƯỚC
# ============================================
COLOR_PALETTES = {
    "classic": {
        "header_bg": "#ffffff",
        "header_text": "#000000",
        "border": "#000000",
        "row_even": "#ffffff",
        "row_odd": "#ffffff",
    },
    "gray": {
        "header_bg": "#f2f2f2",
        "header_text": "#000000",
        "border": "#000000",
        "row_even": "#ffffff",
        "row_odd": "#f9f9f9",
    },
    "navy": {
        "header_bg": "#1f4e79",
        "header_text": "#ffffff",
        "border": "#1f4e79",
        "row_even": "#ffffff",
        "row_odd": "#eef3f8",
    },
    "maroon": {
        "header_bg": "#8b0000",
        "header_text": "#ffffff",
        "border": "#8b0000",
        "row_even": "#ffffff",
        "row_odd": "#fdf2f2",
    },
    "green": {
        "header_bg": "#2e5c31",
        "header_text": "#ffffff",
        "border": "#2e5c31",
        "row_even": "#ffffff",
        "row_odd": "#f0f7f0",
    }
}

FONT_FAMILIES = [
    "'Times New Roman', serif",
    "'Arial', sans-serif",
    "'Tahoma', sans-serif",
    "'Verdana', sans-serif",
]

# ============================================
# TEMPLATE CƠ SỞ
# ============================================
class BaseTemplate(ABC):
    def __init__(self):
        self.palette = random.choice(list(COLOR_PALETTES.keys()))
        self.font = random.choice(FONT_FAMILIES)
        self.font_size = random.choice([12, 13, 14])
        self.width = random.choice(["100%", "95%", "90%", "80%", ""])

    def build_css(self):
        p = COLOR_PALETTES[self.palette]
        css = f"""
        <style>
            table {{
                border-collapse: collapse;
                width: {self.width};
                font-family: {self.font};
                font-size: {self.font_size}px;
                margin: 20px auto;
                page-break-inside: avoid;
            }}
            th, td {{
                border: 1px solid {p['border']};
                padding: 6px 10px;
                vertical-align: middle;
            }}
            th {{
                background-color: {p['header_bg']};
                color: {p['header_text']};
                font-weight: bold;
                text-align: center;
            }}
            td {{
                background-color: {p['row_even']};
            }}
            tr:nth-child(even) td {{
                background-color: {p['row_odd']};
            }}
            .text-right {{ text-align: right; }}
            .text-center {{ text-align: center; }}
            .text-bold {{ font-weight: bold; }}
            .text-italic {{ font-style: italic; }}
        </style>
        """
        return css

    def get_header_title(self):
        # Tiêu đề quốc hiệu (có thể có hoặc không)
        if random.random() < 0.7:
            titles = [
                "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM",
                "Độc lập – Tự do – Hạnh phúc",
                "-----o0o-----"
            ]
            header = f"<p style='text-align:center;font-weight:bold;'>{titles[0]}</p>"
            header += f"<p style='text-align:center;'>{titles[1]}</p>"
            header += f"<p style='text-align:center;'>{titles[2]}</p>"
            return header
        return ""

    @abstractmethod
    def build_table(self):
        pass

    def generate(self):
        html = "<html><head><meta charset='UTF-8'>"
        html += self.build_css()
        html += "</head><body>"
        html += self.get_header_title()
        html += self.build_table()
        html += "</body></html>"
        return html

# ============================================
# TEMPLATE 1: DANH SÁCH CÁN BỘ, CÔNG CHỨC
# ============================================
class DanhSachCanBo(BaseTemplate):
    def build_table(self):
        title = random.choice(["DANH SÁCH CÁN BỘ, CÔNG CHỨC", "DANH SÁCH VIÊN CHỨC"])
        rows = random.randint(5, 10)
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<table><thead><tr><th>STT</th><th>Họ và tên</th><th>Chức vụ</th><th>Đơn vị</th><th>Trình độ</th></tr></thead><tbody>"
        names = ["Nguyễn Văn A", "Trần Thị B", "Lê Văn C", "Phạm Thị D", "Hoàng Văn E", "Ngô Thị F", "Đỗ Văn G"]
        chucvu = ["Trưởng phòng", "Phó phòng", "Chuyên viên", "Kế toán", "Nhân viên"]
        donvi = ["Phòng Tổ chức", "Phòng Kế hoạch", "Phòng Tài chính", "Văn phòng"]
        trinhdo = ["Thạc sĩ", "Đại học", "Cao đẳng"]
        for i in range(1, rows+1):
            html += f"<tr><td class='text-center'>{i}</td><td>{random.choice(names)}</td><td>{random.choice(chucvu)}</td><td>{random.choice(donvi)}</td><td class='text-center'>{random.choice(trinhdo)}</td></tr>"
        html += "</tbody></table>"
        return html

# ============================================
# TEMPLATE 2: BÁO CÁO TÀI CHÍNH QUÝ
# ============================================
class BaoCaoTaiChinh(BaseTemplate):
    def build_table(self):
        title = "BÁO CÁO TÀI CHÍNH QUÝ I/2026"
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<table><thead><tr><th rowspan='2'>Chỉ tiêu</th><th colspan='2'>Quý trước</th><th colspan='2'>Quý này</th><th rowspan='2'>Ghi chú</th></tr>"
        html += "<tr><th>Dự toán</th><th>Thực hiện</th><th>Dự toán</th><th>Thực hiện</th></tr></thead><tbody>"
        items = [
            ("Doanh thu", "150", "145", "180", "175", ""),
            ("Chi phí", "100", "98", "110", "112", ""),
            ("Lợi nhuận", "50", "47", "70", "63", ""),
            ("Nộp ngân sách", "10", "9.5", "14", "13", ""),
        ]
        for item in items:
            html += "<tr>"
            html += f"<td>{item[0]}</td>"
            for val in item[1:]:
                if val:
                    html += f"<td class='text-right'>{val}</td>"
                else:
                    html += f"<td class='text-center'>-</td>"
            html += "</tr>"
        html += "<tr><td colspan='5' class='text-bold'>Tổng cộng</td><td class='text-right text-bold'>313.5</td></tr>"
        html += "</tbody></table>"
        return html

# ============================================
# TEMPLATE 3: LỊCH CÔNG TÁC TUẦN
# ============================================
class LichCongTac(BaseTemplate):
    def build_table(self):
        title = "LỊCH CÔNG TÁC TUẦN"
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<table><thead><tr><th>Thời gian</th><th>Nội dung</th><th>Địa điểm</th><th>Thành phần</th></tr></thead><tbody>"
        events = [
            ("08:00 - 10:00", "Họp giao ban", "Phòng họp 301", "Ban Giám đốc"),
            ("10:30 - 11:30", "Tiếp khách", "Phòng khách", "Phòng Đối ngoại"),
            ("14:00 - 16:00", "Kiểm tra cơ sở", "Phân xưởng 2", "Phòng Kỹ thuật"),
            ("08:00 - 11:00", "Hội thảo", "Hội trường lớn", "Toàn thể cán bộ"),
            ("13:30 - 15:00", "Giao ban tuần", "Phòng họp 201", "Các trưởng phòng"),
        ]
        for ev in events:
            html += f"<tr><td>{ev[0]}</td><td>{ev[1]}</td><td>{ev[2]}</td><td>{ev[3]}</td></tr>"
        html += "</tbody></table>"
        return html

# ============================================
# TEMPLATE 4: HÓA ĐƠN GIÁ TRỊ GIA TĂNG
# ============================================
class HoaDonGTGT(BaseTemplate):
    def build_table(self):
        title = "HÓA ĐƠN GIÁ TRỊ GIA TĂNG"
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<p>Ngày ... tháng ... năm ...</p>"
        html += "<table><thead><tr><th>STT</th><th>Tên hàng hóa</th><th>ĐVT</th><th>Số lượng</th><th>Đơn giá</th><th>Thành tiền</th></tr></thead><tbody>"
        items = [
            ("Máy in laser", "Cái", "2", "4,500,000", "9,000,000"),
            ("Giấy A4", "Ram", "10", "65,000", "650,000"),
            ("Mực in", "Hộp", "5", "220,000", "1,100,000"),
            ("Bút bi", "Hộp", "20", "45,000", "900,000"),
        ]
        total = 0
        for i, (name, unit, qty, price, amount) in enumerate(items, 1):
            total += int(amount.replace(',',''))
            html += f"<tr><td class='text-center'>{i}</td><td>{name}</td><td class='text-center'>{unit}</td><td class='text-center'>{qty}</td><td class='text-right'>{price}</td><td class='text-right'>{amount}</td></tr>"
        html += f"<tr><td colspan='5' class='text-right text-bold'>Tổng cộng</td><td class='text-right text-bold'>{total:,} VNĐ</td></tr>"
        html += "</tbody></table>"
        return html

# ============================================
# TEMPLATE 5: PHIẾU THU
# ============================================
class PhieuThu(BaseTemplate):
    def build_table(self):
        title = "PHIẾU THU"
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<p>Số: .../2026</p>"
        html += "<table>"
        html += "<tr><td style='width:30%'>Người nộp:</td><td>Nguyễn Văn X</td></tr>"
        html += "<tr><td>Địa chỉ:</td><td>Số 1 Đại Cồ Việt, Hà Nội</td></tr>"
        html += "<tr><td>Nội dung:</td><td>Nộp tiền mua tài liệu</td></tr>"
        html += "<tr><td>Số tiền:</td><td class='text-bold'>500,000 VNĐ</td></tr>"
        html += "<tr><td>Viết bằng chữ:</td><td>Năm trăm nghìn đồng chẵn</td></tr>"
        html += "</table>"
        return html

# ============================================
# TEMPLATE 6: BẢNG CHẤM CÔNG
# ============================================
class BangChamCong(BaseTemplate):
    def build_table(self):
        title = "BẢNG CHẤM CÔNG THÁNG 5/2026"
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<table><thead><tr><th rowspan='2'>STT</th><th rowspan='2'>Họ và tên</th><th colspan='31'>Ngày trong tháng</th><th rowspan='2'>Tổng công</th></tr>"
        html += "<tr>"
        for d in range(1, 32):
            html += f"<th style='font-size:10px;'>{d}</th>"
        html += "</tr></thead><tbody>"
        nhan_vien = ["Nguyễn Văn H", "Trần Thị I", "Lê Văn K", "Phạm Thị L"]
        for i, name in enumerate(nhan_vien, 1):
            html += f"<tr><td class='text-center'>{i}</td><td>{name}</td>"
            tong_cong = 0
            for d in range(1, 32):
                status = random.choice(["X", "X", "X", "P", "O"])
                if status == "X":
                    tong_cong += 1
                html += f"<td class='text-center'>{status}</td>"
            html += f"<td class='text-center text-bold'>{tong_cong}</td></tr>"
        html += "</tbody></table>"
        return html

# ============================================
# TEMPLATE 7: DANH SÁCH ĐẢNG VIÊN
# ============================================
class DanhSachDangVien(BaseTemplate):
    def build_table(self):
        title = "DANH SÁCH ĐẢNG VIÊN CHI BỘ X"
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<table><thead><tr><th>STT</th><th>Họ và tên</th><th>Ngày sinh</th><th>Ngày vào Đảng</th><th>Chức vụ</th><th>Ghi chú</th></tr></thead><tbody>"
        dv = [
            ("Nguyễn Văn M", "10/05/1980", "15/06/2005", "Bí thư"),
            ("Trần Thị N", "22/09/1985", "01/02/2010", "Phó bí thư"),
            ("Lê Văn O", "03/12/1975", "20/10/2000", "Đảng viên"),
            ("Phạm Thị P", "18/07/1990", "12/03/2015", "Đảng viên"),
            ("Hoàng Văn Q", "30/01/1988", "05/09/2012", "Đảng viên"),
        ]
        for i, (name, birth, join, role) in enumerate(dv, 1):
            html += f"<tr><td class='text-center'>{i}</td><td>{name}</td><td class='text-center'>{birth}</td><td class='text-center'>{join}</td><td>{role}</td><td></td></tr>"
        html += "</tbody></table>"
        return html

# ============================================
# TEMPLATE 8: SỔ THEO DÕI VĂN BẢN ĐI
# ============================================
class SoTheoDoiVanBan(BaseTemplate):
    def build_table(self):
        title = "SỔ THEO DÕI VĂN BẢN ĐI"
        html = f"<h3 style='text-align:center;'>{title}</h3>"
        html += "<table><thead><tr><th>Số VB</th><th>Ngày ban hành</th><th>Trích yếu</th><th>Người ký</th><th>Nơi nhận</th></tr></thead><tbody>"
        vb = [
            ("01/BC-UBND", "05/05/2026", "Báo cáo tình hình kinh tế tháng 4", "Chủ tịch", "Sở Kế hoạch"),
            ("02/TTr-UBND", "10/05/2026", "Tờ trình xin cấp kinh phí sửa chữa", "Phó chủ tịch", "Sở Tài chính"),
            ("03/QĐ-UBND", "12/05/2026", "Quyết định thành lập đoàn kiểm tra", "Chủ tịch", "Các phòng ban"),
            ("04/TB-UBND", "18/05/2026", "Thông báo lịch tiếp công dân", "Văn phòng", "Toàn thể"),
        ]
        for v in vb:
            html += f"<tr><td class='text-center'>{v[0]}</td><td class='text-center'>{v[1]}</td><td>{v[2]}</td><td>{v[3]}</td><td>{v[4]}</td></tr>"
        html += "</tbody></table>"
        return html

# ============================================
# DANH SÁCH TEMPLATE VÀ HÀM TẠO BẢNG
# ============================================
TEMPLATES = [
    DanhSachCanBo,
    BaoCaoTaiChinh,
    LichCongTac,
    HoaDonGTGT,
    PhieuThu,
    BangChamCong,
    DanhSachDangVien,
    SoTheoDoiVanBan,
]

def generate_diverse_table():
    """Chọn ngẫu nhiên một template và sinh HTML."""
    template_class = random.choice(TEMPLATES)
    template = template_class()
    return template.generate()

# Test nếu chạy trực tiếp
if __name__ == "__main__":
    print(generate_diverse_table())