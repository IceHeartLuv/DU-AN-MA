# -*- coding: utf-8 -*-
"""
SINH BỘ DỮ LIỆU VẬN HÀNH THÁNG 12/2026 (01/12/2026 - 31/12/2026) CHO CHUỖI K-BBQ (4 CHI NHÁNH)
Đầy đủ 6 bảng liên thông 100% theo mô hình toán học đã hiệu chỉnh Benchmark:
  1. Khách đặt lẻ (40-50 khách ngày thường), Khách bàn đoàn tập thể (5 ngày trọng điểm, chỉ là khách đặt trước),
     Khách vãng lai (tăng mạnh vào 2 ngày cuối tuần T7/CN, Giáng Sinh 24-25/12, Giao Thừa 31/12).
  2. Dự trù bếp 2 pha (Sáng 75% / Chiều 25%) & lịch sử sửa tay (Override).
  3. Xuất nhập & Đặt hàng Bếp Trung Tâm (CK Order, làm tròn nguyên kiện).
  4. Vay mượn nội bộ giữa 4 chi nhánh (IST) phát sinh vào các ngày cao điểm / bàn đoàn.
  5. Kiểm kê cuối ca 22h30 (EOD) khớp 100% phương trình cân bằng vật chất.
  6. Tổng hợp toàn chuỗi theo ngày trong tháng 12/2026.

Đầu ra:
  - c:\Project 1\data\Du_Lieu_Van_Hanh_Thang_12_2026_KBBQ.xlsx (6 Worksheets)
  - c:\Project 1\data\december_2026\*.csv (6 file CSV chuẩn UTF-8-SIG để nạp thẳng vào thuật toán)
"""
import os
import sys
from datetime import date, timedelta

if '--ghi-de' not in sys.argv:
    sys.exit('Script này sinh lại và GHI ĐÈ dữ liệu gốc trong data/. Chỉ chạy kèm --ghi-de khi thật sự muốn vậy.')

import numpy as np
import pandas as pd

np.random.seed(202612)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'data'))
CSV_DIR = os.path.join(DATA_DIR, 'december_2026')
os.makedirs(CSV_DIR, exist_ok=True)

OUTLETS = [
    {'id': 'CN1', 'name': 'CN1 (Quận 1 / Trung tâm)', 'scale': 1.08},
    {'id': 'CN2', 'name': 'CN2 (Cầu Giấy / Phố ẩm thực)', 'scale': 1.02},
    {'id': 'CN3', 'name': 'CN3 (Đống Đa / Văn phòng)', 'scale': 0.94},
    {'id': 'CN4', 'name': 'CN4 (Hà Đông / Khu dân cư)', 'scale': 0.90},
]

# 10 mặt hàng cốt lõi theo định mức đã hiệu chỉnh Benchmark
CORE_ITEMS = [
    {'sku': 'NVL-BO-01', 'name': 'Ba chỉ bò Mỹ cuộn nướng', 'uom': 'KG', 'is_int': False, 'rate': 0.0500, 'pkg': 5, 'cost': 185000},
    {'sku': '35001769',  'name': 'Rẻ sườn bò ngắn lọc gân sơ', 'uom': 'KG', 'is_int': False, 'rate': 0.0632, 'pkg': 5, 'cost': 320000},
    {'sku': '35001491',  'name': 'Lõi vai bò sơ chế - thịt lạnh', 'uom': 'KG', 'is_int': False, 'rate': 0.0179, 'pkg': 5, 'cost': 295000},
    {'sku': '35001994',  'name': 'Ba chỉ heo cắt lát 3.5cm', 'uom': 'KG', 'is_int': False, 'rate': 0.0215, 'pkg': 5, 'cost': 168000},
    {'sku': '10001139',  'name': 'Má heo đông lạnh', 'uom': 'KG', 'is_int': False, 'rate': 0.0300, 'pkg': 5, 'cost': 175000},
    {'sku': '10009804',  'name': 'Kim Chi Cải Thảo Nhập Khẩu', 'uom': 'KG', 'is_int': False, 'rate': 0.1220, 'pkg': 10, 'cost': 42000},
    {'sku': '10001236',  'name': 'Trứng gà tươi', 'uom': 'QUẢ', 'is_int': True, 'rate': 0.4634, 'pkg': 30, 'cost': 3200},
    {'sku': 'NL-01',     'name': 'Than mùn cưa ép không khói', 'uom': 'KG', 'is_int': False, 'rate': 0.1250, 'pkg': 10, 'cost': 18000},
    {'sku': 'NL-02',     'name': 'Cồn thạch không khói', 'uom': 'CỐC', 'is_int': True, 'rate': 0.4200, 'pkg': 60, 'cost': 2500},
    {'sku': 'DU-13',     'name': 'Bia Tiger Bạc (330ml)', 'uom': 'LON', 'is_int': True, 'rate': 0.6500, 'pkg': 24, 'cost': 16500},
]

