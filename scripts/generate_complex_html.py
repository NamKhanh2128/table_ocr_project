"""
10 template bảng HTML phức tạp với nhiều rowspan/colspan.
Mỗi template có ít nhất 2-3 tầng header và nhóm hàng bằng rowspan.
"""
import random
from generate_html import BaseTemplate

# ── Helpers dữ liệu ngẫu nhiên ───────────────────────────────────────────────

def rm(lo=100, hi=9999):
    """Random số triệu VNĐ (có dấu phẩy)."""
    return f"{random.randint(lo, hi):,}"

def rp(lo=60.0, hi=115.0):
    """Random phần trăm."""
    return f"{random.uniform(lo, hi):.1f}%"

def ri(lo=1, hi=999):
    return str(random.randint(lo, hi))

def rf(lo=3.0, hi=9.9):
    return f"{random.uniform(lo, rf):.1f}" if False else f"{random.uniform(lo, hi):.1f}"

NAMES = [
    "Nguyễn Văn An", "Trần Thị Bích", "Lê Văn Cường", "Phạm Thị Dung",
    "Hoàng Văn Em", "Đỗ Thị Fương", "Bùi Văn Giang", "Vũ Thị Hà",
    "Đinh Văn Inh", "Phan Thị Kim", "Tô Văn Long", "Mai Thị My",
    "Ngô Văn Nam", "Lý Thị Oanh", "Trịnh Văn Phúc", "Dương Thị Quỳnh",
]

