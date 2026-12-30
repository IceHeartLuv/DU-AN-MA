# -*- coding: utf-8 -*-
"""
BỔ SUNG VÀ HỢP NHẤT TOÀN BỘ DANH MỤC THỊT NƯỚNG SƠ CHẾ, SỐT ƯỚP & GIA VỊ CHUẨN GOGI / GGG
Trích xuất từ 3 ảnh bổ sung mới:
- Nhóm Thịt Bò/Heo/Gà/Hải Sản sơ chế, ướp xốt Gabil, xốt Bulgogi
- Các mã thay thế (Substitute Meat Cuts)
- Phô mai Mozzarella, Sốt cơm trộn, Sốt Tokbokki, Tương đậu vàng HQ, Xì dầu Mongo...
"""

import sys
import os
import pandas as pd
import openpyxl

sys.stdout.reconfigure(encoding='utf-8')
print("=== BẮT ĐẦU CẬP NHẬT BỔ SUNG NGUYÊN VẬT LIỆU MỚI ===")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'data'))
EXCEL_PATH = os.path.join(DATA_DIR, "He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx")
CATALOG_PATH = os.path.join(DATA_DIR, "Danh_Muc_NVL_Chuan_ERP_GGG.xlsx")

# 1. DANH SÁCH BỔ SUNG MỚI TỪ 3 ẢNH
NEW_ITEMS = [
    # --- THỊT BÒ SƠ CHẾ & ƯỚP SỐT GABIL (LÕI DANH MỤC K-BBQ) ---
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35001575", "name": "Dẻ sườn bò ND lọc gân sơ - thịt lạnh", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0171, "substitute": None, "note": "Dẻ sườn cắt mộc/lạnh"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35001574", "name": "Diềm cơ bụng bò lọc gân sơ - thịt lạnh", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0044, "substitute": None, "note": "Thịt diềm bụng cao cấp"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35001491", "name": "Lõi vai bò sơ chế - thịt lạnh", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0179, "substitute": "35000256 (Lõi vai ngũ cốc) / 10007758 (Thăn cổ bò Úc)", "note": "Món bò chủ lực (Có 2 mã thay thế)"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35000256", "name": "Lõi vai bò ngũ cốc ướp Gabil", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0143, "substitute": None, "note": "Thay thế cho Lõi vai sơ chế"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "10007758", "name": "Thăn cổ bò Úc - chuck tender", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0067, "substitute": None, "note": "Thay thế cho Lõi vai sơ chế"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35001769", "name": "Rẻ sườn bò ngắn lọc gân sơ", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0632, "substitute": None, "note": "Tỷ lệ tiêu thụ rất cao (63.2g/khách)"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35000148", "name": "Ba chỉ bò bào Gogi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0266, "substitute": "35000156 (Ba chỉ bò cắt dọc)", "note": "Món bò bán chạy nhất (Có mã thay thế)"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35000156", "name": "Ba chỉ bò cắt dọc", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0162, "substitute": None, "note": "Thay thế cho Ba chỉ bò bào"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35002978", "name": "Gù bò bào 1.6-1.8 mm", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0302, "substitute": "35002966 (Gù bò sơ chế cắt 2cm)", "note": "Món gù bò nướng (Có mã thay thế)"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35002966", "name": "Gù bò sơ chế cắt 2cm thịt lạnh", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0222, "substitute": None, "note": "Thay thế cho Gù bò bào"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35002845", "name": "Bẹ gầu bò ướp Gabil Gogi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0148, "substitute": None, "note": "Ướp xốt Galbi"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35001852", "name": "Dẻ sườn vụn ướp Gabil", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0154, "substitute": "35002946 (Dẻ sườn bò ND ướp Galbi ALC)", "note": "Ướp sốt nướng"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35002946", "name": "Dẻ sườn bò ND ướp xốt Galbi (ALC)", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0034, "substitute": None, "note": "Gọi món cao cấp"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35001227", "name": "Sườn bò có xương ướp sốt Gogi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0033, "substitute": None, "note": "Sườn bò LA nướng xốt"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35001573", "name": "Sườn bò có xương 1.5cm - thịt lạnh", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0063, "substitute": None, "note": "Sườn bò nướng mộc"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35000134", "name": "Sườn bò cắt thanh 1.5cm", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0017, "substitute": "35000196 (Sườn non rút xương 1.2cm) / 35000126 (Sườn non cắt 14cm)", "note": "Có 2 mã thay thế"},
    {"group": "THỊT BÒ SƠ CHẾ", "sku": "35000196", "name": "Sườn non bò Mỹ rút xương 1.2cm", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0005, "substitute": None, "note": "Thay thế sườn bò thanh"},

    # --- THỊT HEO & GÀ SƠ CHẾ ---
    {"group": "THỊT HEO & GÀ", "sku": "35001994", "name": "Ba chỉ heo cắt lát 3.5cm - thịt lạnh", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0215, "substitute": "35002972 (Ba chỉ heo cắt GG) / 10005670 (Ba chỉ tươi ko da) / 10005856 (Nạc đầu giòn)", "note": "Samgyeopsal dày bản (Có 3 mã thay thế)"},
    {"group": "THỊT HEO & GÀ", "sku": "35002972", "name": "Ba chỉ heo cắt GG", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0095, "substitute": None, "note": "Thay thế ba chỉ lát 3.5cm"},
    {"group": "THỊT HEO & GÀ", "sku": "10005670", "name": "Ba chỉ heo tươi không da GG", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0061, "substitute": None, "note": "Thay thế ba chỉ lát 3.5cm"},
    {"group": "THỊT HEO & GÀ", "sku": "10005856", "name": "Nạc đầu giòn heo tươi - GG", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0035, "substitute": None, "note": "Nạc giòn heo nướng"},
    {"group": "THỊT HEO & GÀ", "sku": "10001139", "name": "Má heo đông lạnh", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0300, "substitute": None, "note": "Má heo nướng giòn sần sật (30g/khách)"},
    {"group": "THỊT HEO & GÀ", "sku": "10001197", "name": "Thịt nạc dăm (cổ heo) đông lạnh Brasil", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0085, "substitute": None, "note": "Nạc dăm nướng"},
    {"group": "THỊT HEO & GÀ", "sku": "35002967", "name": "Nạc vai heo ướp xốt Galbi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0080, "substitute": None, "note": "Ướp sốt nướng"},
    {"group": "THỊT HEO & GÀ", "sku": "35000127", "name": "Sườn heo ướp sốt Gabil", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0071, "substitute": None, "note": "Sườn heo nướng Galbi"},
    {"group": "THỊT HEO & GÀ", "sku": "35002413", "name": "Thịt heo ướp xốt xào cay", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0006, "substitute": None, "note": "Món xào cay kiểu Hàn"},
    {"group": "THỊT HEO & GÀ", "sku": "35000209", "name": "Sườn heo cắt dọc SBU", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0016, "substitute": None, "note": "Sườn nướng tảng"},
    {"group": "THỊT HEO & GÀ", "sku": "35002614", "name": "Thịt gà ướp xốt GG", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0055, "substitute": None, "note": "Gà nướng sốt"},

    # --- HẢI SẢN ---
    {"group": "HẢI SẢN", "sku": "10007108", "name": "Bạch tuộc ĐL 3 con/kg", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0101, "substitute": None, "note": "Bạch tuộc nướng sốt cay (10.1g/khách)"},
    {"group": "HẢI SẢN", "sku": "10005620", "name": "Tôm Sú ĐL 26-30 Con/Kg", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0040, "substitute": None, "note": "Tôm nướng buffet/ALC"},

    # --- GIA VỊ, SỐT ƯỚP & NƯỚC SỐT CHUẨN ---
    {"group": "GIA VỊ & SỐT", "sku": "35002968", "name": "Xốt Bulgogi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0126, "substitute": None, "note": "Sốt ướp Bulgogi"},
    {"group": "GIA VỊ & SỐT", "sku": "35000042", "name": "Sốt cơm trộn", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0022, "substitute": None, "note": "Sốt tương ớt trộn Bibimbap"},
    {"group": "GIA VỊ & SỐT", "sku": "35000051", "name": "Sốt xào Tokbokki Gogi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0041, "substitute": None, "note": "Nước sốt bánh gạo cay"},
    {"group": "GIA VỊ & SỐT", "sku": "10000197", "name": "Sốt Coleslaw 1kg/gói", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0122, "substitute": None, "note": "Trộn salad bắp cải"},
    {"group": "GIA VỊ & SỐT", "sku": "10003975", "name": "Tương cà Ottogi 500g", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0016, "substitute": None, "note": "Nấu sốt & chấm"},
    {"group": "GIA VỊ & SỐT", "sku": "16000040", "name": "Tương đậu vàng (Hàn Quốc) 14kg/thùng", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0016, "substitute": None, "note": "Nấu canh súp tương Doenjang"},
    {"group": "GIA VỊ & SỐT", "sku": "16000152", "name": "Xì dầu Mongo HQ 13L/ Thùng", "type": "Prep", "uom": "L", "rate_per_pax": 0.0004, "substitute": None, "note": "Nước tương nguyên bản Hàn Quốc"},
    {"group": "GIA VỊ & SỐT", "sku": "16000402", "name": "Nước sốt Mirin 18L/thùng", "type": "Prep", "uom": "L", "rate_per_pax": 0.0012, "substitute": None, "note": "Rượu gia vị Mirin khử tanh & tạo bóng"},
    {"group": "GIA VỊ & SỐT", "sku": "16000242", "name": "Hạt tiêu đen 200g/ Gói", "type": "Tồn NVL", "uom": "PAK", "rate_per_pax": 0.0009, "substitute": None, "note": "Ướp thịt & nấu sốt"},
    {"group": "GIA VỊ & SỐT", "sku": "10005213", "name": "Bột hạt cây tía tô Hàn Quốc 1kg/ gói", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0000, "substitute": None, "note": "Gia vị truyền thống Hàn"},
    {"group": "GIA VỊ & SỐT", "sku": "35000093", "name": "Sốt ướp tỏi Sumo", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0030, "substitute": None, "note": "Sốt ướp tỏi"},

    # --- TINH BỘT & PHÔ MAI ---
    {"group": "TINH BỘT", "sku": "35000091", "name": "Nước mỳ lạnh 350g/pak", "type": "Tồn NVL", "uom": "PAK", "rate_per_pax": 0.0050, "substitute": None, "note": "Mỳ lạnh Naengmyeon"},
    {"group": "SỮA & PHÔ MAI", "sku": "10011828", "name": "Phô mai bào mozzarella 1kg dairy delight", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0132, "substitute": None, "note": "Bắp nướng phô mai & tokbokki kéo sợi (13.2g/khách)"}
]

# 2. ĐỌC FILE CATALOG HIỆN TẠI VÀ HỢP NHẤT
df_existing = pd.read_excel(CATALOG_PATH)
df_new = pd.DataFrame(NEW_ITEMS)

# Hợp nhất và loại bỏ trùng SKU
df_combined = pd.concat([df_existing, df_new], ignore_index=True)
df_combined.drop_duplicates(subset=['sku'], keep='last', inplace=True)
df_combined['stt'] = range(1, len(df_combined) + 1)

cols_order = ['stt', 'group', 'sku', 'name', 'type', 'uom', 'rate_per_pax', 'substitute', 'note']
df_combined = df_combined[cols_order]

print(f"-> Tổng số lượng NVL & Món Prep sau khi hợp nhất: {len(df_combined)} mặt hàng!")

# 3. GHI ĐÈ VÀO FILE EXCEL MASTER VÀ WORKBOOK CHÍNH
df_combined.to_excel(CATALOG_PATH, sheet_name='Danh_Muc_NVL_Chuan_ERP', index=False)
print(f"-> Đã cập nhật file riêng cho Bếp trưởng: {CATALOG_PATH}")

with pd.ExcelWriter(EXCEL_PATH, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
    df_combined.to_excel(writer, sheet_name='Danh_Muc_ERP_Thuc_Te_Bep', index=False)
print(f"-> Đã đồng bộ Sheet Danh_Muc_ERP_Thuc_Te_Bep trong: {EXCEL_PATH}")

print("=== HOÀN TẤT BỔ SUNG NGUYÊN VẬT LIỆU MỚI! ===")