# Các ngày Lễ trong tháng 12/2026
DEC_HOLIDAYS = {
    '2026-12-24': ('Đêm Giáng Sinh (Noel 24/12)', 2.1, 1.6),
    '2026-12-25': ('Ngày Giáng Sinh (25/12)', 1.85, 1.4),
    '2026-12-31': ('Đêm Giao Thừa (31/12)', 2.3, 1.9),
}

# 5 ngày có Bàn Đoàn Tập Thể đông người (CHỈ LÀ KHÁCH ĐẶT TRƯỚC CÓ CỌC)
GROUP_BOOKINGS = {
    '2026-12-04': {
        'CN1': (55, 'Tiệc Year-End Party Công ty Công nghệ FPT'),
        'CN3': (45, 'Liên hoan Phòng Kinh doanh Doanh nghiệp BĐS'),
    },
    '2026-12-10': {
        'CN2': (65, 'Tiệc giao lưu CLB Sinh viên Đại học Quốc gia'),
        'CN4': (40, 'Họp mặt Hội phụ huynh & Giáo viên trường THPT'),
    },
    '2026-12-16': {
        'CN1': (70, 'Tiệc tổng kết cuối năm Ngân hàng TMCP'),
        'CN2': (50, 'Tiệc tất niên Công ty Logistics miền Bắc'),
    },
    '2026-12-22': {
        'CN3': (60, 'Tiệc họp mặt kỷ niệm ngày 22/12 khối cơ quan'),
        'CN4': (55, 'Liên hoan cuối năm Công ty Xây dựng & Nội thất'),
    },
    '2026-12-29': {
        'CN1': (60, 'Tiệc tất niên sớm Công ty Truyền thông'),
        'CN2': (75, 'Tiệc tổng kết Khoa Công nghệ Thông tin'),
        'CN3': (50, 'Liên hoan tất niên Công ty Kiểm toán'),
    },
}

DOW_VN = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ Nhật']

def fmt_qty(val, is_int):
    return int(round(val)) if is_int else round(float(val), 1)

# ==============================================================================
# BƯỚC 1: SINH DỮ LIỆU KHÁCH ĐẶT, BÀN ĐOÀN & KHÁCH VÃNG LAI (31 NGÀY × 4 CN)
# ==============================================================================
traffic_rows = []
start_d = date(2026, 12, 1)

