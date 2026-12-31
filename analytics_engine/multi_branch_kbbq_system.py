# -*- coding: utf-8 -*-
"""
HỆ THỐNG QUẢN LÝ KHO CHUỖI F&B: 1 BẾP TRUNG TÂM (CK) + 4 NHÀ HÀNG CHI NHÁNH
Bao gồm 3 hệ thống con tích hợp:
  1. Hệ thống Kiểm kê & Đối soát tồn kho cuối ngày (End-of-Day Stocktake & Variance)
  2. Hệ thống Đặt hàng Bếp Trung Tâm (Store-to-CK Auto Requisition / Daily Ordering)
  3. Hệ thống Phiếu Vay Mượn & Điều Chuyển Hàng Nội Bộ (Inter-Store Transfer - IST)
"""

import sys
import os
import openpyxl
import pandas as pd
import numpy as np
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
print("=== KHỞI CHẠY HỆ THỐNG QUẢN TRỊ KHO ĐA CHI NHÁNH (1 CK + 4 NHÀ HÀNG) ===")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'data'))
# Không ghi vào data/: đó là dữ liệu gốc. Kết quả ở đây là số ngẫu nhiên, chỉ để minh họa.
RESULT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'docs', 'results'))
os.makedirs(RESULT_DIR, exist_ok=True)
EXCEL_PATH = os.path.join(RESULT_DIR, 'mo_phong_chuoi_1_ngay.xlsx')

# 1. CẤU HÌNH MẠNG LƯỚI CHUỖI NHÀ HÀNG
NETWORK_NODES = {
    'CK': {'name': 'Kho Bếp Trung Tâm (Central Commissary)', 'type': 'Hub'},
    'CN1': {'name': 'K-BBQ Chi nhánh 1 (Hoàn Kiếm / Trung tâm)', 'type': 'Outlet', 'tables': 24},
    'CN2': {'name': 'K-BBQ Chi nhánh 2 (Cầu Giấy / Phố ẩm thực)', 'type': 'Outlet', 'tables': 24},
    'CN3': {'name': 'K-BBQ Chi nhánh 3 (Đống Đa / Khu văn phòng)', 'type': 'Outlet', 'tables': 24},
    'CN4': {'name': 'K-BBQ Chi nhánh 4 (Hà Đông / Khu dân cư)', 'type': 'Outlet', 'tables': 24}
}

OUTLETS = ['CN1', 'CN2', 'CN3', 'CN4']

# 2. DANH MỤC NGUYÊN VẬT LIỆU THEO DÕI TRỌNG YẾU (KEY INVENTORY ITEMS)
KEY_ITEMS = [
    # Thịt & Hải sản sơ chế cấp đông
    {'item_id': 'NVL-BO-01', 'name': 'Ba chỉ bò Mỹ bào (Short Plate)', 'uom': 'kg', 'unit_cost': 185000, 'min_ss': 25, 'category': 'Thịt đông lạnh'},
    {'item_id': 'NVL-BO-02', 'name': 'Dẻ sườn bò xốt Galbi', 'uom': 'kg', 'unit_cost': 320000, 'min_ss': 15, 'category': 'Thịt đông lạnh'},
    {'item_id': 'NVL-BO-03', 'name': 'Lõi vai bò nướng tươi', 'uom': 'kg', 'unit_cost': 290000, 'min_ss': 15, 'category': 'Thịt đông lạnh'},
    {'item_id': 'NVL-HEO-01', 'name': 'Ba chỉ heo cuộn xốt Gochujang', 'uom': 'kg', 'unit_cost': 135000, 'min_ss': 20, 'category': 'Thịt đông lạnh'},
    {'item_id': 'NVL-HEO-02', 'name': 'Má heo giòn nướng tươi', 'uom': 'kg', 'unit_cost': 175000, 'min_ss': 15, 'category': 'Thịt đông lạnh'},
    # Sốt mẻ lớn nấu từ CK
    {'item_id': 'SOT-GALBI', 'name': 'Sốt nướng Galbi chuẩn vị (Can 5L)', 'uom': 'Lít', 'unit_cost': 48000, 'min_ss': 10, 'category': 'Sốt bếp trung tâm'},
    {'item_id': 'SOT-GOCHU', 'name': 'Sốt cay Gochujang (Can 5L)', 'uom': 'Lít', 'unit_cost': 55000, 'min_ss': 10, 'category': 'Sốt bếp trung tâm'},
    # Nhiên liệu đốt
    {'item_id': 'NL-01', 'name': 'Than mùn cưa ép không khói', 'uom': 'kg', 'unit_cost': 18000, 'min_ss': 80, 'category': 'Nhiên liệu'},
    {'item_id': 'NL-02', 'name': 'Cồn thạch không khói', 'uom': 'cốc', 'unit_cost': 2500, 'min_ss': 100, 'category': 'Nhiên liệu'},
    # Đồ uống lon chai
    {'item_id': 'DU-01', 'name': 'Coca-Cola Original (Đỏ)', 'uom': 'lon', 'unit_cost': 9500, 'min_ss': 48, 'category': 'Đồ uống'},
    {'item_id': 'DU-13', 'name': 'Bia Tiger Bạc', 'uom': 'lon', 'unit_cost': 16500, 'min_ss': 72, 'category': 'Đồ uống'},
    {'item_id': 'DU-17', 'name': 'Rượu Soju HIM trái cây', 'uom': 'chai', 'unit_cost': 42000, 'min_ss': 30, 'category': 'Đồ uống'}
]

