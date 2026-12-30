# -*- coding: utf-8 -*-
"""
CHUẨN HÓA & PHÂN LOẠI LẠI TOÀN BỘ DANH MỤC NGUYÊN VẬT LIỆU VÀ VẬT TƯ PHI THỰC PHẨM
Sắp xếp chính xác 152 mã hàng vào đúng 6 Khu vực vận hành của nhà hàng K-BBQ:
  1. Bếp Thịt & Hải Sản      (THỊT BÒ SƠ CHẾ, THỊT HEO & GÀ, HẢI SẢN, SỐT TẨM ƯỚP THỊT)
  2. Bếp Nóng & Lẩu          (TINH BỘT & MÓN NÓNG, GIA VỊ & CỐT LẨU)
  3. Bếp Lạnh & Panchan      (RAU-CỦ-NẤM, PANCHAN & SALAD, SỐT CHẤM & SALAD)
  4. Quầy Bar & Tráng Miệng  (ĐỒ UỐNG & PHA CHẾ, TRÁI CÂY & TRÁNG MIỆNG)
  5. Khu Than, Vỉ & Sảnh     (NHIÊN LIỆU & CHẤT ĐỐT, CCDC BÀN NƯỚNG & SẢNH, BAO BÌ & TIÊU HAO)
  6. Khu Rửa Bát & Vệ Sinh   (HÓA CHẤT & VỆ SINH)
"""
import os
import json
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'data'))
EXCEL_PATH = os.path.join(DATA_DIR, 'Danh_Muc_NVL_Chuan_ERP.xlsx')
JSON_PATH = os.path.join(DATA_DIR, 'items_data.json')
DB_PATH = os.path.join(DATA_DIR, 'kbbq_erp.db')

# Thứ tự sắp xếp chuẩn theo 6 khu vực nhà hàng
GROUP_ORDER = [
    # 1. BẾP THỊT & HẢI SẢN
    'THỊT BÒ SƠ CHẾ',
    'THỊT HEO & GÀ',
    'HẢI SẢN',
    'SỐT TẨM ƯỚP THỊT',
    # 2. BẾP NÓNG & LẨU
    'TINH BỘT & MÓN NÓNG',
    'GIA VỊ & CỐT LẨU',
    # 3. BẾP LẠNH & PANCHAN
    'RAU-CỦ-NẤM',
    'PANCHAN & SALAD',
    'SỐT CHẤM & SALAD',
    # 4. QUẦY BAR & TRÁNG MIỆNG
    'ĐỒ UỐNG LON & CHAI',
    'ĐỒ UỐNG & PHA CHẾ',
    'TRÁI CÂY & TRÁNG MIỆNG',
    # 5. KHU THAN, VỈ & PHỤC VỤ SẢNH
    'NHIÊN LIỆU & CHẤT ĐỐT',
    'CCDC BÀN NƯỚNG & SẢNH',
    'BAO BÌ & TIÊU HAO',
    # 6. KHU RỬA BÁT & VỆ SINH (STEWARD)
    'HÓA CHẤT & VỆ SINH',
]