for day_offset in range(31):
    curr_d = start_d + timedelta(days=day_offset)
    d_str = curr_d.strftime('%Y-%m-%d')
    dow = curr_d.weekday()  # 0=Mon..5=Sat, 6=Sun
    is_weekend = dow in (5, 6)  # Đúng 2 ngày cuối tuần T7 & CN
    is_holiday = d_str in DEC_HOLIDAYS
    holiday_label = DEC_HOLIDAYS[d_str][0] if is_holiday else ''

    for out in OUTLETS:
        oid = out['id']
        sc = out['scale']

        # 1. Khách đặt lẻ (Ngày thường: 40-50 khách; Cuối tuần: 55-78; Giáng sinh/Giao thừa: 70-95)
        if is_holiday:
            retail_booked = int(round(np.random.randint(70, 96) * sc))
        elif is_weekend:
            retail_booked = int(round(np.random.randint(52, 76) * sc))
        else:
            retail_booked = int(round(np.random.randint(40, 51) * sc))

        # 2. Khách bàn đoàn tập thể (CHỈ LÀ KHÁCH ĐẶT TRƯỚC)
        group_booked, group_note = GROUP_BOOKINGS.get(d_str, {}).get(oid, (0, ''))

        total_booked = retail_booked + group_booked

        # 3. Hủy bàn (No-Show): Khách lẻ 5-8%, Khách đoàn có cọc ~2%
        no_show_rate = 0.05 if is_holiday else (0.06 if is_weekend else 0.08)
        retail_arrived = int(round(retail_booked * (1 - np.random.uniform(no_show_rate - 0.02, no_show_rate + 0.02))))
        group_arrived = int(round(group_booked * np.random.uniform(0.96, 1.00))) if group_booked > 0 else 0
        no_show_pax = total_booked - (retail_arrived + group_arrived)

        # 4. Khách vãng lai (Walk-in): tăng mạnh vào T7/CN, Giáng Sinh, Giao Thừa
        if is_holiday:
            walk_in_ratio_target = np.random.uniform(0.58, 0.66)
        elif is_weekend:
            walk_in_ratio_target = np.random.uniform(0.56, 0.64)
        else:
            walk_in_ratio_target = np.random.uniform(0.45, 0.54)

        raw_walk_in = int(round((retail_arrived * walk_in_ratio_target) / (1 - walk_in_ratio_target)))

        # 5. Đóng/Mở Khu C & Chặn trần công suất vật lý (24 bàn = 118 ghế; 18 bàn = 88 ghế)
        zone_c_open = is_weekend or is_holiday or (group_booked >= 20) or (retail_booked >= 50)
        active_tables = 24 if zone_c_open else 18
        active_seats = 118 if zone_c_open else 88
        turn_rate = 2.8 if is_holiday else (2.5 if is_weekend else (2.2 if group_booked >= 30 else 1.7))
        max_cap = int(round(active_seats * turn_rate))

        total_actual_pax = min(retail_arrived + group_arrived + raw_walk_in, max_cap)
        walk_in_actual = max(0, total_actual_pax - retail_arrived - group_arrived)
        walk_in_pct = round(walk_in_actual / max(1, total_actual_pax) * 100, 1)
        tables_served = min(int(round(total_actual_pax / 3.6)), int(round(active_tables * turn_rate)))

        if is_holiday:
            day_type = holiday_label
        elif is_weekend:
            day_type = 'Cuối tuần (T7/CN)'
        elif group_booked > 0:
            day_type = 'Ngày thường + Bàn Đoàn'
        else:
            day_type = 'Ngày thường'

        traffic_rows.append({
            'Date': d_str,
            'DayOfWeek': DOW_VN[dow],
            'Day_Type': day_type,
            'Outlet_ID': oid,
            'Retail_Booked_Pax': retail_booked,
            'Group_Booked_Pax': group_booked,
            'Total_Booked_Pax': total_booked,
            'No_Show_Pax': no_show_pax,
            'Walk_In_Pax': walk_in_actual,
            'Actual_Total_Pax': total_actual_pax,
            'Walk_In_Ratio_Pct': walk_in_pct,
            'Zone_C_Open': 'MỞ (24 bàn / 118 ghế)' if zone_c_open else 'TẮT (18 bàn / 88 ghế)',
            'Active_Seats': active_seats,
            'Turn_Rate': turn_rate,
            'Tables_Served': tables_served,
            'Group_Event_Note': group_note,
        })

df_traffic = pd.DataFrame(traffic_rows)

# Tạo map tra cứu nhanh khách ngày mai (để tính đơn đặt hàng CK)
pax_lookup = {(r['Date'], r['Outlet_ID']): r['Actual_Total_Pax'] for r in traffic_rows}

