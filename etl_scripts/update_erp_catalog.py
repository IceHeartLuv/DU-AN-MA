# -*- coding: utf-8 -*-
"""
CẬP NHẬT DANH MỤC NGUYÊN VẬT LIỆU CHUẨN ERP BẾP & HỆ SỐ TIÊU HAO THỰC TẾ
Trích xuất từ dữ liệu thực tế hệ thống quản lý bếp chuỗi nhà hàng (GoGi / Golden Gate Group)
Bao gồm: Mã SKU, Tên NVL, Phân loại (Tồn NVL vs Prep), ĐVT, Hệ số định mức/khách, Mã thay thế
"""

import sys
import os
import pandas as pd
import openpyxl

sys.stdout.reconfigure(encoding='utf-8')
print("=== BẮT ĐẦU CẬP NHẬT DANH MỤC ERP BẾP THỰC TẾ ===")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'data'))
EXCEL_PATH = os.path.join(DATA_DIR, "He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx")

# DỮ LIỆU ĐẦY ĐỦ TRÍCH XUẤT TỪ 5 ẢNH HỆ THỐNG ERP BẾP
ERP_KITCHEN_ITEMS = [
    # --- PROTEIN & THỰC PHẨM ĐÔNG LẠNH ---
    {"stt": 1, "group": "PROTEIN", "sku": "35002184", "name": "Cuộn đùi heo Hàn Quốc SBU", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0051, "substitute": None, "note": "Sơ chế cuộn thái mỏng"},
    {"stt": 2, "group": "PROTEIN", "sku": "10001114", "name": "Rảo cá ngừ", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0020, "substitute": None, "note": "Làm salad cá ngừ"},
    {"stt": 3, "group": "PROTEIN", "sku": "10001236", "name": "Trứng gà tươi", "type": "Prep", "uom": "QUA", "rate_per_pax": 0.4634, "substitute": None, "note": "Cơm trộn, bánh xèo, panchan"},
    {"stt": 4, "group": "PROTEIN", "sku": "10004285", "name": "Mandu nhân thịt 1.5kg/pak", "type": "Prep", "uom": "PAK", "rate_per_pax": 0.0080, "substitute": None, "note": "Món khai vị buffet"},
    {"stt": 5, "group": "PROTEIN", "sku": "10001242", "name": "Thanh cua ĐL 500gr/gói", "type": "Prep", "uom": "PAK", "rate_per_pax": 0.0026, "substitute": None, "note": "Khai vị & salad"},
    {"stt": 6, "group": "PROTEIN", "sku": "10005717", "name": "Mực Ống ĐL Làm Sạch 6-10 Con/Kg (FGC)", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0042, "substitute": None, "note": "Dùng đổ bánh xèo & nấu tok"},
    {"stt": 7, "group": "PROTEIN", "sku": "10000322", "name": "Tôm nõn hấp size 30-40", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0024, "substitute": None, "note": "Dùng đổ bánh xèo & nấu tok"},
    {"stt": 8, "group": "PROTEIN", "sku": "35000157", "name": "Thịt bò úc đông lạnh cắt", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0015, "substitute": None, "note": "Món xào & canh súp"},
    {"stt": 9, "group": "PROTEIN", "sku": "10003296", "name": "Chả cá Sajo Daerim 1kg/gói", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0017, "substitute": None, "note": "Nấu tokbokki & lẩu"},
    {"stt": 10, "group": "PROTEIN", "sku": "10001245", "name": "Xúc xích tiêu 500gr/gói", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0029, "substitute": "10001241 (Xúc xích nấm xông khói)", "note": "Có mã thay thế"},
    {"stt": 11, "group": "PROTEIN", "sku": "35002777", "name": "Sườn bò ninh 0.75kg/pak", "type": "Tồn NVL", "uom": "PAK", "rate_per_pax": 0.0057, "substitute": None, "note": "Canh sườn bò hoàng gia"},
    {"stt": 12, "group": "PROTEIN", "sku": "35002873", "name": "Lòng bò xào kim chi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0007, "substitute": None, "note": "Món nhắm đặc biệt"},

    # --- RAU - CỦ - QUẢ TƯƠI ---
    {"stt": 13, "group": "RAU-QUẢ", "sku": "10000237", "name": "Cam sành Sài Gòn 4-5 quả/kg", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0039, "substitute": None, "note": "Nước ép cam tươi"},
    {"stt": 14, "group": "RAU-QUẢ", "sku": "10000239", "name": "Chanh xanh 15-25 quả/kg", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0055, "substitute": None, "note": "Pha nước sốt & nước chanh"},
    {"stt": 15, "group": "RAU-QUẢ", "sku": "10000235", "name": "Dưa hấu ruột đỏ - Watermelon", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0312, "substitute": None, "note": "Tráng miệng & ép nước"},
    {"stt": 16, "group": "RAU-QUẢ", "sku": "10000232", "name": "Táo đường >= 200gram/quả", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0080, "substitute": None, "note": "Nấu sốt & salad"},
    {"stt": 17, "group": "RAU-QUẢ", "sku": "10000737", "name": "Bắp cải >= 400gram/cây", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0109, "substitute": None, "note": "Salad & rau xào"},
    {"stt": 18, "group": "RAU-QUẢ", "sku": "10000739", "name": "Bắp cải tím", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0044, "substitute": None, "note": "Salad bắp cải tím"},
    {"stt": 19, "group": "RAU-QUẢ", "sku": "10000726", "name": "Cà rốt 200 - 400gr/củ", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0173, "substitute": None, "note": "Salad & panchan"},
    {"stt": 20, "group": "RAU-QUẢ", "sku": "10000807", "name": "Cải ngọt, làm sạch, cắt gốc", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0048, "substitute": None, "note": "Rau ăn lẩu"},
    {"stt": 21, "group": "RAU-QUẢ", "sku": "10000717", "name": "Cải thảo >= 800gram/cây", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0126, "substitute": None, "note": "Rau lẩu & xào"},
    {"stt": 22, "group": "RAU-QUẢ", "sku": "10000824", "name": "Dưa chuột bao tử Đà Lạt", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0394, "substitute": None, "note": "Panchan & ăn kèm thịt"},
    {"stt": 23, "group": "RAU-QUẢ", "sku": "16000310", "name": "Hành lá nguyên cây cắt gốc", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0051, "substitute": None, "note": "Salad hành & gia vị"},
    {"stt": 24, "group": "RAU-QUẢ", "sku": "10000757", "name": "Hành paro dài <= 40cm", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0135, "substitute": None, "note": "Nấu nước dùng & ướp"},
    {"stt": 25, "group": "RAU-QUẢ", "sku": "10000732", "name": "Hành tây 150gr up", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0096, "substitute": None, "note": "Nướng kèm & nấu sốt"},
    {"stt": 26, "group": "RAU-QUẢ", "sku": "10000845", "name": "Lá nhíp (Lá mè Hàn Quốc)", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0143, "substitute": None, "note": "Rau cuốn thịt nướng (Cảnh báo đỏ 1.1kg)"},
    {"stt": 27, "group": "RAU-QUẢ", "sku": "16000312", "name": "Ớt kim đỏ cay", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0002, "substitute": None, "note": "Gia vị chấm cay"},
    {"stt": 28, "group": "RAU-QUẢ", "sku": "10000798", "name": "Ớt sừng xanh dài 10-12cm", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0026, "substitute": "10000733 (Ớt chuông xanh) / 10000728 (Ớt đỏ Nhật)", "note": "Ăn kèm thịt nướng (Có 2 mã thay thế)"},
    {"stt": 29, "group": "RAU-QUẢ", "sku": "16000094", "name": "Tỏi bóc vỏ - garlic", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0052, "substitute": None, "note": "Tỏi nướng & xay sốt"},
    {"stt": 30, "group": "RAU-QUẢ", "sku": "10000764", "name": "Xà lách trắng cuộn", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0079, "substitute": None, "note": "Cuốn thịt nướng"},
    {"stt": 31, "group": "RAU-QUẢ", "sku": "10000730", "name": "Xà lách xoăn (Lola xanh)", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0043, "substitute": None, "note": "Cuốn thịt nướng"},
    {"stt": 32, "group": "RAU-QUẢ", "sku": "10000438", "name": "Ngô ngọt nguyên hạt Thái Lan 425g", "type": "Prep", "uom": "BOX", "rate_per_pax": 0.0061, "substitute": None, "note": "Salad ngô & phô mai nướng"},
    {"stt": 33, "group": "RAU-QUẢ", "sku": "10000249", "name": "Quả Lê >= 200g/quả", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0050, "substitute": None, "note": "Nấu sốt Galbi & salad"},
    {"stt": 34, "group": "RAU-QUẢ", "sku": "10000680", "name": "Nấm tiên (đùi gà)", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0215, "substitute": None, "note": "Nấm nướng kèm thịt"},
    {"stt": 35, "group": "RAU-QUẢ", "sku": "10000687", "name": "Nấm Tràm trắng (kim châm)", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0043, "substitute": None, "note": "Bò cuộn nấm & nướng"},
    {"stt": 36, "group": "RAU-QUẢ", "sku": "10000686", "name": "Nấm vị cua nâu (linh chi nâu)", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0020, "substitute": None, "note": "Nấm nướng & lẩu"},

    # --- MÓN PHỤ & PANCHAN CHẾ BIẾN ---
    {"stt": 37, "group": "MÓN PHỤ", "sku": "70000452", "name": "Kem Caramen Flan cake", "type": "Tồn NVL", "uom": "BOX", "rate_per_pax": 0.2561, "substitute": None, "note": "Tráng miệng buffet (25% khách dùng)"},
    {"stt": 38, "group": "MÓN PHỤ", "sku": "10005926", "name": "Bánh sữa dừa 25g/cái", "type": "Prep", "uom": "PCS", "rate_per_pax": 0.0732, "substitute": None, "note": "Tráng miệng buffet"},
    {"stt": 39, "group": "MÓN PHỤ", "sku": "10009804", "name": "Kim Chi Cải Thảo Nhập Khẩu", "type": "Prep", "uom": "KG", "rate_per_pax": 0.1220, "substitute": None, "note": "Panchan chủ lực (122g/khách)"},
    {"stt": 40, "group": "MÓN PHỤ", "sku": "10011470", "name": "Panchan ớt ngâm tương", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0122, "substitute": None, "note": "Panchan kèm thịt"},
    {"stt": 41, "group": "MÓN PHỤ", "sku": "10003847", "name": "Vừng vàng rang chín 1kg/gói", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0015, "substitute": None, "note": "Rắc sốt & cơm trộn"},
    {"stt": 42, "group": "MÓN PHỤ", "sku": "35003031", "name": "Củ đậu cắt sẵn salad", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0141, "substitute": None, "note": "Salad hoa quả"},
    {"stt": 43, "group": "MÓN PHỤ", "sku": "35003030", "name": "Lê cắt sẵn salad", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0144, "substitute": None, "note": "Salad hoa quả"},
    {"stt": 44, "group": "MÓN PHỤ", "sku": "35003032", "name": "Táo cắt sẵn salad", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0155, "substitute": None, "note": "Salad hoa quả"},
    {"stt": 45, "group": "MÓN PHỤ", "sku": "10001246", "name": "Đậu hũ lụa (vị nguyên)", "type": "Tồn NVL", "uom": "BOX", "rate_per_pax": 0.0122, "substitute": None, "note": "Canh kim chi & lẩu"},
    {"stt": 46, "group": "MÓN PHỤ", "sku": "10007262", "name": "Lá kim vụn ăn liền Garimi 400g", "type": "Prep", "uom": "PAK", "rate_per_pax": 0.0007, "substitute": None, "note": "Cơm trộn & cơm nắm"},
    {"stt": 47, "group": "MÓN PHỤ", "sku": "10003344", "name": "Mỳ đen tươi hàn quốc (ko gia vị) 2kg", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0024, "substitute": None, "note": "Mỳ tương đen Jajangmyeon"},

    # --- TINH BỘT & MỲ GẠO ---
    {"stt": 48, "group": "TINH BỘT", "sku": "10000020", "name": "Bánh tok xào", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0079, "substitute": None, "note": "Tokbokki phô mai cay"},
    {"stt": 49, "group": "TINH BỘT", "sku": "10000656", "name": "Bánh tok nấu (thái lát) 500g/gói", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0005, "substitute": None, "note": "Canh bánh tok"},
    {"stt": 50, "group": "TINH BỘT", "sku": "10000099", "name": "Bột bánh xèo Ottogi 500gr/gói", "type": "Prep", "uom": "PAK", "rate_per_pax": 0.0080, "substitute": None, "note": "Bánh xèo hải sản Hàn Quốc"},
    {"stt": 51, "group": "TINH BỘT", "sku": "10000124", "name": "Gạo nhật (kome)", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0338, "substitute": None, "note": "Nấu cơm trắng & cơm trộn (33.8g/khách)"},
    {"stt": 52, "group": "TINH BỘT", "sku": "10000670", "name": "Mỳ lẩu Jumbo Konero 100g/Gói", "type": "Tồn NVL", "uom": "PAK", "rate_per_pax": 0.0610, "substitute": None, "note": "Mỳ ăn kèm lẩu buffet"},
    {"stt": 53, "group": "TINH BỘT", "sku": "35000101", "name": "Mỳ Udon", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0020, "substitute": None, "note": "Lẩu & mỳ xào"},
    {"stt": 54, "group": "TINH BỘT", "sku": "10005030", "name": "Miến DANGMMYEON 13 kgs/thùng", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0007, "substitute": None, "note": "Miến trộn Japchae"},

    # --- GIA VỊ, SỐT & CỐT LẨU ---
    {"stt": 55, "group": "GIA VỊ & SỐT", "sku": "35002048", "name": "Sốt chấm thịt đặc biệt", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0488, "substitute": None, "note": "Nước chấm thịt nướng chính (48.8g/khách)"},
    {"stt": 56, "group": "GIA VỊ & SỐT", "sku": "35000076", "name": "Sốt chấm thịt gogi 2kg/gói", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0150, "substitute": None, "note": "Sốt đóng túi từ Bếp TT"},
    {"stt": 57, "group": "GIA VỊ & SỐT", "sku": "35002970", "name": "Sốt chấm Jeju", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0122, "substitute": None, "note": "Sốt chấm hải sản & thịt"},
    {"stt": 58, "group": "GIA VỊ & SỐT", "sku": "35001984", "name": "Sốt ngâm ke nhíp DL", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0122, "substitute": None, "note": "Ngâm lá mè"},
    {"stt": 59, "group": "GIA VỊ & SỐT", "sku": "35000062", "name": "Sốt Salad cá ngừ Gogi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0024, "substitute": None, "note": "Sốt trộn salad"},
    {"stt": 60, "group": "GIA VỊ & SỐT", "sku": "35000209", "name": "Sốt Salad H1", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0014, "substitute": None, "note": "Sốt salad hoa quả"},
    {"stt": 61, "group": "GIA VỊ & SỐT", "sku": "35000240", "name": "Sốt Salad mè đen", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0041, "substitute": None, "note": "Sốt mè đen"},
    {"stt": 62, "group": "GIA VỊ & SỐT", "sku": "10003870", "name": "Dầu mè Meizan 250ml/Chai", "type": "Tồn NVL", "uom": "BOT", "rate_per_pax": 0.0122, "substitute": None, "note": "Tẩm ướp thịt nướng"},
    {"stt": 63, "group": "GIA VỊ & SỐT", "sku": "10008056", "name": "Giấm táo Daesang 900ml/Chai", "type": "Prep", "uom": "BOT", "rate_per_pax": 0.0050, "substitute": None, "note": "Pha nước sốt"},
    {"stt": 64, "group": "GIA VỊ & SỐT", "sku": "16000090", "name": "Đường trắng", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0122, "substitute": None, "note": "Nấu sốt & nước đường"},
    {"stt": 65, "group": "GIA VỊ & SỐT", "sku": "16000159", "name": "Muối tinh nhỏ", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0016, "substitute": None, "note": "Gia vị mộc & sơ chế"},
    {"stt": 66, "group": "GIA VỊ & SỐT", "sku": "35002372", "name": "Cốt lẩu kim chi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0244, "substitute": None, "note": "Nước lẩu kim chi buffet"},
    {"stt": 67, "group": "GIA VỊ & SỐT", "sku": "35000023", "name": "Nước cốt lẩu Bulgogi", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0122, "substitute": None, "note": "Nước lẩu ngọt Hàn Quốc"},
    {"stt": 68, "group": "GIA VỊ & SỐT", "sku": "35001727", "name": "Nước dùng hoa quả", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0122, "substitute": None, "note": "Cốt nước dùng ngọt tự nhiên"},
    {"stt": 69, "group": "GIA VỊ & SỐT", "sku": "35001719", "name": "Nước lẩu Kabithang 2kg", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0610, "substitute": None, "note": "Nước lẩu sườn bò"},
    {"stt": 70, "group": "GIA VỊ & SỐT", "sku": "16000031", "name": "Dầu ăn Cái Lân/ FREDA 18kg", "type": "Tồn NVL", "uom": "KG", "rate_per_pax": 0.0086, "substitute": None, "note": "Chiên xào & làm bánh"},

    # --- ĐỒ UỐNG, SYRUP, SỮA & TRÁNG MIỆNG ---
    {"stt": 71, "group": "ĐỒ UỐNG", "sku": "35000053", "name": "Nước cốt trà quế", "type": "Prep", "uom": "KG", "rate_per_pax": 0.0150, "substitute": None, "note": "Trà quế tráng miệng truyền thống"},
    {"stt": 72, "group": "ĐỒ UỐNG", "sku": "10000707", "name": "Coke BiB 20L", "type": "Tồn NVL", "uom": "L", "rate_per_pax": 0.0062, "substitute": None, "note": "Siro máy rót tươi"},
    {"stt": 73, "group": "ĐỒ UỐNG", "sku": "10000708", "name": "Sprite BiB 10L", "type": "Tồn NVL", "uom": "L", "rate_per_pax": 0.0028, "substitute": None, "note": "Siro máy rót tươi"},
    {"stt": 74, "group": "ĐỒ UỐNG", "sku": "10000493", "name": "Monin Green Apple Syrup 700ml", "type": "Prep", "uom": "BOT", "rate_per_pax": 0.0007, "substitute": None, "note": "Pha chế soda & mocktail"},
    {"stt": 75, "group": "ĐỒ UỐNG", "sku": "10006870", "name": "Puree chanh dây có hạt Wonderful 1.3kg", "type": "Prep", "uom": "BOT", "rate_per_pax": 0.0033, "substitute": None, "note": "Nước chanh leo tươi"},
    {"stt": 76, "group": "ĐỒ UỐNG", "sku": "10006869", "name": "Puree dâu tây Wonderful 1.3kg/ Chai", "type": "Tồn NVL", "uom": "BOT", "rate_per_pax": 0.0017, "substitute": None, "note": "Nước gạo dâu"},
    {"stt": 77, "group": "ĐỒ UỐNG", "sku": "10011842", "name": "Bột làm khúc bạch và Pannacotta vị sữa", "type": "Prep", "uom": "PAK", "rate_per_pax": 0.0034, "substitute": None, "note": "Chè tráng miệng"},
    {"stt": 78, "group": "ĐỒ UỐNG", "sku": "10006744", "name": "Trà olong unitea 600g/ gói", "type": "Prep", "uom": "PAK", "rate_per_pax": 0.0007, "substitute": None, "note": "Ủ trà đầu ca"},
    {"stt": 79, "group": "SỮA & KEM", "sku": "10008923", "name": "Bột làm kem trà xanh cao cấp 1.4kg", "type": "Tồn NVL", "uom": "PAK", "rate_per_pax": 0.0066, "substitute": None, "note": "Máy làm kem tươi Matcha"},
    {"stt": 80, "group": "SỮA & KEM", "sku": "10006314", "name": "Bột làm kem vị sữa chua GGG- cao cấp 1.4kg", "type": "Tồn NVL", "uom": "PAK", "rate_per_pax": 0.0105, "substitute": None, "note": "Máy làm kem tươi sữa chua GGG"},
    {"stt": 81, "group": "SỮA & KEM", "sku": "10000426", "name": "Kem tươi", "type": "Tồn NVL", "uom": "L", "rate_per_pax": 0.0035, "substitute": None, "note": "Đồ uống béo & bánh"}
]

df_erp = pd.DataFrame(ERP_KITCHEN_ITEMS)
print(f"-> Đã nạp thành công {len(df_erp)} mặt hàng chuẩn ERP từ ảnh của bạn!")

# 1. GHI VÀO FILE EXCEL TỔNG THỂ
print(f"-> Đang ghi Sheet Danh_Muc_ERP_Thuc_Te_Bep vào {EXCEL_PATH}...")
with pd.ExcelWriter(EXCEL_PATH, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
    df_erp.to_excel(writer, sheet_name='Danh_Muc_ERP_Thuc_Te_Bep', index=False)

# 2. XUẤT RA FILE EXCEL RIÊNG CHO BỘ PHẬN BẾP
kitchen_catalog_path = os.path.join(DATA_DIR, "Danh_Muc_NVL_Chuan_ERP_GGG.xlsx")
df_erp.to_excel(kitchen_catalog_path, sheet_name='Danh_Muc_NVL_Chuan_ERP', index=False)
print(f"-> Đã tạo file riêng cho Bếp trưởng: {kitchen_catalog_path}")

print("=== HOÀN TẤT CẬP NHẬT DANH MỤC ERP BẾP! ===")
