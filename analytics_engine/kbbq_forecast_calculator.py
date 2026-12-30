# -*- coding: utf-8 -*-
"""
MODULE DỰ BÁO NHU CẦU & DỰ TRÙ NGUYÊN VẬT LIỆU THEO BÀN, KHU VỰC VÀ LỄ TẾT
Mô hình: Nhà hàng K-BBQ 24 bàn chia 3 khu A, B, C
- Khu A: 10 bàn 4 chỗ (40 ghế) - Mở thường trực
- Khu B: 8 bàn 6 chỗ (48 ghế) - Mở thường trực
- Khu C: 3 bàn 4 chỗ + 3 bàn 6 chỗ (30 ghế) - Mở cuối tuần hoặc kích hoạt khi A, B full bàn
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

# 1. CẤU HÌNH CÔNG SUẤT VẬN HÀNH 3 KHU A, B, C
RESTAURANT_LAYOUT = {
    'Zone_A': {'tables_4p': 10, 'tables_6p': 0, 'seats': 40, 'is_default_open': True},
    'Zone_B': {'tables_4p': 0, 'tables_6p': 8, 'seats': 48, 'is_default_open': True},
    'Zone_C': {'tables_4p': 3, 'tables_6p': 3, 'seats': 30, 'is_default_open': False}
}

# 2. MA TRẬN DỊP LỄ TẾT & HỆ SỐ PHỤ TẢI (VIETNAMESE HOLIDAY MATRIX)
HOLIDAY_CALENDAR = {
    '01-01': {'name': 'Tết Dương Lịch', 'multiplier': 2.1, 'alcohol_boost': 1.6},
    '02-14': {'name': 'Lễ Tình Nhân (Valentine)', 'multiplier': 1.8, 'alcohol_boost': 1.4},
    '03-08': {'name': 'Quốc Tế Phụ Nữ (8/3)', 'multiplier': 1.9, 'alcohol_boost': 1.3},
    '04-30': {'name': 'Giải Phóng Miền Nam (30/4)', 'multiplier': 2.2, 'alcohol_boost': 1.7},
    '05-01': {'name': 'Quốc Tế Lao Động (1/5)', 'multiplier': 2.2, 'alcohol_boost': 1.7},
    '09-02': {'name': 'Quốc Khánh (2/9)', 'multiplier': 2.2, 'alcohol_boost': 1.7},
    '10-20': {'name': 'Phụ Nữ Việt Nam (20/10)', 'multiplier': 2.0, 'alcohol_boost': 1.5},
    '12-24': {'name': 'Đêm Giáng Sinh (Noel 24/12)', 'multiplier': 2.1, 'alcohol_boost': 1.6},
    '12-25': {'name': 'Ngày Giáng Sinh (25/12)', 'multiplier': 1.8, 'alcohol_boost': 1.4},
    '12-31': {'name': 'Đêm Giao Thừa Dương Lịch', 'multiplier': 2.4, 'alcohol_boost': 2.0},
    # Tuần cao điểm Tất Niên & Tết Nguyên Đán
    'TAT_NIEN': {'name': 'Tuần Lễ Tất Niên Cuối Năm', 'multiplier': 2.3, 'alcohol_boost': 1.9},
    'TET_AM_LICH': {'name': 'Tết Nguyên Đán (Mùng 2 - Mùng 6)', 'multiplier': 2.4, 'alcohol_boost': 1.5}
}

# 3. ĐỊNH MỨC NGUYÊN VẬT LIỆU THEO KHÁCH VÀ THEO BÀN
NORMS = {
    'Meat_Beef_Raw_g': 320,      # Gram thịt bò thô/khách
    'Meat_Pork_Raw_g': 180,      # Gram thịt heo thô/khách
    'Meat_Poultry_Raw_g': 60,    # Gram thịt gà/hải sản/khách
    'Charcoal_kg_per_table': 0.45, # Kg than mùn cưa / bàn / lượt
    'Alcohol_Gel_cups': 1.5,     # Cốc cồn thạch / bàn / lượt
    'Grill_Changes': 3.5,        # Số lượt thay vỉ / bàn
    'Salad_Fresh_g': 120,        # Gram xà lách cuốn/khách
    'Perilla_Leaves_pcs': 5,     # Chiếc lá mè/khách
    'Beer_Tiger_Cans': 0.65,     # Lon bia / khách (bình quân)
    'Soju_Bottles': 0.14,        # Chai Soju / khách
    'Soft_Drinks_Cans': 0.50,    # Lon nước ngọt / khách
    'Watermelons_Fresh_kg': 0.05 # Kg dưa hấu tươi / khách
}

def calculate_capacity_and_turns(is_weekend, is_holiday, booked_pax=0):
    """
    Tính toán số bàn và số ghế hoạt động theo quy tắc khu A, B, C:
    - Khu A (10 bàn 4 = 40 ghế) & Khu B (8 bàn 6 = 48 ghế) = 18 bàn (88 ghế)
    - Khu C (3 bàn 4 + 3 bàn 6 = 30 ghế) chỉ mở khi:
      + Cuối tuần (Thứ 6, 7, CN)
      + HOẶC ngày lễ
      + HOẶC ngày thường nhưng lượng khách đặt trước vượt quá công suất Khu A + B
    """
    open_zones = ['A', 'B']
    active_tables_4 = 10
    active_tables_6 = 8
    
    # Kiểm tra điều kiện mở Khu C
    trigger_c = False
    if is_weekend or is_holiday:
        trigger_c = True
    elif booked_pax > 88 * 0.70: # Nếu khách đặt vượt 70% công suất A+B thì mở C đón đầu
        trigger_c = True
        
    if trigger_c:
        open_zones.append('C')
        active_tables_4 += 3
        active_tables_6 += 3
        
    total_active_tables = active_tables_4 + active_tables_6
    total_active_seats = (active_tables_4 * 4) + (active_tables_6 * 6)
    
    # Hệ số xoay vòng bàn theo ngày:
    # Ca Trưa: Ngày thường 0.6 lượt, Cuối tuần 0.9 lượt, Lễ Tết 1.2 lượt
    # Ca Tối: Ngày thường 1.1 lượt, Cuối tuần 1.6 lượt, Lễ Tết 2.0 lượt
    if is_holiday:
        lunch_turns = 1.2
        dinner_turns = 2.0
    elif is_weekend:
        lunch_turns = 0.9
        dinner_turns = 1.6
    else:
        lunch_turns = 0.6
        dinner_turns = 1.1
        
    total_daily_turns = lunch_turns + dinner_turns
    max_daily_tables_served = round(total_active_tables * total_daily_turns)
    max_daily_pax_capacity = round(total_active_seats * total_daily_turns)
    
    return {
        'open_zones': open_zones,
        'trigger_c': trigger_c,
        'active_tables_4': active_tables_4,
        'active_tables_6': active_tables_6,
        'total_active_tables': total_active_tables,
        'total_active_seats': total_active_seats,
        'lunch_turns': lunch_turns,
        'dinner_turns': dinner_turns,
        'total_daily_turns': total_daily_turns,
        'max_daily_tables_served': max_daily_tables_served,
        'max_daily_pax_capacity': max_daily_pax_capacity
    }

def forecast_demand(date_str, booked_pax=0, special_event=None):
    """
    Dự báo lượng khách và tự động tính toán nhu cầu nguyên vật liệu chi tiết.
    - date_str: định dạng 'YYYY-MM-DD'
    - booked_pax: số khách đã đặt trước (lấy lúc 16h)
    - special_event: 'TAT_NIEN', 'TET_AM_LICH', hoặc None
    """
    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
    mm_dd = date_obj.strftime('%m-%d')
    dow = date_obj.weekday()
    dow_name = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ Nhật'][dow]
    is_weekend = dow in [4, 5, 6] # T6, T7, CN
    
    # Kiểm tra lễ tết
    holiday_info = None
    if special_event and special_event in HOLIDAY_CALENDAR:
        holiday_info = HOLIDAY_CALENDAR[special_event]
    elif mm_dd in HOLIDAY_CALENDAR:
        holiday_info = HOLIDAY_CALENDAR[mm_dd]
        
    is_holiday = holiday_info is not None
    holiday_name = holiday_info['name'] if is_holiday else 'Ngày hoạt động tiêu chuẩn'
    multiplier = holiday_info['multiplier'] if is_holiday else (1.4 if is_weekend else 1.0)
    alcohol_boost = holiday_info['alcohol_boost'] if is_holiday else (1.3 if is_weekend else 1.0)
    
    # Tính công suất theo phân khu A, B, C
    cap = calculate_capacity_and_turns(is_weekend, is_holiday, booked_pax)
    
    # Dự báo lượng khách:
    # Khách thực tế = Khách đặt trước (sau trừ hủy 8%) + Khách vãng lai (walk-in)
    no_show_rate = 0.05 if is_holiday else 0.08
    walk_in_ratio = 0.35 if is_holiday else (0.45 if is_weekend else 0.55)
    
    if booked_pax > 0:
        net_booked = booked_pax * (1 - no_show_rate)
        estimated_pax = net_booked / (1 - walk_in_ratio)
    else:
        # Nếu chưa có số đặt, ước lượng theo công suất bàn chuẩn
        baseline_pax = 110 if not is_weekend else 190
        estimated_pax = baseline_pax * (multiplier if is_holiday else 1.0)
        
    # Chặn trần công suất tối đa của nhà hàng
    final_expected_pax = int(min(round(estimated_pax), cap['max_daily_pax_capacity']))
    
    # Ước tính số bàn phục vụ thực tế (bình quân 4.2 khách/bàn)
    estimated_tables_served = int(min(round(final_expected_pax / 4.2), cap['max_daily_tables_served']))
    
    # === GIẢI MÃ BOM ĐỊNH LƯỢNG (BOM EXPLOSION) ===
    # 1. Thịt nướng rã đông
    beef_raw_kg = round((final_expected_pax * NORMS['Meat_Beef_Raw_g']) / 1000, 1)
    pork_raw_kg = round((final_expected_pax * NORMS['Meat_Pork_Raw_g']) / 1000, 1)
    poultry_raw_kg = round((final_expected_pax * NORMS['Meat_Poultry_Raw_g']) / 1000, 1)
    total_meat_kg = beef_raw_kg + pork_raw_kg + poultry_raw_kg
    
    # Kế hoạch rã đông 2 pha:
    # Pha 1: 75% rã đông sáng sớm (07:00)
    # Pha 2: 25% kích hoạt lúc 15:00 theo booking thực tế ca tối
    defrost_phase1_kg = round(total_meat_kg * 0.75, 1)
    defrost_phase2_kg = round(total_meat_kg * 0.25, 1)
    
    # 2. Nhiên liệu & Phi thực phẩm
    charcoal_kg = round(estimated_tables_served * NORMS['Charcoal_kg_per_table'], 1)
    charcoal_boxes = int(np.ceil(charcoal_kg / 10)) # Thùng 10kg
    alcohol_cups = int(round(estimated_tables_served * NORMS['Alcohol_Gel_cups']))
    grill_changes = int(round(estimated_tables_served * NORMS['Grill_Changes']))
    
    # 3. Rau củ quả tươi & Món phụ theo hệ số ERP thực tế
    salad_kg = round((final_expected_pax * NORMS['Salad_Fresh_g']) / 1000, 1)
    perilla_leaves = int(round(final_expected_pax * NORMS['Perilla_Leaves_pcs']))
    watermelon_kg = round(final_expected_pax * 0.0312, 1) # Chuẩn ERP 0.0312 kg/khách
    kimchi_kg = round(final_expected_pax * 0.1220, 1)     # Chuẩn ERP 0.1220 kg/khách
    cucumber_kg = round(final_expected_pax * 0.0394, 1)   # Chuẩn ERP 0.0394 kg/khách
    eggs_count = int(round(final_expected_pax * 0.4634))  # Chuẩn ERP 0.4634 quả/khách
    rice_kome_kg = round(final_expected_pax * 0.0338, 1)  # Chuẩn ERP 0.0338 kg/khách
    sauce_special_kg = round(final_expected_pax * 0.0488, 1) # Chuẩn ERP 0.0488 kg/khách
    flan_cake_box = int(round(final_expected_pax * 0.2561)) # Chuẩn ERP 0.2561 hộp/khách
    ramen_packs = int(round(final_expected_pax * 0.0610))   # Chuẩn ERP 0.0610 gói/khách
    
    # 4. Đồ uống làm lạnh sẵn quầy Bar
    beer_cans = int(round(final_expected_pax * NORMS['Beer_Tiger_Cans'] * alcohol_boost))
    beer_cases = int(np.ceil(beer_cans / 24)) # Thùng 24 lon
    soju_bottles = int(round(final_expected_pax * NORMS['Soju_Bottles'] * alcohol_boost))
    soju_cases = int(np.ceil(soju_bottles / 20)) # Thùng 20 chai
    soft_drinks = int(round(final_expected_pax * NORMS['Soft_Drinks_Cans']))
    
    return {
        'date': date_str,
        'day_of_week': dow_name,
        'holiday_name': holiday_name,
        'is_weekend': is_weekend,
        'is_holiday': is_holiday,
        'multiplier': multiplier,
        'booked_pax': booked_pax,
        'forecast_pax': final_expected_pax,
        'estimated_tables': estimated_tables_served,
        'zones_active': cap['open_zones'],
        'zone_c_open': cap['trigger_c'],
        'total_active_tables': cap['total_active_tables'],
        'total_active_seats': cap['total_active_seats'],
        # BOM Forecast
        'meat': {
            'beef_kg': beef_raw_kg,
            'pork_kg': pork_raw_kg,
            'poultry_kg': poultry_raw_kg,
            'total_meat_kg': total_meat_kg,
            'phase1_morning_defrost_kg': defrost_phase1_kg,
            'phase2_afternoon_defrost_kg': defrost_phase2_kg,
            # Chi tiết từng phần cắt theo chuẩn ERP GoGi thực tế
            'short_rib_re_suon_kg': round(final_expected_pax * 0.0632, 1),
            'beef_hump_gu_bo_kg': round(final_expected_pax * 0.0302, 1),
            'beef_short_plate_ba_chi_kg': round(final_expected_pax * 0.0266, 1),
            'beef_top_blade_loi_vai_kg': round(final_expected_pax * 0.0179, 1),
            'beef_rib_finger_de_suon_kg': round(final_expected_pax * 0.0171, 1),
            'pork_jowl_ma_heo_kg': round(final_expected_pax * 0.0300, 1),
            'pork_belly_ba_chi_heo_kg': round(final_expected_pax * 0.0215, 1),
            'octopus_bach_tuoc_kg': round(final_expected_pax * 0.0101, 1),
            'cheese_mozzarella_kg': round(final_expected_pax * 0.0132, 1)
        },
        'non_food': {
            'charcoal_kg': charcoal_kg,
            'charcoal_boxes': charcoal_boxes,
            'alcohol_cups': alcohol_cups,
            'grill_changes': grill_changes
        },
        'fresh_produce': {
            'salad_kg': salad_kg,
            'perilla_leaves': perilla_leaves,
            'watermelon_kg': watermelon_kg,
            'kimchi_kg': kimchi_kg,
            'cucumber_kg': cucumber_kg,
            'eggs_count': eggs_count,
            'rice_kome_kg': rice_kome_kg,
            'sauce_special_kg': sauce_special_kg,
            'flan_cake_box': flan_cake_box,
            'ramen_packs': ramen_packs
        },
        'beverages': {
            'beer_cans': beer_cans,
            'beer_cases': beer_cases,
            'soju_bottles': soju_bottles,
            'soju_cases': soju_cases,
            'soft_drinks': soft_drinks
        }
    }

# ==============================================================================
# KIỂM THỬ THỰC TẾ TRÊN 3 KỊCH BẢN ĐẶC THÙ CỦA NHÀ HÀNG
# ==============================================================================
if __name__ == '__main__':
    print("=== CHẠY MÔ PHỎNG DỰ BÁO TRÊN CẤU HÌNH NHÀ HÀNG 24 BÀN (KHU A, B, C) ===\n")
    
    test_scenarios = [
        ('2026-10-21', 45, None, "KỊCH BẢN 1: Ngày thường (Thứ 4) - Khách vừa phải"),
        ('2026-10-24', 120, None, "KỊCH BẢN 2: Cuối tuần (Thứ 7) - Khách đông kích hoạt Khu C"),
        ('2026-10-20', 160, None, "KỊCH BẢN 3: Ngày Lễ 20/10 (Phụ Nữ VN) - Siêu cao điểm full 100% 3 khu")
    ]
    
    for dt, bookings, event, title in test_scenarios:
        res = forecast_demand(dt, bookings, event)
        print("="*75)
        print(f"🔥 {title}")
        print(f"📅 Ngày: {res['date']} ({res['day_of_week']}) | Sự kiện: {res['holiday_name']}")
        print(f"👥 Đã đặt trước: {res['booked_pax']} khách -> Dự báo thực tế đón: {res['forecast_pax']} khách ({res['estimated_tables']} lượt bàn)")
        print(f"🏢 Trạng thái khu: MỞ KHU {res['zones_active']} (Khu C: {'BẬT' if res['zone_c_open'] else 'TẮT - TIẾT KIỆM ĐIỆN & NHÂN CÔNG'})")
        print(f"   • Tổng bàn hoạt động: {res['total_active_tables']} bàn ({res['total_active_seats']} chỗ ngồi)")
        print("-" * 75)
        print("📋 LỆNH DỰ TRÙ NGUYÊN VẬT LIỆU CHO BẾP & KHO:")
        print(f"🍖 THỊT NƯỚNG TỔNG CỘNG: {res['meat']['total_meat_kg']} kg (Bò: {res['meat']['beef_kg']} kg | Heo: {res['meat']['pork_kg']} kg | Gà/Hải sản: {res['meat']['poultry_kg']} kg)")
        print(f"   🥩 CÁC PHẦN THỊT GOGI CỐT LÕI (CHUẨN ERP BẾP):")
        print(f"      • Rẻ sườn bò ngắn: {res['meat']['short_rib_re_suon_kg']} kg | Ba chỉ bò bào: {res['meat']['beef_short_plate_ba_chi_kg']} kg | Gù bò bào: {res['meat']['beef_hump_gu_bo_kg']} kg")
        print(f"      • Má heo đông lạnh: {res['meat']['pork_jowl_ma_heo_kg']} kg | Ba chỉ heo lát 3.5cm: {res['meat']['pork_belly_ba_chi_heo_kg']} kg | Lõi vai bò: {res['meat']['beef_top_blade_loi_vai_kg']} kg")
        print(f"      • Dẻ sườn bò ND: {res['meat']['beef_rib_finger_de_suon_kg']} kg | Bạch tuộc: {res['meat']['octopus_bach_tuoc_kg']} kg | Phô mai Mozzarella: {res['meat']['cheese_mozzarella_kg']} kg")
        print(f"   👉 Kế hoạch rã đông: Sáng (Pha 1): {res['meat']['phase1_morning_defrost_kg']} kg | Chiều (Pha 2): {res['meat']['phase2_afternoon_defrost_kg']} kg")
        print(f"🔥 NHIÊN LIỆU & VỈ: {res['non_food']['charcoal_kg']} kg than ({res['non_food']['charcoal_boxes']} thùng) | {res['non_food']['alcohol_cups']} cốc cồn | {res['non_food']['grill_changes']} lượt thay vỉ")
        print(f"🥗 RAU CỦ & PANCHAN (CHUẨN ERP BẾP):")
        print(f"   • Kim chi cải thảo: {res['fresh_produce']['kimchi_kg']} kg | Dưa chuột bao tử: {res['fresh_produce']['cucumber_kg']} kg | Xà lách: {res['fresh_produce']['salad_kg']} kg")
        print(f"   • Trứng gà: {res['fresh_produce']['eggs_count']} quả | Gạo Nhật Kome: {res['fresh_produce']['rice_kome_kg']} kg | Sốt chấm đặc biệt: {res['fresh_produce']['sauce_special_kg']} kg")
        print(f"   • Mì lẩu Jumbo: {res['fresh_produce']['ramen_packs']} gói | Kem Flan cake: {res['fresh_produce']['flan_cake_box']} hộp | Dưa hấu: {res['fresh_produce']['watermelon_kg']} kg")
        print(f"🍺 BIA & RƯỢU CẦN LÀM LẠNH: {res['beverages']['beer_cans']} lon Tiger ({res['beverages']['beer_cases']} thùng) | {res['beverages']['soju_bottles']} chai Soju | {res['beverages']['soft_drinks']} lon nước ngọt")
        print("="*75 + "\n")