# ==============================================================================
# BƯỚC 2: SINH DỮ LIỆU VAY MƯỢN NỘI BỘ (IST) VÀO CÁC NGÀY CAO ĐIỂM / BÀN ĐOÀN
# ==============================================================================
ist_rows = []
ist_counter = 1
ist_candidates = [
    # (Date, Time, Lender, Borrower, SKU, Qty, Urgency, Reason)
    ('2026-12-04', '19:40', 'CN2', 'CN1', '35001769', 10.0, 'RED', 'Đoàn công ty FPT 55 khách gọi thêm nhiều Dẻ sườn bò'),
    ('2026-12-05', '20:05', 'CN4', 'CN2', 'NVL-BO-01', 15.0, 'RED', 'Cao điểm Thứ 7 khách vãng lai tăng đột biến'),
    ('2026-12-06', '19:20', 'CN3', 'CN1', 'DU-13', 48, 'YELLOW', 'Tủ mát bia ca tối CN1 sắp chạm đáy'),
    ('2026-12-10', '19:50', 'CN1', 'CN2', 'NVL-BO-01', 15.0, 'RED', 'Đoàn sinh viên 65 khách gọi liên tục Ba chỉ bò Mỹ'),
    ('2026-12-10', '20:15', 'CN3', 'CN4', 'NL-01', 20.0, 'YELLOW', 'Đoàn trường học 40 khách đốt than vượt dự kiến'),
    ('2026-12-12', '20:10', 'CN3', 'CN2', '10009804', 10.0, 'YELLOW', 'Cháy Kim chi panchan giờ cao điểm Thứ 7'),
    ('2026-12-13', '19:30', 'CN4', 'CN1', '35001769', 10.0, 'RED', 'Chủ Nhật full Khu C, thiếu Dẻ sườn bò'),
    ('2026-12-16', '19:15', 'CN3', 'CN1', '35001769', 15.0, 'RED', 'Tiệc Year-End Party Ngân hàng 70 khách gói VIP'),
    ('2026-12-16', '20:00', 'CN4', 'CN2', 'DU-13', 72, 'RED', 'Đoàn công ty Logistics 50 khách uống bia gấp đôi dự báo'),
    ('2026-12-19', '19:45', 'CN4', 'CN3', 'NL-01', 30.0, 'RED', 'Cháy than cục bộ tối Thứ 7 cận Giáng Sinh'),
    ('2026-12-20', '20:20', 'CN1', 'CN2', '10001236', 60, 'YELLOW', 'Thiếu trứng gà làm cơm trộn & trứng hấp tối Chủ Nhật'),
    ('2026-12-22', '19:35', 'CN1', 'CN3', 'NVL-BO-01', 15.0, 'RED', 'Tiệc họp mặt 22/12 đoàn 60 khách phát sinh thêm bàn'),
    ('2026-12-22', '20:05', 'CN2', 'CN4', 'DU-13', 48, 'YELLOW', 'Đoàn công ty xây dựng 55 khách gọi thêm bia'),
    ('2026-12-24', '19:10', 'CN4', 'CN1', '35001769', 20.0, 'RED', 'Đêm Giáng Sinh 24/12 full 100% công suất 24 bàn'),
    ('2026-12-24', '19:55', 'CN3', 'CN2', 'NVL-BO-01', 20.0, 'RED', 'Đêm Noel khách vãng lai xếp hàng ngoài sảnh'),
    ('2026-12-24', '20:30', 'CN4', 'CN1', 'NL-01', 30.0, 'RED', 'Xoay bàn liên tục 2.8 lượt đêm Noel, thiếu than'),
    ('2026-12-25', '19:40', 'CN3', 'CN2', '35001491', 10.0, 'YELLOW', 'Tối Giáng Sinh 25/12 khách gọi nhiều Lõi vai bò'),
    ('2026-12-26', '20:00', 'CN4', 'CN1', 'DU-13', 72, 'RED', 'Thứ 7 ngay sau Noel lượng khách uống bia tăng mạnh'),
    ('2026-12-29', '19:25', 'CN4', 'CN2', 'NVL-BO-01', 20.0, 'RED', 'Tiệc tất niên Khoa CNTT 75 khách vượt dự trù ca 2'),
    ('2026-12-29', '20:10', 'CN1', 'CN3', '10009804', 10.0, 'YELLOW', 'Đoàn kiểm toán 50 khách gọi nhiều canh kim chi'),
    ('2026-12-31', '19:15', 'CN4', 'CN1', '35001769', 25.0, 'RED', 'Đêm Giao Thừa 31/12 công suất đỉnh 24 bàn'),
    ('2026-12-31', '20:00', 'CN3', 'CN2', 'DU-13', 96, 'RED', 'Đêm Giao Thừa 31/12 lượng tiêu thụ bia tăng 1.9x'),
]

item_by_sku = {it['sku']: it for it in CORE_ITEMS}
ist_in_map = {}
ist_out_map = {}

for d_s, t_s, lend, borr, sku, qty, urg, reason in ist_candidates:
    it = item_by_sku[sku]
    ist_id = f"IST-{d_s.replace('-', '')}-{ist_counter:03d}"
    ist_counter += 1
    ist_rows.append({
        'IST_ID': ist_id,
        'Date': d_s,
        'Time': t_s,
        'Lender_Outlet': lend,
        'Borrower_Outlet': borr,
        'SKU': sku,
        'Item_Name': it['name'],
        'Qty': qty,
        'UoM': it['uom'],
        'Urgency': urg,
        'Reason': reason,
        'Status': 'COMPLETED',
    })
    ist_in_map[(d_s, borr, sku)] = ist_in_map.get((d_s, borr, sku), 0.0) + qty
    ist_out_map[(d_s, lend, sku)] = ist_out_map.get((d_s, lend, sku), 0.0) + qty

df_ist = pd.DataFrame(ist_rows)

# ==============================================================================
# BƯỚC 3: SINH LIÊN THÔNG DỰ TRÙ BẾP (TAB 1), XUẤT NHẬP CK (TAB 2) & KIỂM KÊ EOD (TAB 4)
# Đảm bảo tồn cuối ca thực tế ngày t trở thành tồn đầu ca ngày t+1!
# ==============================================================================
prep_rows = []
ck_rows = []
eod_rows = []

# Khởi tạo tồn đầu ngày 01/12/2026 tại mỗi chi nhánh
running_stock = {}
for out in OUTLETS:
    for it in CORE_ITEMS:
        base_d = 95 * it['rate']
        running_stock[(out['id'], it['sku'])] = fmt_qty(max(it['pkg'] * 0.6, base_d * 0.8), it['is_int'])