# ==============================================================================
# HỆ THỐNG CON 1: KIỂM KÊ VÀ ĐỐI SOÁT TỒN KHO CUỐI NGÀY (STOCKTAKE & VARIANCE)
# ==============================================================================
def generate_eod_stocktake(date_str):
    """
    Mô phỏng quy trình chốt ca 22h30 tại 4 nhà hàng:
    Công thức: Tồn lý thuyết = Tồn đầu ngày + Nhập từ CK + Nhận mượn - Xuất mượn - Bán ra - Hao hụt ghi nhận
    Chênh lệch (Variance) = Tồn thực tế đếm được - Tồn lý thuyết
    """
    np.random.seed(101)
    eod_records = []
    
    for outlet_id in OUTLETS:
        outlet_name = NETWORK_NODES[outlet_id]['name']
        
        for item in KEY_ITEMS:
            # Tồn đầu ngày
            beg_inv = np.random.uniform(item['min_ss'] * 1.2, item['min_ss'] * 2.5)
            # Nhập trong ngày từ CK
            rcv_ck = np.random.choice([0, item['min_ss'] * 1.5], p=[0.4, 0.6])
            # Bán ra trên máy POS theo BOM
            sales_bom = np.random.uniform(item['min_ss'] * 0.7, item['min_ss'] * 1.8)
            # Ghi nhận hư hỏng/hủy món có biên bản
            waste_logged = np.random.choice([0, np.random.uniform(0.5, 2.0)], p=[0.7, 0.3])
            
            # Vay mượn (sẽ được cập nhật sau khi chạy Hệ thống 3)
            borrow_in = 0
            borrow_out = 0
            
            # Giả định tình huống CN2 bị cháy hàng Ba chỉ bò lúc 19h30, phải mượn CN1 15kg
            if item['item_id'] == 'NVL-BO-01':
                if outlet_id == 'CN2':
                    borrow_in = 15.0 # Mượn về
                    sales_bom += 14.0 # Tiêu thụ hết số mượn
                elif outlet_id == 'CN1':
                    borrow_out = 15.0 # Cho mượn
            
            # Tồn lý thuyết trên sổ sách
            theo_ending = beg_inv + rcv_ck + borrow_in - borrow_out - sales_bom - waste_logged
            
            # Tồn thực tế đếm kho cuối ngày (có sai lệch tự nhiên hoặc thất thoát nhẹ)
            # Bia và Rượu có rủi ro thất thoát (nhân viên uống không bấm bill)
            if item['category'] == 'Đồ uống':
                actual_ending = round(theo_ending - np.random.choice([0, 1, 2], p=[0.75, 0.20, 0.05]))
            elif item['category'] == 'Thịt đông lạnh':
                # Thịt có sai lệch cắt thái non/già tay +- 2%
                variance_drift = np.random.uniform(-0.8, 0.4)
                actual_ending = round(max(0, theo_ending + variance_drift), 2)
            else:
                actual_ending = round(theo_ending, 1)
                
            variance_qty = round(actual_ending - theo_ending, 2)
            variance_amount = round(variance_qty * item['unit_cost'])
            variance_pct = round((variance_qty / max(0.1, sales_bom)) * 100, 1)
            
            # Phân loại trạng thái kiểm kê
            if abs(variance_amount) <= 20000:
                status = "✅ Chuẩn khớp"
            elif variance_amount < -50000:
                status = "⚠️ Thất thoát (Cần giải trình)"
            elif variance_amount > 50000:
                status = "❓ Thừa kho (Kiểm tra cân/bỏ sót bill)"
            else:
                status = "🟡 Chênh lệch nhẹ cho phép"
                
            eod_records.append({
                'Date': date_str,
                'Outlet_ID': outlet_id,
                'Outlet_Name': outlet_name,
                'Item_ID': item['item_id'],
                'Item_Name': item['name'],
                'Category': item['category'],
                'UoM': item['uom'],
                'Unit_Cost_VND': item['unit_cost'],
                'Beginning_Inv': round(beg_inv, 1),
                'Received_From_CK': round(rcv_ck, 1),
                'InterStore_Borrow_In': round(borrow_in, 1),
                'InterStore_Lend_Out': round(borrow_out, 1),
                'POS_Sales_Consumption': round(sales_bom, 1),
                'Waste_Logged': round(waste_logged, 1),
                'Theoretical_Ending': round(theo_ending, 1),
                'Actual_Count_Ending': actual_ending,
                'Variance_Qty': variance_qty,
                'Variance_Amount_VND': variance_amount,
                'Variance_Pct_On_Sales': f"{variance_pct}%",
                'Audit_Status': status
            })
            
    df_eod = pd.DataFrame(eod_records)
    return df_eod