# Bản đồ tái phân loại chính xác từng SKU bị lẫn từ danh mục 124 mã cũ
SKU_GROUP_OVERRIDE = {
    # Từ PROTEIN cũ -> đưa về đúng khu vực
    '35000157': 'THỊT BÒ SƠ CHẾ',       # Thịt bò úc đông lạnh cắt
    '35002184': 'THỊT HEO & GÀ',        # Cuộn đùi heo Hàn Quốc SBU
    '10001245': 'THỊT HEO & GÀ',        # Xúc xích tiêu 500gr/gói
    '10001114': 'HẢI SẢN',              # Rảo cá ngừ
    '10001242': 'HẢI SẢN',              # Thanh cua ĐL 500gr/gói
    '10005717': 'HẢI SẢN',              # Mực Ống ĐL Làm Sạch
    '10000322': 'HẢI SẢN',              # Tôm nõn hấp size 30-40
    '10001236': 'TINH BỘT & MÓN NÓNG',  # Trứng gà tươi (Cơm trộn, Trứng hấp)
    '10004285': 'TINH BỘT & MÓN NÓNG',  # Mandu nhân thịt 1.5kg/pak
    '10003296': 'TINH BỘT & MÓN NÓNG',  # Chả cá Sajo Daerim 1kg/gói
    '35002777': 'TINH BỘT & MÓN NÓNG',  # Sườn bò ninh 0.75kg/pak (Canh Kabithang)
    '35002873': 'TINH BỘT & MÓN NÓNG',  # Lòng bò xào kim chi

    # Từ RAU-QUẢ cũ -> tách trái cây pha chế sang Quầy Bar; giữ Lê & Táo (làm salad/sốt) về Bếp Lạnh (RAU-CỦ-NẤM)
    '10000237': 'TRÁI CÂY & TRÁNG MIỆNG',  # Cam sành Sài Gòn (Nước ép Quầy Bar)
    '10000239': 'TRÁI CÂY & TRÁNG MIỆNG',  # Chanh xanh (Pha chế Quầy Bar)
    '10000235': 'TRÁI CÂY & TRÁNG MIỆNG',  # Dưa hấu ruột đỏ (Nước ép & tráng miệng Quầy Bar)
    '10000232': 'RAU-CỦ-NẤM',              # Táo đường >= 200g/quả (Nấu sốt & salad - Bếp Lạnh)
    '10000249': 'RAU-CỦ-NẤM',              # Quả Lê >= 200g/quả (Nấu sốt Galbi & salad - Bếp Lạnh)

    # Từ MÓN PHỤ cũ -> tách Tráng miệng, Món Nóng, Panchan & Salad
    '70000452': 'TRÁI CÂY & TRÁNG MIỆNG',  # Kem Caramen Flan cake
    '10005926': 'TRÁI CÂY & TRÁNG MIỆNG',  # Bánh sữa dừa 25g/cái
    '10003344': 'TINH BỘT & MÓN NÓNG',     # Mỳ đen tươi hàn quốc 2kg
    '10001246': 'TINH BỘT & MÓN NÓNG',     # Đậu hũ lụa (nấu canh kim chi)

    # Từ SỮA & KEM, ĐỒ UỐNG cũ -> tách Bột làm bánh/kem sang Tráng Miệng
    '10011842': 'TRÁI CÂY & TRÁNG MIỆNG',  # Bột làm khúc bạch và Pannacotta
    '10008923': 'TRÁI CÂY & TRÁNG MIỆNG',  # Bột làm kem trà xanh
    '10006314': 'TRÁI CÂY & TRÁNG MIỆNG',  # Bột làm kem vị sữa chua
    '10000426': 'TRÁI CÂY & TRÁNG MIỆNG',  # Kem tươi

    # Từ SỮA & PHÔ MAI -> Phô mai bào nướng / tokbokki (Bếp Nóng)
    '10011828': 'TINH BỘT & MÓN NÓNG',     # Phô mai bào mozzarella 1kg

    # Từ GIA VỊ & SỐT cũ -> tách rõ Sốt tẩm ướp thịt (Bếp Thịt), Sốt chấm & Salad (Bếp Lạnh), Gia vị & Cốt lẩu (Bếp Nóng)
    '35002968': 'SỐT TẨM ƯỚP THỊT',        # Xốt Bulgogi
    '35000093': 'SỐT TẨM ƯỚP THỊT',        # Sốt ướp tỏi Sumo
    '35002048': 'SỐT CHẤM & SALAD',        # Sốt chấm thịt đặc biệt
    '35000076': 'SỐT CHẤM & SALAD',        # Sốt chấm thịt K-BBQ
    '35002970': 'SỐT CHẤM & SALAD',        # Sốt chấm Jeju
    '35001984': 'SỐT CHẤM & SALAD',        # Sốt ngâm ke nhíp DL
    '35000062': 'SỐT CHẤM & SALAD',        # Sốt Salad cá ngừ K-BBQ
    '35000209': 'SỐT CHẤM & SALAD',        # Sốt Salad H1
    '35000240': 'SỐT CHẤM & SALAD',        # Sốt Salad mè đen
    '10000197': 'SỐT CHẤM & SALAD',        # Sốt Coleslaw 1kg/gói
}