for r in traffic_rows:
    d_str = r['Date']
    oid = r['Outlet_ID']
    pax = r['Actual_Total_Pax']
    group_pax = r['Group_Booked_Pax']
    is_hol = d_str in DEC_HOLIDAYS
    next_d_str = (date.fromisoformat(d_str) + timedelta(days=1)).strftime('%Y-%m-%d')
    tomorrow_pax = pax_lookup.get((next_d_str, oid), pax)

    for it in CORE_ITEMS:
        sku = it['sku']
        is_int = it['is_int']
        rate = it['rate']

        # 1. Tồn đầu ca ngày t (liên tục từ tồn thực tế chốt sổ 22h30 ngày t-1)
        beg_stock = running_stock[(oid, sku)]

        # 2. Dự trù bếp (Tab 1)
        alc_boost = 1.45 if (sku == 'DU-13' and is_hol) else (1.25 if (sku == 'DU-13' and group_pax >= 40) else 1.0)
        sys_qty = fmt_qty(pax * rate * alc_boost, is_int)
        p1_qty = fmt_qty(sys_qty * 0.75, is_int)
        p2_qty = fmt_qty(sys_qty - p1_qty, is_int)

        # Mô phỏng Bếp trưởng sửa tay dự trù ở ~15% các dòng khi có đoàn hoặc lễ
        is_ov = False
        ov_qty = sys_qty
        ov_reason = ''
        if (group_pax >= 40 or is_hol) and sku in ('35001769', 'NVL-BO-01', '10009804', 'DU-13') and np.random.rand() < 0.45:
            factor = np.random.uniform(1.10, 1.22)
            ov_qty = fmt_qty(sys_qty * factor, is_int)
            is_ov = True
            ov_reason = 'Tăng dự trù đón bàn đoàn / cao điểm lễ' if group_pax > 0 else 'Tăng dự trù cao điểm Giáng Sinh / Giao Thừa'

        prep_rows.append({
            'Date': d_str,
            'Outlet_ID': oid,
            'SKU': sku,
            'Item_Name': it['name'],
            'UoM': it['uom'],
            'Actual_Total_Pax': pax,
            'BOM_Rate_Per_Pax': rate,
            'System_Forecast_Qty': sys_qty,
            'Phase1_Morning_75pct': p1_qty,
            'Phase2_Afternoon_25pct': p2_qty,
            'Chef_Final_Prep_Qty': ov_qty,
            'Is_Overridden': 1 if is_ov else 0,
            'Override_Reason': ov_reason,
        })

        # 3. Nhập hàng từ Bếp Trung Tâm sáng ngày t (Tab 2 — làm tròn nguyên kiện)
        min_ss = fmt_qty(max(it['pkg'] * 0.5, tomorrow_pax * rate * 0.75), is_int)
        # Lượng nhập sáng hôm nay đủ đáp ứng nhu cầu hôm nay + min_ss - tồn đầu
        net_need_today = max(0.0, ov_qty + min_ss - beg_stock)
        pkg_count = int(np.ceil(net_need_today / it['pkg']))
        ck_in_qty = pkg_count * it['pkg']
        order_val = int(round(ck_in_qty * it['cost']))

        ck_rows.append({
            'Date': d_str,
            'Outlet_ID': oid,
            'PO_Code': f"PO-CK-{oid}-{d_str.replace('-', '')}",
            'SKU': sku,
            'Item_Name': it['name'],
            'UoM': it['uom'],
            'Beginning_Stock': beg_stock,
            'Safety_Stock_Min': min_ss,
            'Target_Demand_Qty': ov_qty,
            'Net_Needed': fmt_qty(net_need_today, is_int),
            'Pkg_Size': it['pkg'],
            'Order_Packages': pkg_count,
            'CK_Received_Qty': ck_in_qty,
            'Unit_Cost_VND': it['cost'],
            'Order_Value_VND': order_val,
            'Order_Status': 'SENT',
        })

        # 4. Vay mượn nội bộ IST (Tab 3)
        ist_in = ist_in_map.get((d_str, oid, sku), 0)
        ist_out = ist_out_map.get((d_str, oid, sku), 0)

        # 5. Bán POS thực tế & Kiểm kê cuối ca 22h30 (Tab 4)
        # POS tiêu thụ thực tế dao động nhẹ +-5% quanh dự trù hệ thống
        pos_sold = fmt_qty(sys_qty * np.random.uniform(0.95, 1.06), is_int)
        theo_end = fmt_qty(max(0.0, beg_stock + ck_in_qty + ist_in - ist_out - pos_sold), is_int)

        # Mô phỏng sai lệch đếm kiểm kê thực tế 22h30 (90% khớp chuẩn/trong dung sai, 10% hao hụt hoặc dư nhẹ)
        roll = np.random.rand()
        if roll < 0.72:
            var_qty = 0
        elif roll < 0.90:
            var_qty = -1 if is_int else round(np.random.uniform(-0.3, 0.2), 1)
        elif roll < 0.96:
            var_qty = -int(np.random.randint(2, 5)) if is_int else round(np.random.uniform(-1.2, -0.5), 1)
        else:
            var_qty = int(np.random.randint(1, 3)) if is_int else round(np.random.uniform(0.4, 0.9), 1)

        actual_end = fmt_qty(max(0.0, theo_end + var_qty), is_int)
        actual_var = fmt_qty(actual_end - theo_end, is_int)
        var_vnd = int(round(actual_var * it['cost']))

        if actual_var == 0 or (abs(var_vnd) <= 60000 and not is_int):
            audit_status = 'Khớp chuẩn / Trong dung sai'
        elif var_vnd < 0:
            audit_status = 'Cảnh báo hao hụt / thất thoát'
        else:
            audit_status = 'Dư tồn / Cắt non định lượng'

        eod_rows.append({
            'Date': d_str,
            'Outlet_ID': oid,
            'SKU': sku,
            'Item_Name': it['name'],
            'UoM': it['uom'],
            'Beg_Stock': beg_stock,
            'CK_In': ck_in_qty,
            'IST_In': ist_in,
            'IST_Out': ist_out,
            'POS_Sold': pos_sold,
            'Theoretical_End_Stock': theo_end,
            'Actual_Count_22h30': actual_end,
            'Variance_Qty': actual_var,
            'Variance_VND': var_vnd,
            'Audit_Status': audit_status,
        })

        # Khép kín vòng lặp tồn kho 24h: Tồn thực tế cuối ngày t -> Tồn đầu ngày t+1
        running_stock[(oid, sku)] = actual_end