# ==============================================================================
# HỆ THỐNG CON 2: ĐẶT HÀNG BẾP TRUNG TÂM TỰ ĐỘNG (STORE-TO-CK ORDERING)
# ==============================================================================
def generate_store_orders_to_ck(df_eod, date_str):
    """
    Tự động sinh đơn đặt hàng lúc 23h00 cho ca giao sáng hôm sau:
    Công thức: Order_Qty = Nhu cầu dự báo ngày mai + Safety Stock - Tồn thực tế hiện tại
    Quy đổi về Quy cách đóng gói (Thùng/Can/Túi)
    """
    orders = []
    
    for idx, row in df_eod.iterrows():
        item_id = row['Item_ID']
        outlet_id = row['Outlet_ID']
        actual_inv = row['Actual_Count_Ending']
        
        # Tìm thông số min safety stock
        item_meta = next(it for it in KEY_ITEMS if it['item_id'] == item_id)
        min_ss = item_meta['min_ss']
        
        # Nhu cầu dự báo tiêu thụ ngày mai (bình quân 1.2 x min_ss)
        tomorrow_forecast = min_ss * 1.3
        
        target_inv = tomorrow_forecast + min_ss
        net_required = target_inv - actual_inv
        
        if net_required > 0:
            order_qty_raw = net_required
            
            # Làm tròn theo quy cách đóng gói xuất kho từ CK
            if row['UoM'] == 'lon':
                # Quy cách thùng 24 lon
                pkg_uom = 'Thùng (24 lon)'
                pkg_qty = int(np.ceil(order_qty_raw / 24))
                final_order_qty = pkg_qty * 24
            elif row['UoM'] == 'chai':
                # Quy cách thùng 20 chai Soju
                pkg_uom = 'Thùng (20 chai)'
                pkg_qty = int(np.ceil(order_qty_raw / 20))
                final_order_qty = pkg_qty * 20
            elif row['UoM'] == 'kg' and 'Than' in row['Item_Name']:
                # Quy cách thùng 10kg than
                pkg_uom = 'Thùng (10 kg)'
                pkg_qty = int(np.ceil(order_qty_raw / 10))
                final_order_qty = pkg_qty * 10
            elif row['UoM'] == 'Lít':
                # Quy cách Can 5 Lít
                pkg_uom = 'Can (5 Lít)'
                pkg_qty = int(np.ceil(order_qty_raw / 5))
                final_order_qty = pkg_qty * 5
            elif row['UoM'] == 'kg' and 'Thịt' in row['Category']:
                # Quy cách cây/túi hút chân không 5kg từ CK
                pkg_uom = 'Túi hút chân không (5 kg)'
                pkg_qty = int(np.ceil(order_qty_raw / 5))
                final_order_qty = pkg_qty * 5
            else:
                pkg_uom = row['UoM']
                pkg_qty = int(np.ceil(order_qty_raw))
                final_order_qty = pkg_qty
                
            total_money = final_order_qty * row['Unit_Cost_VND']
            
            orders.append({
                'Order_ID': f"ORD-{date_str.replace('-','')}-{outlet_id}",
                'Order_Date': date_str,
                'Delivery_Date': 'Sáng hôm sau (Trước 08:30)',
                'Destination_Outlet': outlet_id,
                'Outlet_Name': row['Outlet_Name'],
                'Item_ID': item_id,
                'Item_Name': row['Item_Name'],
                'Category': row['Category'],
                'Current_Actual_Stock': actual_inv,
                'Safety_Stock_Min': min_ss,
                'Tomorrow_Forecast_Demand': round(tomorrow_forecast, 1),
                'Net_Needed': round(net_required, 1),
                'Package_Type': pkg_uom,
                'Package_Count': pkg_qty,
                'Final_Order_Qty': final_order_qty,
                'Item_UoM': row['UoM'],
                'Unit_Cost_VND': row['Unit_Cost_VND'],
                'Total_Order_Value_VND': total_money,
                'CK_Fulfillment_Status': 'Chờ Bếp TT xuất kho lúc 06:00'
            })
            
    df_orders = pd.DataFrame(orders)
    return df_orders

