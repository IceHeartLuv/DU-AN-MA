# -*- coding: utf-8 -*-
"""Nhập dữ liệu MÔ PHỎNG tháng 12/2026 vào một CSDL.

  python server/import_december.py --db duong_dan.db

Không ghi đè: dừng nếu CSDL đã có giao dịch kho. Mọi dòng nhập đều mang nhãn 'mo_phong'.
"""
import argparse
import csv
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import database  # noqa: E402

DEC = os.path.join(database.DATA_DIR, 'december_2026')
WHO = 'mo_phong'


def rows(name):
    with open(os.path.join(DEC, name + '_T12_2026.csv'), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def run(conn):
    if conn.execute('SELECT 1 FROM tbl_stock_moves LIMIT 1').fetchone():
        raise RuntimeError('CSDL đã có giao dịch kho, không nhập đè.')
    traffic, orders = rows('1_khach_dat_va_vang_lai'), rows('3_xuat_nhap_bep_tt')
    transfers, eod = rows('4_vay_muon_noi_bo_ist'), rows('5_kiem_ke_cuoi_ca_eod')
    booked = {(r['Date'], r['Outlet_ID'], r['Time_Slot_30m']): int(r['Booked_Retail_Cum']) for r in rows('7_log_cap_nhat_30phut')}
    done = Counter()
    first = min(r['Date'] for r in eod)
    with database.transaction(conn):
        def move(day, outlet, sku, kind, qty, ref=''):
            conn.execute('INSERT INTO tbl_stock_moves (plan_date, outlet_id, item_sku, kind, qty, ref, created_by) '
                         'VALUES (?, ?, ?, ?, ?, ?, ?)', (day, outlet, sku, kind, qty, ref, WHO))
            done[kind] += 1
        for r in traffic:
            d, o = r['Date'], r['Outlet_ID']
            conn.execute('INSERT INTO tbl_daily_forecast (plan_date, outlet_id, booked_morning, booked_afternoon, group_pax, actual_pax, '
                         'updated_by) VALUES (?, ?, ?, ?, ?, ?, ?)', (d, o, booked.get((d, o, '10:00')), booked.get((d, o, '15:00')),
                                                                       int(r['Group_Booked_Pax']), int(r['Actual_Total_Pax']), WHO))
        for r in orders:
            d, o = r['Date'], r['Outlet_ID']
            conn.execute("INSERT OR IGNORE INTO tbl_ck_orders (plan_date, outlet_id, po_code, status, sent_at, sent_by) VALUES (?, ?, ?, 'SENT', ?, ?)",
                         (d, o, r['PO_Code'], d, WHO))
            conn.execute('INSERT INTO tbl_ck_order_lines (plan_date, outlet_id, item_sku, packages, pkg_size, received_qty, received_by, '
                         'received_version, updated_by) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)',
                         (d, o, r['SKU'], int(float(r['Order_Packages'])), float(r['Pkg_Size']), float(r['CK_Received_Qty']), WHO, WHO))
        for r in transfers:
            if r['Status'] != 'COMPLETED':
                raise RuntimeError(f"Phiếu {r['IST_ID']} có trạng thái lạ: {r['Status']}")
            conn.execute("INSERT INTO tbl_ist (ist_id, plan_date, lender_id, borrower_id, item_sku, qty, urgency, reason, status, "
                         "created_by, created_at, closed_by, closed_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'COMPLETED', ?, ?, ?, ?)",
                         (r['IST_ID'], r['Date'], r['Lender_Outlet'], r['Borrower_Outlet'], r['SKU'], float(r['Qty']), r['Urgency'].lower(),
                          r['Reason'], WHO, f"{r['Date']} {r['Time']}", WHO, f"{r['Date']} {r['Time']}"))
            move(r['Date'], r['Lender_Outlet'], r['SKU'], 'IST_XUAT', -float(r['Qty']), r['IST_ID'])
            move(r['Date'], r['Borrower_Outlet'], r['SKU'], 'IST_NHAN', float(r['Qty']), r['IST_ID'])
        clamped = 0
        for r in eod:
            d, o, s = r['Date'], r['Outlet_ID'], r['SKU']
            if d == first:
                move(d, o, s, 'TON_DAU', float(r['Beg_Stock']))
            move(d, o, s, 'NHAP_CK', float(r['CK_In']), 'CK')
            # Vài dòng ghi bán nhiều hơn lượng có trong kho (dữ liệu gốc cắt tồn về 0).
            # Chỉ trừ kho phần có thật; số bán gốc vẫn lưu nguyên trong tbl_consumption.
            sold = float(r['POS_Sold'])
            have = float(r['Beg_Stock']) + float(r['CK_In']) + float(r['IST_In']) - float(r['IST_Out'])
            clamped += sold > have + 0.051
            move(d, o, s, 'TIEU_THU', -min(sold, max(0.0, have)))
            conn.execute('INSERT INTO tbl_consumption (plan_date, outlet_id, item_sku, qty, source, updated_by) VALUES (?, ?, ?, ?, ?, ?)',
                         (d, o, s, sold, WHO, WHO))
            conn.execute('INSERT INTO tbl_eod_counts (plan_date, outlet_id, item_sku, actual_qty, counted_by) VALUES (?, ?, ?, ?, ?)',
                         (d, o, s, float(r['Actual_Count_22h30']), WHO))
            stock = conn.execute('SELECT SUM(qty) FROM tbl_stock_moves WHERE plan_date <= ? AND outlet_id = ? AND item_sku = ?', (d, o, s)).fetchone()[0]
            move(d, o, s, 'DIEU_CHINH', round(float(r['Actual_Count_22h30']) - stock, 3), 'KIEM_KE')
        for d, o in sorted({(r['Date'], r['Outlet_ID']) for r in eod}):
            conn.execute('INSERT INTO tbl_eod_locks VALUES (?, ?, ?, ?)', (d, o, WHO, d))
    done['ban_vuot_ton'] = clamped
    return done


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--db', required=True)
    path = os.path.abspath(p.parse_args().db)
    database.init_db(path)
    conn = database.connect(path)
    try:
        for k, v in run(conn).items():
            print(f'{k}: {v}')
    except RuntimeError as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