df_prep = pd.DataFrame(prep_rows)
df_ck = pd.DataFrame(ck_rows)
df_eod = pd.DataFrame(eod_rows)

# ==============================================================================
# BƯỚC 4: TỔNG HỢP TOÀN CHUỖI THEO NGÀY (SHEET 6)
# ==============================================================================
daily_summary = df_traffic.groupby(['Date', 'DayOfWeek'], as_index=False).agg(
    Day_Type=('Day_Type', lambda s: ' | '.join(sorted(set(s)))),
    Total_Retail_Booked=('Retail_Booked_Pax', 'sum'),
    Total_Group_Booked=('Group_Booked_Pax', 'sum'),
    Total_Booked=('Total_Booked_Pax', 'sum'),
    Total_Walk_In=('Walk_In_Pax', 'sum'),
    Total_Actual_Pax=('Actual_Total_Pax', 'sum'),
    Total_Tables=('Tables_Served', 'sum'),
)
ck_daily = df_ck.groupby('Date', as_index=False)['Order_Value_VND'].sum().rename(columns={'Order_Value_VND': 'CK_Order_Value_VND'})
eod_daily = df_eod.groupby('Date', as_index=False)['Variance_VND'].sum().rename(columns={'Variance_VND': 'EOD_Net_Variance_VND'})
ist_daily = df_ist.groupby('Date', as_index=False)['IST_ID'].count().rename(columns={'IST_ID': 'IST_Count'})

df_summary = daily_summary.merge(ck_daily, on='Date', how='left').merge(eod_daily, on='Date', how='left').merge(ist_daily, on='Date', how='left')
df_summary['IST_Count'] = df_summary['IST_Count'].fillna(0).astype(int)

# ==============================================================================
# BƯỚC 4.5: SINH DỮ LIỆU CẬP NHẬT CHI TIẾT MỖI 30 PHÚT/LẦN (10:00 -> 22:30)
# 31 ngày × 4 chi nhánh × 26 mốc 30 phút = 3.224 bản ghi chuỗi thời gian (Intraday 30-min)
# ==============================================================================
SLOTS_30M = [
    '10:00', '10:30', '11:00', '11:30', '12:00', '12:30', '13:00', '13:30',
    '14:00', '14:30', '15:00', '15:30', '16:00', '16:30', '17:00', '17:30',
    '18:00', '18:30', '19:00', '19:30', '20:00', '20:30', '21:00', '21:30',
    '22:00', '22:30'
]
# Tỷ trọng phân bổ khách vãng lai & khách đặt đến theo từng khung 30 phút (Tổng = 1.00)
ARRIVAL_WEIGHTS = np.array([
    0.00, 0.01, 0.03, 0.07, 0.09, 0.07, 0.04, 0.02,  # 10:00 - 13:30 (Ca trưa ~33%)
    0.01, 0.00, 0.00, 0.00, 0.00, 0.01, 0.03, 0.07,  # 14:00 - 17:30 (Chốt booking 16h + đầu tối)
    0.11, 0.13, 0.12, 0.09, 0.06, 0.03, 0.01, 0.00,  # 18:00 - 21:30 (Đỉnh cao điểm tối ~55%)
    0.00, 0.00                                        # 22:00 - 22:30 (Đóng bếp & Kiểm kê EOD)
])
ARRIVAL_WEIGHTS = ARRIVAL_WEIGHTS / ARRIVAL_WEIGHTS.sum()