# ==============================================================================
# HỆ THỐNG CON 3: PHIẾU VAY MƯỢN & ĐIỀU CHUYỂN NỘI BỘ (INTER-STORE TRANSFER - IST)
# ==============================================================================
def generate_inter_store_transfer_note(date_str):
    """
    Sinh biểu mẫu chuẩn hóa Phiếu Vay Mượn Hàng giữa 2 nhà hàng:
    Ví dụ: CN2 bị cháy hàng Ba chỉ bò và Than lúc 19h30, mượn khẩn cấp từ CN1
    """
    transfers = [
        {
            'Transfer_ID': f"IST-{date_str.replace('-','')}-001",
            'Transfer_Date': date_str,
            'Transfer_Time': '19:35',
            'Lender_Outlet': 'CN1 (Hoàn Kiếm / Trung tâm)',
            'Borrower_Outlet': 'CN2 (Cầu Giấy / Phố ẩm thực)',
            'Urgency_Level': '🔴 Khẩn cấp (Nguy cơ Out-of-Stock ca tối)',
            'Item_ID': 'NVL-BO-01',
            'Item_Name': 'Ba chỉ bò Mỹ bào (Short Plate)',
            'Transfer_Qty': 15.0,
            'UoM': 'kg (3 túi hút chân không 5kg)',
            'Unit_Cost_VND': 185000,
            'Total_Value_VND': 15.0 * 185000,
            'Reason': 'Khách đoàn 60 người phát sinh ngoài dự kiến, Khu C full bàn',
            'Shipper_Name': 'Grab Express / Nhân viên tiếp ứng',
            'Lender_Manager_Approved': 'Nguyễn Văn A (Đã ký)',
            'Borrower_Manager_Received': 'Trần Văn B (Đã nhận & kiểm cân 15.0kg)',
            'Accounting_Status': 'Đã đối soát cấn trừ vào báo cáo kiểm kê EOD',
            'Repayment_Method': 'CK bù hàng trực tiếp vào đơn sáng mai của CN1'
        },
        {
            'Transfer_ID': f"IST-{date_str.replace('-','')}-002",
            'Transfer_Date': date_str,
            'Transfer_Time': '20:10',
            'Lender_Outlet': 'CN3 (Đống Đa / Khu văn phòng)',
            'Borrower_Outlet': 'CN4 (Hà Đông / Khu dân cư)',
            'Urgency_Level': '🟡 Cảnh báo (Dự trữ an toàn chạm ngưỡng đỏ)',
            'Item_ID': 'NL-01',
            'Item_Name': 'Than mùn cưa ép không khói',
            'Transfer_Qty': 30.0,
            'UoM': 'kg (3 thùng 10kg)',
            'Unit_Cost_VND': 18000,
            'Total_Value_VND': 30.0 * 18000,
            'Reason': 'Cháy than cục bộ do 1 lò ủ than bị hỏng',
            'Shipper_Name': 'Xe máy nội bộ nhà hàng',
            'Lender_Manager_Approved': 'Lê Văn C (Đã ký)',
            'Borrower_Manager_Received': 'Phạm Thị D (Đã nhận đủ 3 thùng)',
            'Accounting_Status': 'Đã ghi nhận trên hệ thống ERP kho',
            'Repayment_Method': 'CK chuyển trả thẳng vào kho CN3 sáng mai'
        }
    ]
    return pd.DataFrame(transfers)