# Ánh xạ tên nhóm mặc định cho các mã còn lại
DEFAULT_GROUP_MAP = {
    'THỊT BÒ SƠ CHẾ': 'THỊT BÒ SƠ CHẾ',
    'THỊT HEO & GÀ': 'THỊT HEO & GÀ',
    'HẢI SẢN': 'HẢI SẢN',
    'TINH BỘT': 'TINH BỘT & MÓN NÓNG',
    'GIA VỊ & SỐT': 'GIA VỊ & CỐT LẨU',
    'RAU-QUẢ': 'RAU-CỦ-NẤM',
    'MÓN PHỤ': 'PANCHAN & SALAD',
    'ĐỒ UỐNG': 'ĐỒ UỐNG & PHA CHẾ',
    'SỮA & KEM': 'TRÁI CÂY & TRÁNG MIỆNG',
    'SỮA & PHÔ MAI': 'TINH BỘT & MÓN NÓNG',
    'PROTEIN': 'TINH BỘT & MÓN NÓNG',
}

# Bổ sung đầy đủ 16 đồ uống lon/chai từ Danh_Muc_Do_Uong_Lon_Chai_Tuoi.xlsx + 26 vật tư phi thực phẩm
EXTRA_ITEMS = [
    # 4A. ĐỒ UỐNG LON & CHAI (Quầy Bar - Ướp lạnh tủ mát trước ca)
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-01", "name": "Coca-Cola Original (Đỏ 320ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.2400, "substitute": "Coca-Cola Zero Sugar", "note": "Thùng 24 lon • Min SS: 10 thùng • Ướp lạnh tủ mát Bar"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-02", "name": "Coca-Cola Zero Sugar (Đen 320ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.1000, "substitute": "Coca-Cola Original", "note": "Thùng 24 lon • Min SS: 5 thùng • Ướp lạnh tủ mát Bar"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-03", "name": "Sprite chanh (320ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.1200, "substitute": "Sprite tươi rót máy", "note": "Thùng 24 lon • Min SS: 8 thùng • Ướp lạnh tủ mát Bar"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-04", "name": "Fanta vị cam (320ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.0800, "substitute": "", "note": "Thùng 24 lon • Min SS: 5 thùng • Ướp lạnh tủ mát Bar"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-07", "name": "Trà chanh với sả Fuze Tea (450ml)", "type": "Prep", "uom": "CHAI", "rate_per_pax": 0.0800, "substitute": "Trà bí đao la hán quả", "note": "Thùng 24 chai • Min SS: 5 thùng • Quầy Bar"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-08", "name": "Trà bí đao la hán quả (320ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.0800, "substitute": "Trà chanh Fuze Tea", "note": "Thùng 24 lon • Min SS: 5 thùng • Quầy Bar"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-09", "name": "Nước gạo rang Hàn Quốc (500ml)", "type": "Prep", "uom": "CHAI", "rate_per_pax": 0.0900, "substitute": "", "note": "Thùng 20 chai • Min SS: 5 thùng • Đặc trưng K-BBQ"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-10", "name": "Trà Kombucha Azzana các vị (300ml)", "type": "Prep", "uom": "CHAI", "rate_per_pax": 0.0500, "substitute": "", "note": "Thùng 24 chai • Min SS: 4 thùng • Lên men tốt tiêu hóa"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-11", "name": "Nước suối Dasani (500ml)", "type": "Prep", "uom": "CHAI", "rate_per_pax": 0.1800, "substitute": "", "note": "Thùng 24 chai • Min SS: 10 thùng • Quầy Bar"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-12", "name": "Bia Tiger Xanh (Tiger Nâu 330ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.1800, "substitute": "Bia Tiger Bạc", "note": "Thùng 24 lon • Min SS: 15 thùng • Ướp lạnh 2-4°C"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-13", "name": "Bia Tiger Bạc (Tiger Crystal 330ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.6500, "substitute": "Bia Tiger Xanh / Heineken", "note": "Thùng 24 lon • Min SS: 25 thùng • Bia bán chạy nhất"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-14", "name": "Bia Heineken Original (Ken xanh 330ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.1600, "substitute": "Bia Heineken Silver", "note": "Thùng 24 lon • Min SS: 15 thùng • Ướp lạnh 2-4°C"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-15", "name": "Bia Heineken Silver (Ken bạc 330ml)", "type": "Prep", "uom": "LON", "rate_per_pax": 0.2000, "substitute": "Bia Heineken Original", "note": "Thùng 24 lon • Min SS: 20 thùng • Ướp lạnh 2-4°C"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-16", "name": "Rượu gạo Kook Soon Dang Makkoli (750ml)", "type": "Prep", "uom": "CHAI", "rate_per_pax": 0.0400, "substitute": "Rượu Soju HIM", "note": "Thùng 12 chai • Min SS: 6 thùng • Lắc nhẹ trước khi rót"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-17", "name": "Rượu Soju HIM các vị trái cây (360ml)", "type": "Prep", "uom": "CHAI", "rate_per_pax": 0.1400, "substitute": "Rượu Soju truyền thống", "note": "Thùng 20 chai • Min SS: 15 thùng • Ướp lạnh 4°C"},
    {"group": "ĐỒ UỐNG LON & CHAI", "sku": "DU-18", "name": "Rượu Soju HIM truyền thống (360ml)", "type": "Prep", "uom": "CHAI", "rate_per_pax": 0.0900, "substitute": "Rượu Soju HIM trái cây", "note": "Thùng 20 chai • Min SS: 10 thùng • Ướp lạnh 4°C"},

    # 5A. NHIÊN LIỆU & CHẤT ĐỐT (Khu Than, Vỉ & Phục Vụ Sảnh)
    {"group": "NHIÊN LIỆU & CHẤT ĐỐT", "sku": "NL-01", "name": "Than mùn cưa ép không khói", "type": "Prep", "uom": "KG", "rate_per_pax": 0.1250, "substitute": "", "note": "0.45 kg/bàn (3.6 khách/bàn) • Thùng carton 10kg • Đã hiệu chỉnh theo Benchmark"},
    {"group": "NHIÊN LIỆU & CHẤT ĐỐT", "sku": "NL-02", "name": "Cồn thạch không khói (Mồi than)", "type": "Prep", "uom": "CỐC", "rate_per_pax": 0.4200, "substitute": "", "note": "1.5 cốc/bàn (3.6 khách/bàn) • Thùng 60 cốc • Đã hiệu chỉnh theo Benchmark"},
    {"group": "NHIÊN LIỆU & CHẤT ĐỐT", "sku": "NL-03", "name": "Bình gas mini du lịch (Bếp lẩu)", "type": "Prep", "uom": "BÌNH", "rate_per_pax": 0.0450, "substitute": "", "note": "0.2 bình/nồi lẩu • Thùng 28 bình"},
    {"group": "NHIÊN LIỆU & CHẤT ĐỐT", "sku": "NL-04", "name": "Súng khò gas công nghiệp", "type": "Tồn NVL", "uom": "CHIẾC", "rate_per_pax": 0.0000, "substitute": "", "note": "CCDC nhóm than tại khu lò ủ • Min SS: 2 chiếc"},

    # 5B. CCDC BÀN NƯỚNG & SẢNH (Khu Than, Vỉ & Phục Vụ Sảnh)
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-01", "name": "Vỉ nướng lưới inox đan 304 (29.5cm)", "type": "Tồn NVL", "uom": "CHIẾC", "rate_per_pax": 0.0000, "substitute": "", "note": "Xoay vòng 4 vỉ/bàn (120 vỉ/quán) • Khu ra vỉ"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-02", "name": "Vỉ gang đúc có rãnh thoát mỡ", "type": "Tồn NVL", "uom": "CHIẾC", "rate_per_pax": 0.0000, "substitute": "", "note": "Chuyên nướng ba chỉ heo • Min SS: 30 chiếc"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-03", "name": "Kéo cắt thịt nướng kiểu Hàn Quốc", "type": "Tồn NVL", "uom": "CHIẾC", "rate_per_pax": 0.0000, "substitute": "", "note": "1.5 chiếc/bàn • Trạm phục vụ sảnh"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-04", "name": "Kẹp gắp thịt nướng inox 24cm", "type": "Tồn NVL", "uom": "CHIẾC", "rate_per_pax": 0.0000, "substitute": "", "note": "2 chiếc/bàn (1 gắp sống, 1 gắp chín)"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-05", "name": "Kẹp nhấc vỉ nóng chuyên dụng", "type": "Tồn NVL", "uom": "CHIẾC", "rate_per_pax": 0.0000, "substitute": "", "note": "2 chiếc/nhân viên thay vỉ • Min SS: 15 chiếc"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-06", "name": "Thố đá giữ nhiệt Hàn Quốc (Dolsot)", "type": "Tồn NVL", "uom": "BỘ", "rate_per_pax": 0.0000, "substitute": "", "note": "Phục vụ Cơm trộn thố đá nóng • Min SS: 35 bộ"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-07", "name": "Bộ bát đĩa & Chén chấm Melamine", "type": "Tồn NVL", "uom": "BỘ", "rate_per_pax": 0.0000, "substitute": "", "note": "Bát, đĩa lót, chén chấm 3 ngăn • Min SS: 200 bộ"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "DC-08", "name": "Đũa dẹt kim loại & Thìa cán dài chuẩn Hàn", "type": "Tồn NVL", "uom": "BỘ", "rate_per_pax": 0.0000, "substitute": "", "note": "Inox 304 • 2 bộ/chỗ ngồi • Min SS: 150 bộ"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "BT-01", "name": "Dây cáp rút treo chụp hút khói bàn", "type": "Tồn NVL", "uom": "SỢI", "rate_per_pax": 0.0000, "substitute": "", "note": "Vật tư bảo trì chụp hút khói • Min SS: 10 sợi"},
    {"group": "CCDC BÀN NƯỚNG & SẢNH", "sku": "BT-02", "name": "Tấm lưới nhôm lọc chắn mỡ chụp hút", "type": "Tồn NVL", "uom": "CHIẾC", "rate_per_pax": 0.0000, "substitute": "", "note": "Ngâm tẩy luân phiên • Min SS: 20 chiếc"},

    # 5C. BAO BÌ & TIÊU HAO (Khu Phục Vụ Sảnh & Đóng Gói)
    {"group": "BAO BÌ & TIÊU HAO", "sku": "BB-01", "name": "Túi hút chân không PA/PE cấp đông", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0040, "substitute": "", "note": "Chia phần bảo quản thịt sơ chế • Min SS: 50 kg"},
    {"group": "BAO BÌ & TIÊU HAO", "sku": "BB-02", "name": "Cuộn tem nhãn in nhiệt mã vạch/FEFO", "type": "Tồn NVL", "uom": "CUỘN", "rate_per_pax": 0.0020, "substitute": "", "note": "1000 tem/cuộn • Dán nhãn hạn dùng FEFO"},
    {"group": "BAO BÌ & TIÊU HAO", "sku": "BB-03", "name": "Màng bọc thực phẩm co giãn PE 45cm", "type": "Prep", "uom": "CUỘN", "rate_per_pax": 0.0050, "substitute": "", "note": "Bọc khay trữ thịt & panchan trong ca"},
    {"group": "BAO BÌ & TIÊU HAO", "sku": "BB-04", "name": "Khăn giấy lụa rút để bàn (Gói)", "type": "Prep", "uom": "GÓI", "rate_per_pax": 0.2500, "substitute": "", "note": "1 gói/bàn/lượt • Thùng 30 gói • Trạm sảnh"},
    {"group": "BAO BÌ & TIÊU HAO", "sku": "BB-05", "name": "Tạp dề vải không dệt dùng 1 lần", "type": "Prep", "uom": "CHIẾC", "rate_per_pax": 0.5000, "substitute": "", "note": "0.5 chiếc/khách ăn nướng • Trạm sảnh"},
    {"group": "BAO BÌ & TIÊU HAO", "sku": "BB-06", "name": "Giấy lót bàn ăn K-BBQ (Placemat A3)", "type": "Prep", "uom": "TỜ", "rate_per_pax": 1.0000, "substitute": "", "note": "1 tờ/khách • Giấy Kraft hướng dẫn nướng"},

    # 6. HÓA CHẤT & VỆ SINH (Khu Rửa Bát & Tạp Vụ - Steward)
    {"group": "HÓA CHẤT & VỆ SINH", "sku": "HC-01", "name": "Dung dịch ngâm tẩy vỉ nướng mỡ cháy", "type": "Prep", "uom": "L", "rate_per_pax": 0.0080, "substitute": "", "note": "0.5 Lít/100 vỉ ngâm tẩy • Can 20L • Khu rửa vỉ"},
    {"group": "HÓA CHẤT & VỆ SINH", "sku": "HC-02", "name": "Nước lau sàn sinh học bóc tách dầu mỡ", "type": "Prep", "uom": "L", "rate_per_pax": 0.0060, "substitute": "", "note": "1 Lít/ngày/150m2 • Tỷ lệ pha 1:50 • Tạp vụ"},
    {"group": "HÓA CHẤT & VỆ SINH", "sku": "HC-03", "name": "Nước rửa máy rửa bát tự động (Detergent)", "type": "Prep", "uom": "L", "rate_per_pax": 0.0050, "substitute": "", "note": "Can 20L • Bơm tự động máy rửa bát"},
    {"group": "HÓA CHẤT & VỆ SINH", "sku": "HC-04", "name": "Nước trợ xả làm khô bóng (Rinse Aid)", "type": "Prep", "uom": "L", "rate_per_pax": 0.0025, "substitute": "", "note": "Can 20L • Tráng sấy khô nhanh chén đĩa"},
    {"group": "HÓA CHẤT & VỆ SINH", "sku": "HC-05", "name": "Men vi sinh bóc tách bẫy mỡ (Grease Trap)", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0005, "substitute": "", "note": "100g/bể mỡ/tuần • Khu xử lý nước thải bếp"},
    {"group": "HÓA CHẤT & VỆ SINH", "sku": "HC-06", "name": "Cồn y tế sát khuẩn 70 độ", "type": "Prep", "uom": "L", "rate_per_pax": 0.0030, "substitute": "", "note": "Can 5L / bình xịt 500ml • Vệ sinh bàn & bếp"},
]


def main():
    df = pd.read_excel(EXCEL_PATH)
    df['sku'] = df['sku'].astype(str).str.strip()
    df['substitute'] = df['substitute'].fillna('')
    df['note'] = df['note'].fillna('')
    df['rate_per_pax'] = df['rate_per_pax'].fillna(0.0)

    records = []
    existing_skus = set()

    # Cập nhật lại group & rate đã hiệu chỉnh theo Benchmark cho các SKU đã tồn tại
    SKU_GROUP_OVERRIDE['DU-13'] = 'ĐỒ UỐNG LON & CHAI'
    SKU_GROUP_OVERRIDE['DU-17'] = 'ĐỒ UỐNG LON & CHAI'
    BENCHMARK_RATE_CALIBRATION = {
        'NL-01': 0.1250,
        'NL-02': 0.4200,
    }

    for _, r in df.iterrows():
        sku = str(r['sku'])
        name = str(r['name']).strip()
        # Tách mã SKU bị trùng trong dữ liệu gốc giữa "Sườn heo cắt dọc SBU" và "Sốt Salad H1" (cùng mã 35000209)
        if sku == '35000209' and 'Sườn heo' in name:
            sku = '35000209-H'
            new_group = 'THỊT HEO & GÀ'
        else:
            old_group = str(r['group']).strip()
            new_group = SKU_GROUP_OVERRIDE.get(sku, DEFAULT_GROUP_MAP.get(old_group, old_group))
        records.append({
            'stt': 0,
            'group': new_group,
            'sku': sku,
            'name': name,
            'type': str(r['type']).strip(),
            'uom': str(r['uom']).strip().upper(),
            'rate_per_pax': float(BENCHMARK_RATE_CALIBRATION.get(sku, r['rate_per_pax'])),
            'substitute': str(r['substitute']).strip(),
            'note': str(r['note']).strip(),
        })
        existing_skus.add(sku)

    # Thêm các vật tư phi thực phẩm & đồ uống lon/chai nếu chưa có
    added_count = 0
    for item in EXTRA_ITEMS:
        if item['sku'] not in existing_skus:
            records.append({
                'stt': 0,
                'group': item['group'],
                'sku': item['sku'],
                'name': item['name'],
                'type': item['type'],
                'uom': item['uom'].upper(),
                'rate_per_pax': float(item['rate_per_pax']),
                'substitute': item['substitute'],
                'note': item['note'],
            })
            existing_skus.add(item['sku'])
            added_count += 1

    # Sắp xếp toàn bộ theo đúng thứ tự 6 khu vực nhà hàng
    group_rank = {g: idx for idx, g in enumerate(GROUP_ORDER)}
    records.sort(key=lambda x: (group_rank.get(x['group'], 99), x['name']))

    for idx, rec in enumerate(records, 1):
        rec['stt'] = idx

    # 1. Lưu lại Excel chuẩn ERP
    out_df = pd.DataFrame(records)
    out_df.to_excel(EXCEL_PATH, index=False)
    print(f"[1/3] Đã lưu {len(records)} mã hàng (bổ sung {added_count} mã mới) vào {EXCEL_PATH}")

    # 2. Lưu lại items_data.json
    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    print(f"[2/3] Đã đồng bộ {len(records)} mã hàng sang {JSON_PATH}")

    # 3. Đồng bộ bảng tbl_items trong SQLite (giữ nguyên các bảng khác)
    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        for rec in records:
            rate = rec['rate_per_pax']
            cur.execute("""
                INSERT INTO tbl_items (item_sku, item_name, item_group, item_type, uom, rate_per_pax, min_ss_safety, substitute, note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(item_sku) DO UPDATE SET
                    item_name = excluded.item_name,
                    item_group = excluded.item_group,
                    item_type = excluded.item_type,
                    uom = excluded.uom,
                    rate_per_pax = excluded.rate_per_pax,
                    substitute = excluded.substitute,
                    note = excluded.note
            """, (
                rec['sku'], rec['name'], rec['group'], rec['type'], rec['uom'],
                rate, round(rate * 150 * 0.25, 2), rec['substitute'], rec['note']
            ))
        conn.commit()
        total_db = cur.execute("SELECT COUNT(*) FROM tbl_items").fetchone()[0]
        conn.close()
        print(f"[3/3] Đã đồng bộ tbl_items trong SQLite ({total_db} mã hàng)")

    print("\n=== THỐNG KÊ PHÂN BỔ THEO 15 NHÓM / 6 KHU VỰC ===")
    for g in GROUP_ORDER:
        cnt = sum(1 for r in records if r['group'] == g)
        print(f"  - {g:25s}: {cnt:2d} mã")


if __name__ == '__main__':
    main()