# Tiến độ ghi nhận đơn đặt bàn lẻ trước 16:00
BOOKING_PROGRESS = [
    0.35, 0.42, 0.50, 0.58, 0.65, 0.72, 0.78, 0.84,
    0.88, 0.92, 0.95, 0.98, 1.00, 1.00, 1.00, 1.00,
    1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00,
    1.00, 1.00
]

intraday_rows = []
for r in traffic_rows:
    d_str = r['Date']
    oid = r['Outlet_ID']
    retail_booked_final = r['Retail_Booked_Pax']
    group_booked = r['Group_Booked_Pax']  # Bàn đoàn đã chốt cọc từ đầu ngày
    walk_in_total = r['Walk_In_Pax']
    total_actual = r['Actual_Total_Pax']
    retail_arrived_total = max(0, total_actual - walk_in_total - int(round(group_booked * 0.98)))
    group_arrived_total = max(0, total_actual - walk_in_total - retail_arrived_total)

    # Quỹ thịt rã đông & than đầu ca (Pha 1 75% có từ 10:00, Pha 2 25% nhập thêm lúc 15:00)
    total_meat_day = round(total_actual * 0.48, 1)
    p1_meat = round(total_meat_day * 0.75, 1)
    p2_meat = round(total_meat_day - p1_meat, 1)
    total_charcoal_day = round(r['Tables_Served'] * 0.45, 1)

    cum_retail_in = 0
    cum_walkin_in = 0
    cum_group_in = 0

    for idx_s, t_slot in enumerate(SLOTS_30M):
        w = ARRIVAL_WEIGHTS[idx_s]
        # Khách lẻ đặt & vãng lai đến theo phân phối khung giờ
        step_retail = int(round(retail_arrived_total * w))
        step_walkin = int(round(walk_in_total * w))
        # Bàn đoàn tập thể đến tập trung vào 18:00 (60%) và 18:30 (40%)
        if t_slot == '18:00' and group_arrived_total > 0:
            step_group = int(round(group_arrived_total * 0.60))
        elif t_slot == '18:30' and group_arrived_total > 0:
            step_group = group_arrived_total - cum_group_in
        else:
            step_group = 0

        if idx_s == len(SLOTS_30M) - 3:  # 21:30 chốt đủ tổng ngày
            step_retail = max(0, retail_arrived_total - cum_retail_in)
            step_walkin = max(0, walk_in_total - cum_walkin_in)

        cum_retail_in = min(retail_arrived_total, cum_retail_in + step_retail)
        cum_walkin_in = min(walk_in_total, cum_walkin_in + step_walkin)
        cum_group_in = min(group_arrived_total, cum_group_in + step_group)
        cum_pax = cum_retail_in + cum_walkin_in + cum_group_in

        booked_retail_so_far = int(round(retail_booked_final * BOOKING_PROGRESS[idx_s]))
        meat_consumed = round(cum_pax * 0.48, 1)
        meat_available = p1_meat if idx_s < 10 else round(p1_meat + p2_meat, 1)  # 15:00 (idx 10) kích hoạt Pha 2
        meat_remaining = round(max(0.0, meat_available - meat_consumed), 1)
        charcoal_used = round((cum_pax / max(1, total_actual)) * total_charcoal_day, 1)

        # Trạng thái sự kiện vận hành tại mốc 30 phút
        event_flag = ''
        if t_slot == '10:00':
            event_flag = 'Mở ca sáng • Nhận hàng CK & Rã đông Pha 1 (75%)'
        elif t_slot == '15:00':
            event_flag = 'Kích hoạt Rã đông Pha 2 (25%) theo Booking chiều'
        elif t_slot == '16:00':
            event_flag = f'Chốt sổ Booking 16h ({booked_retail_so_far} lẻ + {group_booked} đoàn)'
        elif t_slot == '18:00' and group_booked > 0:
            event_flag = f'Đón bàn đoàn tập thể ({group_booked} khách đặt trước)'
        elif t_slot == '22:30':
            event_flag = 'Chốt sổ kiểm kê cuối ca EOD 22h30'

        intraday_rows.append({
            'Timestamp': f'{d_str} {t_slot}',
            'Date': d_str,
            'Time_Slot_30m': t_slot,
            'Outlet_ID': oid,
            'Day_Type': r['Day_Type'],
            'Booked_Retail_Cum': booked_retail_so_far,
            'Booked_Group_Pax': group_booked,
            'New_Retail_Arrived_30m': step_retail,
            'New_Group_Arrived_30m': step_group,
            'New_WalkIn_Arrived_30m': step_walkin,
            'Cumulative_Pax': cum_pax,
            'Active_Tables_Est': min(24, int(round((step_retail + step_group + step_walkin) * 2.2 / 3.6))),
            'Meat_Consumed_Cum_kg': meat_consumed,
            'Meat_Remaining_Ready_kg': meat_remaining,
            'Charcoal_Used_Cum_kg': charcoal_used,
            'Operational_Event': event_flag,
        })