# ==============================================================================
# BẾP TRUNG TÂM (CK): BẢNG TỔNG HỢP SẢN XUẤT & ĐIỀU PHỐI GIAO HÀNG (CK DISPATCH)
# ==============================================================================
def generate_ck_production_summary(df_orders):
    """
    Bếp trung tâm tổng hợp đơn từ cả 4 chi nhánh để:
    1. Lên lệnh nấu sốt Galbi, Gochujang theo mẻ lớn (Batch)
    2. Rã đông sơ chế và hút chân không các block thịt bò, heo
    3. Phân bổ hàng lên xe tải lạnh xuất phát lúc 06h00 sáng
    """
    # Group by items
    base_summary = df_orders.groupby(['Item_ID', 'Item_Name', 'Category', 'Item_UoM', 'Unit_Cost_VND']).agg(
        Total_Demand_4_Outlets=('Final_Order_Qty', 'sum'),
        Total_Order_Value=('Total_Order_Value_VND', 'sum')
    ).reset_index()
    
    # Pivot outlets
    pivot = df_orders.pivot_table(index='Item_ID', columns='Destination_Outlet', values='Final_Order_Qty', aggfunc='sum', fill_value=0).reset_index()
    for col in ['CN1', 'CN2', 'CN3', 'CN4']:
        if col not in pivot.columns:
            pivot[col] = 0
            
    ck_summary = pd.merge(base_summary, pivot[['Item_ID', 'CN1', 'CN2', 'CN3', 'CN4']], on='Item_ID', how='left')
    ck_summary.rename(columns={'CN1': 'CN1_Qty', 'CN2': 'CN2_Qty', 'CN3': 'CN3_Qty', 'CN4': 'CN4_Qty'}, inplace=True)
    
    # Kế hoạch điều phối tại Bếp Trung Tâm
    ck_summary['CK_Action_Plan'] = ck_summary.apply(
        lambda r: f"Nấu mẻ {r['Total_Demand_4_Outlets']}L tại xưởng đêm" if 'Sốt' in r['Category']
        else (f"Sơ chế cắt lát & đóng túi {r['Total_Demand_4_Outlets']}kg" if 'Thịt' in r['Category']
              else f"Xuất kho trung tâm {r['Total_Demand_4_Outlets']} {r['Item_UoM']} lên xe tải"), axis=1
    )
    
    return ck_summary

# ==============================================================================
# CHẠY VÀ GHI KẾT QUẢ MINH HỌA
# ==============================================================================
current_date_str = '2026-10-21'

# 1. Sinh dữ liệu
df_eod = generate_eod_stocktake(current_date_str)
df_orders = generate_store_orders_to_ck(df_eod, current_date_str)
df_transfers = generate_inter_store_transfer_note(current_date_str)
df_ck_prod = generate_ck_production_summary(df_orders)

print(f"-> Chốt kiểm kê cuối ngày (EOD): {len(df_eod)} dòng dữ liệu kiểm tra trên 4 chi nhánh")
print(f"-> Tạo phiếu đặt hàng Bếp TT: {len(df_orders)} mặt hàng được 4 chi nhánh yêu cầu")
print(f"-> Tổng giá trị đơn đặt hàng về Bếp TT: {df_orders['Total_Order_Value_VND'].sum():,.0f} VNĐ")
print(f"-> Lập phiếu Vay mượn khẩn cấp: {len(df_transfers)} lệnh điều chuyển (CN2 mượn CN1, CN4 mượn CN3)")
print(f"-> Bảng tổng hợp sản xuất Bếp Trung Tâm: {len(df_ck_prod)} nhóm mặt hàng cần chuẩn bị đêm nay")

# 2. Cập nhật vào File Excel
print(f"\n-> Đang ghi dữ liệu vào file Excel: {EXCEL_PATH}...")
with pd.ExcelWriter(EXCEL_PATH, engine='openpyxl') as writer:
    df_eod.to_excel(writer, sheet_name='Kiem_Ke_Cuoi_Ngay_EOD_4CN', index=False)
    df_orders.to_excel(writer, sheet_name='Don_Hang_Gui_Bep_Trung_Tam', index=False)
    df_transfers.to_excel(writer, sheet_name='Phieu_Vay_Muon_Noi_Bo_IST', index=False)
    df_ck_prod.to_excel(writer, sheet_name='Tong_Hop_San_Xuat_Giao_CK', index=False)

print("=== HOÀN TẤT CẬP NHẬT TOÀN DIỆN HỆ THỐNG KHO 1 BẾP TT + 4 NHÀ HÀNG! ===")