TINH = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Hải Phòng", "Cần Thơ"]
HUYEN = [
    ["Ba Đình", "Đống Đa", "Hoàn Kiếm"],
    ["Quận 1", "Quận 3", "Quận 7"],
    ["Hải Châu", "Thanh Khê", "Sơn Trà"],
    ["Hồng Bàng", "Lê Chân", "Ngô Quyền"],
    ["Ninh Kiều", "Bình Thủy", "Cái Răng"],
]
PROVINCES = list(zip(TINH, HUYEN))


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 1: Báo cáo ngân sách tổng hợp – 3 tầng header, rowspan nhóm
# Cột: STT | Chỉ tiêu | KH Năm trước | KH Năm nay | Q1 | Q2 | Q3 | Q4 | Cộng | So KH% | So CK% | Ghi chú
# ═══════════════════════════════════════════════════════════════════════════════
class NganSachTongHop(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>BÁO CÁO NGÂN SÁCH TỔNG HỢP NĂM 2025</h3>"
        html += "<table><thead>"
        # Hàng 1
        html += ("<tr>"
                 "<th rowspan='3'>STT</th>"
                 "<th rowspan='3'>Chỉ tiêu</th>"
                 "<th colspan='2'>Kế hoạch</th>"
                 "<th colspan='5'>Thực hiện</th>"
                 "<th colspan='2'>So sánh (%)</th>"
                 "<th rowspan='3'>Ghi chú</th>"
                 "</tr>")
        # Hàng 2
        html += ("<tr>"
                 "<th rowspan='2'>Năm trước</th>"
                 "<th rowspan='2'>Năm nay</th>"
                 "<th colspan='4'>Theo quý</th>"
                 "<th rowspan='2'>Cộng</th>"
                 "<th rowspan='2'>So KH</th>"
                 "<th rowspan='2'>So CK</th>"
                 "</tr>")
        # Hàng 3
        html += "<tr><th>Quý I</th><th>Quý II</th><th>Quý III</th><th>Quý IV</th></tr>"
        html += "</thead><tbody>"

        groups = [
            ("I",   "Thu ngân sách nhà nước",
             [("1.", "Thu nội địa"), ("2.", "Thu từ dầu thô"), ("3.", "Thu xuất nhập khẩu")]),
            ("II",  "Chi ngân sách nhà nước",
             [("1.", "Chi đầu tư phát triển"), ("2.", "Chi thường xuyên"), ("3.", "Chi trả nợ")]),
            ("III", "Bội chi / Thặng dư",
             [("1.", "Vay trong nước"), ("2.", "Vay nước ngoài"), ("3.", "Phát hành trái phiếu")]),
        ]

        def row(label, nf=False):
            cols = [rm(500, 8000), rm(600, 9000),
                    rm(100, 2000), rm(150, 2500), rm(120, 2200), rm(130, 2400),
                    rm(500, 9000), rp(85, 115), rp(90, 120), ""]
            style = " class='text-bold'" if nf else ""
            return "".join(f"<td{style}>{c}</td>" for c in [label] + cols)

        for stt, group_name, items in groups:
            n = len(items)
            html += f"<tr><td rowspan='{n+1}' class='text-center text-bold'>{stt}</td>{row(group_name, True)}</tr>"
            for sub_stt, sub_name in items:
                html += f"<tr>{row(sub_name)}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 2: Bảng lương theo phòng ban – 2 tầng header, rowspan phòng ban
# Cột: Phòng ban | STT | Họ tên | Chức danh | LCB | PC CV | PC TN | PC ĐH | Tổng PC | Thưởng | Tổng TN | Thuế | Thực lĩnh
# ═══════════════════════════════════════════════════════════════════════════════
class BangLuongPhongBan(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>BẢNG LƯƠNG THÁNG 5/2025</h3>"
        html += "<table><thead>"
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
            ("Phòng Kế hoạch",   ["Trưởng phòng", "Phó phòng", "Chuyên viên"], 4),
            ("Phòng Tài chính",  ["Kế toán trưởng", "Kế toán viên", "Thủ quỹ"], 3),
            ("Phòng Kỹ thuật",   ["Trưởng phòng", "Kỹ sư cao cấp", "Kỹ sư", "Kỹ thuật viên"], 4),
        ]

        stt_global = 1
        for dept_name, roles, n_people in dept_data:
            people = random.sample(NAMES, min(n_people, len(NAMES)))
            html += f"<tr><td rowspan='{n_people}' class='text-bold'>{dept_name}</td>"
            for i, (person, role) in enumerate(zip(people, roles)):
                lcb  = random.randint(5_000_000, 15_000_000)
                pc_cv = random.randint(300_000, 2_000_000)
                pc_tn = random.randint(100_000, 500_000)
                pc_dh = random.randint(0, 300_000)
                tong_pc = pc_cv + pc_tn + pc_dh
                thuong  = random.randint(0, 1_000_000)
                tong_tn = lcb + tong_pc + thuong
                thue    = int(tong_tn * random.uniform(0.05, 0.15))
                thuc_linh = tong_tn - thue

                def fmt(n):
                    return f"{n:,}"

                row_cells = (
                    f"<td class='text-center'>{stt_global}</td>"
                    f"<td>{person}</td>"
                    f"<td>{role}</td>"
                    f"<td class='text-right'>{fmt(lcb)}</td>"
                    f"<td class='text-right'>{fmt(pc_cv)}</td>"
                    f"<td class='text-right'>{fmt(pc_tn)}</td>"
                    f"<td class='text-right'>{fmt(pc_dh)}</td>"
                    f"<td class='text-right'>{fmt(tong_pc)}</td>"
                    f"<td class='text-right'>{fmt(thuong)}</td>"
                    f"<td class='text-right text-bold'>{fmt(tong_tn)}</td>"
                    f"<td class='text-right'>{fmt(thue)}</td>"
                    f"<td class='text-right text-bold'>{fmt(thuc_linh)}</td>"
                )
                if i == 0:
                    html += row_cells + "</tr>"
                else:
                    html += f"<tr>{row_cells}</tr>"
                stt_global += 1

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 3: Kết quả học tập toàn trường – 2 tầng header, rowspan khối
# Cột: Khối | Lớp | HS | Toán(ĐTB/XL) | Văn(ĐTB/XL) | Tiếng Anh(ĐTB/XL) | KH TN(ĐTB/XL) | KH XH(ĐTB/XL) | Hạnh kiểm
# ═══════════════════════════════════════════════════════════════════════════════
class KetQuaHocTap(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>BẢNG TỔNG HỢP KẾT QUẢ HỌC TẬP HỌC KỲ I NĂM HỌC 2024–2025</h3>"
        html += "<table><thead>"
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
        html += ("<tr>"
                 + "<th>ĐTB</th><th>Xếp loại</th>" * 5
                 + "</tr>")
        html += "</thead><tbody>"

        xep_loai = ["Giỏi", "Khá", "TB Khá", "Trung bình"]
        blocks = {
            10: ["10A1", "10A2", "10A3"],
            11: ["11A1", "11B1", "11C1"],
            12: ["12A1", "12A2", "12B1"],
        }

        for khoi, lops in blocks.items():
            html += f"<tr><td rowspan='{len(lops)}' class='text-center text-bold'>{khoi}</td>"
            for j, lop in enumerate(lops):
                hs = random.randint(32, 42)
                cells = f"<td class='text-center'>{lop}</td><td class='text-center'>{hs}</td>"
                for _ in range(5):
                    dtb = round(random.uniform(5.5, 9.2), 1)
                    xl  = "Giỏi" if dtb >= 8 else ("Khá" if dtb >= 6.5 else "TB Khá" if dtb >= 5.0 else "TB")
                    cells += f"<td class='text-center'>{dtb}</td><td class='text-center'>{xl}</td>"
                hk = random.choice(["Tốt", "Khá", "Trung bình"])
                cells += f"<td class='text-center'>{hk}</td>"
                if j == 0:
                    html += cells + "</tr>"
                else:
                    html += f"<tr>{cells}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 4: Kế hoạch đầu tư xây dựng – 2 tầng header, rowspan nhóm dự án
# Cột: Nhóm DA | Tên DA | Địa điểm | Tổng mức | 2024(KH/GN/TL%) | 2025(KH/GN/TL%) | Trạng thái
# ═══════════════════════════════════════════════════════════════════════════════
class KeHoachDauTu(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>KẾ HOẠCH ĐẦU TƯ XÂY DỰNG CƠ BẢN NĂM 2024–2025</h3>"
        html += "<table><thead>"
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

        trang_thai_list = ["Đang thi công", "Hoàn thành", "Khởi công mới", "Chuẩn bị ĐT"]

        for group_name, projects in groups:
            n = len(projects)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{group_name}</td>"
            for k, (ten, dia, nums) in enumerate(projects):
                tong, kh24, gn24, kh25, gn25 = nums
                tl24 = f"{gn24/kh24*100:.1f}%"
                tl25 = f"{gn25/kh25*100:.1f}%"
                tt = random.choice(trang_thai_list)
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
                if k == 0:
                    html += row + "</tr>"
                else:
                    html += f"<tr>{row}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 5: Thống kê dân số – 2 tầng header, rowspan tỉnh/thành
# Cột: Tỉnh/TP | Huyện/Q | Tổng DS | Nam | Nữ | Thành thị | Nông thôn | <15t | 15–60t | >60t
# ═══════════════════════════════════════════════════════════════════════════════
class ThongKeDanSo(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>THỐNG KÊ DÂN SỐ THEO ĐỊA BÀN NĂM 2024</h3>"
        html += "<table><thead>"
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

        for tinh, huyen_list in random.sample(PROVINCES, 3):
            n = len(huyen_list)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{tinh}</td>"
            for j, huyen in enumerate(huyen_list):
                ds = random.randint(80_000, 400_000)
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
                if j == 0:
                    html += row + "</tr>"
                else:
                    html += f"<tr>{row}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 6: Kinh doanh theo khu vực – 3 tầng header, rowspan khu vực
# Cột: Khu vực | Chi nhánh | Q1(KH/TH) | Q2(KH/TH) | Q3(KH/TH) | Q4(KH/TH) | Tổng | Tăng trưởng
# ═══════════════════════════════════════════════════════════════════════════════
class KinhDoanhKhuVuc(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>BÁO CÁO DOANH THU THEO KHU VỰC NĂM 2025 (Triệu đồng)</h3>"
        html += "<table><thead>"
        html += ("<tr>"
                 "<th rowspan='3'>Khu vực</th>"
                 "<th rowspan='3'>Chi nhánh</th>"
                 "<th colspan='8'>Doanh thu theo quý</th>"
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
            ("Miền Bắc",  ["CN Hà Nội", "CN Hải Phòng"]),
            ("Miền Trung", ["CN Đà Nẵng", "CN Huế"]),
            ("Miền Nam",  ["CN TP.HCM", "CN Cần Thơ"]),
        ]

        for khu_vuc, branches in regions:
            n = len(branches)
            html += f"<tr><td rowspan='{n}' class='text-bold text-center'>{khu_vuc}</td>"
            for j, branch in enumerate(branches):
                quarters = []
                tong_th  = 0
                for _ in range(4):
                    kh = random.randint(800, 3000)
                    th = int(kh * random.uniform(0.85, 1.15))
                    quarters += [f"{kh:,}", f"<b>{th:,}</b>"]
                    tong_th += th
                tong_kh = sum(int(q.replace(",", "").replace("<b>", "").replace("</b>", ""))
                              for q in quarters[1::2]) + random.randint(-200, 200)
                tang_truong = rp(92, 118)
                row = (f"<td>{branch}</td>"
                       + "".join(f"<td class='text-right'>{q}</td>" for q in quarters)
                       + f"<td class='text-right text-bold'>{tong_th:,}</td>"
                       + f"<td class='text-center'>{tang_truong}</td>")
                if j == 0:
                    html += row + "</tr>"
                else:
                    html += f"<tr>{row}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 7: Báo cáo sản xuất + chất lượng – 2 tầng header, rowspan dây chuyền
# Cột: Dây chuyền | Ca | SL KH | Sản xuất(ĐạtKH/VượtKH/HụtKH) | Chất lượng(ĐạtTC/Lỗi nhẹ/Hỏng/TL lỗi%) | KPI
# ═══════════════════════════════════════════════════════════════════════════════
class BaoCaoSanXuat(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>BÁO CÁO SẢN XUẤT VÀ CHẤT LƯỢNG THÁNG 5/2025</h3>"
        html += "<table><thead>"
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
        ]

        for dc_name, cas in lines:
            n = len(cas)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{dc_name}</td>"
            for j, ca in enumerate(cas):
                kh   = random.randint(500, 1200)
                dat  = int(kh * random.uniform(0.88, 1.02))
                vuot = max(0, dat - kh)
                hut  = max(0, kh - dat)
                dat_sl = int(kh * random.uniform(0.90, 0.98))
                loi_nhe = int(kh * random.uniform(0.01, 0.05))
                hong    = int(kh * random.uniform(0.001, 0.02))
                tl_loi  = f"{(loi_nhe + hong) / kh * 100:.2f}%"
                kpi = "Đạt" if hut == 0 and (loi_nhe + hong) / kh < 0.05 else "Chưa đạt"
                kpi_style = " style='color:green'" if kpi == "Đạt" else " style='color:red'"
                row = (f"<td class='text-center'>{ca}</td>"
                       f"<td class='text-center'>{kh:,}</td>"
                       f"<td class='text-center'>{dat:,}</td>"
                       f"<td class='text-center'>{vuot:,}</td>"
                       f"<td class='text-center'>{hut:,}</td>"
                       f"<td class='text-center'>{dat_sl:,}</td>"
                       f"<td class='text-center'>{loi_nhe:,}</td>"
                       f"<td class='text-center'>{hong:,}</td>"
                       f"<td class='text-center'>{tl_loi}</td>"
                       f"<td class='text-center'{kpi_style}>{kpi}</td>")
                if j == 0:
                    html += row + "</tr>"
                else:
                    html += f"<tr>{row}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 8: Ma trận đánh giá năng lực – 2 tầng header, rowspan nhóm tiêu chí
# Cột: Nhóm TC | Tiêu chí | Mô tả | Level 1(Chưa đạt/Cơ bản) | Level 2(TB/Khá) | Level 3(Tốt/XS) | Điểm tối đa
# ═══════════════════════════════════════════════════════════════════════════════
class MatranNangLuc(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>MA TRẬN ĐÁNH GIÁ NĂNG LỰC NHÂN VIÊN</h3>"
        html += "<table><thead>"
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
                ("Kiến thức nghề",   "Nắm vững kiến thức chuyên ngành",
                 "Thiếu cơ bản", "Biết cơ bản", "Áp dụng được", "Thành thạo", "Sáng tạo", "Chuyên gia"),
                ("Kỹ năng thực hành", "Khả năng thực hiện công việc",
                 "Cần hướng dẫn", "Làm được", "Độc lập", "Hiệu quả", "Tối ưu", "Dẫn dắt"),
                ("Cập nhật kiến thức", "Chủ động học hỏi, cập nhật",
                 "Không cập nhật", "Thỉnh thoảng", "Định kỳ", "Chủ động", "Chia sẻ", "Nghiên cứu"),
            ]),
            ("Kỹ năng mềm", [
                ("Giao tiếp",        "Khả năng trình bày, lắng nghe",
                 "Khó giao tiếp", "Cơ bản", "Rõ ràng", "Thuyết phục", "Xuất sắc", "Truyền cảm hứng"),
                ("Làm việc nhóm",    "Hợp tác, hỗ trợ đồng nghiệp",
                 "Cá nhân", "Ít hợp tác", "Hợp tác được", "Tích cực", "Dẫn dắt", "Xây dựng team"),
                ("Quản lý thời gian", "Ưu tiên, hoàn thành đúng hạn",
                 "Thường trễ", "Đôi khi trễ", "Đúng hạn", "Trước hạn", "Tối ưu hóa", "Mentor"),
            ]),
            ("Thái độ & Cam kết", [
                ("Trách nhiệm",      "Hoàn thành nhiệm vụ được giao",
                 "Né tránh", "Làm đủ", "Chủ động", "Vượt mong đợi", "Gương mẫu", "Lan tỏa"),
                ("Đạo đức nghề nghiệp", "Trung thực, minh bạch",
                 "Vi phạm", "Đôi khi", "Cơ bản", "Tốt", "Mẫu mực", "Hình mẫu"),
            ]),
        ]

        for group_name, criteria in groups:
            n = len(criteria)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{group_name}</td>"
            for j, (tc, mo_ta, *levels) in enumerate(criteria):
                diem_td = random.choice([4, 5])
                row = (f"<td>{tc}</td>"
                       f"<td style='font-size:11px'>{mo_ta}</td>"
                       + "".join(f"<td style='font-size:10px'>{lv}</td>" for lv in levels)
                       + f"<td class='text-center text-bold'>{diem_td}</td>")
                if j == 0:
                    html += row + "</tr>"
                else:
                    html += f"<tr>{row}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 9: Báo cáo xuất nhập khẩu – 3 tầng header, rowspan nhóm hàng hoá
# Cột: Nhóm HH | Tên HH | Xuất(Tháng/SL+GT, Lũy kế/SL+GT) | Nhập(tương tự) | Cân đối
# ═══════════════════════════════════════════════════════════════════════════════
class XuatNhapKhau(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>BÁO CÁO XUẤT NHẬP KHẨU THÁNG 5/2025 (Nghìn USD)</h3>"
        html += "<table><thead>"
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
                 + "<th>Số lượng<br/>(tấn)</th><th>Giá trị</th>" * 4
                 + "</tr>")
        html += "</thead><tbody>"

        groups = [
            ("Nông – Lâm – Thuỷ sản", [
                "Gạo xuất khẩu", "Cà phê nhân", "Tôm đông lạnh"
            ]),
            ("Công nghiệp chế biến", [
                "Dệt may – giày dép", "Điện tử – linh kiện", "Máy móc thiết bị"
            ]),
            ("Khoáng sản – Năng lượng", [
                "Than đá", "Dầu thô", "Quặng sắt"
            ]),
        ]

        for group_name, items in groups:
            n = len(items)
            html += f"<tr><td rowspan='{n}' class='text-bold'>{group_name}</td>"
            for j, item_name in enumerate(items):
                xk_sl_t = random.randint(500, 50000)
                xk_gt_t = random.randint(200, 5000)
                xk_sl_lk = xk_sl_t * random.randint(4, 6)
                xk_gt_lk = xk_gt_t * random.randint(4, 6)
                nk_sl_t  = random.randint(100, 40000)
                nk_gt_t  = random.randint(100, 4000)
                nk_sl_lk = nk_sl_t * random.randint(4, 6)
                nk_gt_lk = nk_gt_t * random.randint(4, 6)
                can_doi  = xk_gt_lk - nk_gt_lk
                color = "color:green" if can_doi >= 0 else "color:red"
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
                if j == 0:
                    html += row + "</tr>"
                else:
                    html += f"<tr>{row}</tr>"

        html += "</tbody></table>"
        return html


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE 10: Bảng chỉ tiêu KPI đa chiều – 3 tầng header + rowspan chiều
# Cột: Bộ phận | Chỉ tiêu | Nhóm | Tháng(KH/TH/TL%) × 3 tháng | Lũy kế(KH/TH/TL%) | Điểm KPI
# ═══════════════════════════════════════════════════════════════════════════════
class BangKPIChiTieu(BaseTemplate):
    def build_table(self):
        html  = "<h3 style='text-align:center'>BẢNG THEO DÕI CHỈ TIÊU KPI QUÝ II/2025</h3>"
        html += "<table><thead>"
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
                                  ("Số khách hàng mới", "KH", "10%")]),
                ("Chăm sóc KH", [("Tỉ lệ hài lòng KH", "%", "10%"),
                                  ("Thời gian phản hồi", "Giờ", "5%")]),
            ]),
            ("Kỹ thuật", [
                ("Vận hành",     [("Uptime hệ thống", "%", "15%"),
                                  ("SLA giải quyết sự cố", "Giờ", "10%")]),
                ("Chất lượng",   [("Tỉ lệ lỗi sản phẩm", "%", "10%"),
                                  ("CSAT nội bộ", "Điểm", "5%")]),
            ]),
        ]

        for dept_name, groups in dept_data:
            # Count total rows for this dept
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
                        th = int(kh * random.uniform(0.80, 1.20))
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


# ── Registry ──────────────────────────────────────────────────────────────────

COMPLEX_TEMPLATES = [
    NganSachTongHop,
    BangLuongPhongBan,
    KetQuaHocTap,
    KeHoachDauTu,
    ThongKeDanSo,
    KinhDoanhKhuVuc,
    BaoCaoSanXuat,
    MatranNangLuc,
    XuatNhapKhau,
    BangKPIChiTieu,
]


def generate_complex_table():
    """Sinh ngẫu nhiên một bảng phức tạp."""
    cls = random.choice(COMPLEX_TEMPLATES)
    return cls().generate()


# ── Test nhanh ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import os
    out_dir = os.path.join(os.path.dirname(__file__), "..", "outputs", "complex_test")
    os.makedirs(out_dir, exist_ok=True)
    for i, cls in enumerate(COMPLEX_TEMPLATES):
        html = cls().generate()
        path = os.path.join(out_dir, f"template_{i+1}_{cls.__name__}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Saved: {path}")
    print("Xong! Mở thư mục outputs/complex_test/ để xem.")