df_intraday = pd.DataFrame(intraday_rows)

# ==============================================================================
# BƯỚC 5: XUẤT RA EXCEL 7 SHEETS & 7 FILE CSV SẠCH
# ==============================================================================
excel_out = os.path.join(DATA_DIR, 'Du_Lieu_Van_Hanh_Thang_12_2026_KBBQ.xlsx')
with pd.ExcelWriter(excel_out, engine='openpyxl') as writer:
    df_traffic.to_excel(writer, sheet_name='1_Khach_Dat_Va_Vang_Lai', index=False)
    df_prep.to_excel(writer, sheet_name='2_Du_Tru_Bep_Ca', index=False)
    df_ck.to_excel(writer, sheet_name='3_Xuat_Nhap_Bep_TT', index=False)
    df_ist.to_excel(writer, sheet_name='4_Vay_Muon_Noi_Bo_IST', index=False)
    df_eod.to_excel(writer, sheet_name='5_Kiem_Ke_Cuoi_Ca_EOD', index=False)
    df_summary.to_excel(writer, sheet_name='6_Tong_Hop_Thang_12', index=False)
    df_intraday.to_excel(writer, sheet_name='7_Log_Cap_Nhat_30Phut', index=False)

csv_exports = [
    ('1_khach_dat_va_vang_lai_T12_2026.csv', df_traffic),
    ('2_du_tru_bep_ca_T12_2026.csv', df_prep),
    ('3_xuat_nhap_bep_tt_T12_2026.csv', df_ck),
    ('4_vay_muon_noi_bo_ist_T12_2026.csv', df_ist),
    ('5_kiem_ke_cuoi_ca_eod_T12_2026.csv', df_eod),
    ('6_tong_hop_chuoi_T12_2026.csv', df_summary),
    ('7_log_cap_nhat_30phut_T12_2026.csv', df_intraday),
]
for fname, dframe in csv_exports:
    dframe.to_csv(os.path.join(CSV_DIR, fname), index=False, encoding='utf-8-sig')

print("=== HOÀN TẤT SINH BỘ DỮ LIỆU THÁNG 12/2026 (01/12 - 31/12/2026) ===")
print(f"File Excel 7 Sheets: {excel_out} ({os.path.getsize(excel_out):,} bytes)")
print(f"Thư mục 7 File CSV : {CSV_DIR}")
print(f"  - Sheet 1 (Khách đặt & Vãng lai): {len(df_traffic)} dòng (31 ngày x 4 CN)")
print(f"  - Sheet 2 (Dự trù bếp ca)       : {len(df_prep)} dòng (Có {df_prep['Is_Overridden'].sum()} lượt Bếp trưởng sửa tay)")
print(f"  - Sheet 3 (Xuất nhập Bếp TT)    : {len(df_ck)} dòng (Tổng giá trị nhập CK: {df_ck['Order_Value_VND'].sum():,.0f} VNĐ)")
print(f"  - Sheet 4 (Vay mượn nội bộ IST) : {len(df_ist)} phiếu ứng cứu giữa 4 CN")
print(f"  - Sheet 5 (Kiểm kê cuối ca EOD) : {len(df_eod)} dòng (Chênh lệch ròng cả tháng: {df_eod['Variance_VND'].sum():,.0f} VNĐ)")
print(f"  - Sheet 7 (Log cập nhật 30 phút): {len(df_intraday)} dòng (31 ngày x 4 CN x 26 mốc 10:00->22:30)")
print("\n=== TOP 8 NGÀY ĐÔNG KHÁCH NHẤT THÁNG 12/2026 (TOÀN CHUỖI 4 CHI NHÁNH) ===")
top_days = df_summary.sort_values('Total_Actual_Pax', ascending=False).head(8)
for _, row in top_days.iterrows():
    print(f"  {row['Date']} ({row['DayOfWeek']:8s}) | Đặt lẻ: {row['Total_Retail_Booked']:3d} | Bàn đoàn: {row['Total_Group_Booked']:3d} | Vãng lai: {row['Total_Walk_In']:3d} | TỔNG: {row['Total_Actual_Pax']:4d} khách | IST: {row['IST_Count']} | {row['Day_Type']}")
