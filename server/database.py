# -*- coding: utf-8 -*-
r"""
PRJ1 RESTAURANT™ - ENTERPRISE SQLITE DATABASE ENGINE
Thực thi thiết kế CSDL chuẩn doanh nghiệp (ERD & Schema) cho chuỗi K-BBQ (1 Bếp Trung Tâm + 4 Chi Nhánh)
Lưu trữ tại: c:\Project 1\data\kbbq_erp.db
"""
import os
import json
import sqlite3
import threading
from datetime import datetime

SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(SERVER_DIR, '..', 'data'))
DB_PATH = os.path.join(DATA_DIR, 'kbbq_erp.db')
ITEMS_JSON_PATH = os.path.join(DATA_DIR, 'items_data.json')
EXCEL_CATALOG_PATH = os.path.join(DATA_DIR, 'Danh_Muc_NVL_Chuan_ERP.xlsx')

DB_LOCK = threading.Lock()

DEFAULT_IST_SEED = [
    {
        "id": "IST-20261028-001",
        "time": "19:35",
        "lenderCode": "CN1",
        "lender": "CN1 (Quận 1 / Trung tâm)",
        "borrowerCode": "CN2",
        "borrower": "CN2 (Cầu Giấy / Phố ẩm thực)",
        "sku": "NVL-BO-01",
        "item": "Ba chỉ bò Mỹ cuộn nướng",
        "qtyNum": 15,
        "uom": "kg",
        "qty": "15 kg (3 túi)",
        "urgency": "red",
        "urgencyText": "🔴 Khẩn Cấp",
        "reason": "Khách đoàn 60 người phát sinh ngoài dự kiến, Khu C full bàn",
        "statusCode": "COMPLETED",
        "status": "Đã nhận đủ hàng & Cấn trừ EOD",
        "staff": "Chef Park Jin-woo (Tổng Bếp Trưởng)"
    },
    {
        "id": "IST-20261028-002",
        "time": "20:10",
        "lenderCode": "CN3",
        "lender": "CN3 (Đống Đa / Văn phòng)",
        "borrowerCode": "CN4",
        "borrower": "CN4 (Hà Đông / Dân cư)",
        "sku": "NL-01",
        "item": "Than mùn cưa ép không khói",
        "qtyNum": 30,
        "uom": "kg",
        "qty": "30 kg (3 thùng)",
        "urgency": "yellow",
        "urgencyText": "🟡 Cảnh Báo",
        "reason": "Cháy than cục bộ do 1 lò ủ than bị hỏng",
        "statusCode": "COMPLETED",
        "status": "Đã nhận đủ hàng & Cấn trừ EOD",
        "staff": "Trần Văn Hùng (Trưởng ca Bếp Thịt)"
    }
]


def get_connection():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Khởi tạo các bảng chuẩn ERD và nạp dữ liệu Master Data (Outlets & 124 Items)."""
    with DB_LOCK:
        conn = get_connection()
        cur = conn.cursor()

        # 1. Bảng Chi nhánh (tbl_outlets)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_outlets (
                outlet_id VARCHAR(15) PRIMARY KEY,
                outlet_name VARCHAR(150) NOT NULL,
                table_count INTEGER DEFAULT 24,
                seat_capacity INTEGER DEFAULT 118,
                outlet_type VARCHAR(30) DEFAULT 'BRANCH'
            )
        """)

        # 2. Bảng Danh mục & Định mức chuẩn (tbl_items)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_items (
                item_sku VARCHAR(30) PRIMARY KEY,
                item_name VARCHAR(150) NOT NULL,
                item_group VARCHAR(50),
                item_type VARCHAR(20),
                uom VARCHAR(15),
                rate_per_pax DECIMAL(10, 4) DEFAULT 0,
                min_ss_safety DECIMAL(10, 2) DEFAULT 0,
                substitute TEXT,
                note TEXT
            )
        """)

        # 3. Bảng Kế hoạch dự báo ngày (tbl_daily_forecast)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_daily_forecast (
                plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_date VARCHAR(20) NOT NULL,
                outlet_id VARCHAR(15) NOT NULL,
                booked_pax INTEGER DEFAULT 45,
                final_pax INTEGER DEFAULT 92,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(plan_date, outlet_id)
            )
        """)

        # 4. Bảng Dự trù chi tiết theo ngày (tbl_forecast_details)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_forecast_details (
                detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_date VARCHAR(20) NOT NULL,
                outlet_id VARCHAR(15) NOT NULL,
                item_sku VARCHAR(30) NOT NULL,
                system_qty DECIMAL(10, 2) DEFAULT 0,
                phase1_qty DECIMAL(10, 2) DEFAULT 0,
                phase2_qty DECIMAL(10, 2) DEFAULT 0,
                final_prep_qty DECIMAL(10, 2) DEFAULT 0,
                adjusted_by VARCHAR(100),
                adjusted_time VARCHAR(20),
                is_overridden INTEGER DEFAULT 1,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(plan_date, outlet_id, item_sku)
            )
        """)

        # 5. Bảng Lịch sử can thiệp & Kiểm toán (tbl_forecast_adjustments)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_forecast_adjustments (
                adj_id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_date VARCHAR(20) NOT NULL,
                outlet_id VARCHAR(15) NOT NULL,
                item_sku VARCHAR(30) NOT NULL,
                system_qty DECIMAL(10, 2),
                manual_qty DECIMAL(10, 2),
                adjusted_by VARCHAR(100),
                reason TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 6. Bảng Đơn đặt hàng Bếp Trung Tâm - Tab 2 (tbl_ck_orders)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_ck_orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_date VARCHAR(20) NOT NULL,
                outlet_id VARCHAR(15) NOT NULL,
                po_code VARCHAR(50),
                status VARCHAR(20) DEFAULT 'DRAFT',
                sent_time VARCHAR(20),
                sent_by VARCHAR(100),
                items_json TEXT DEFAULT '{}',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(plan_date, outlet_id)
            )
        """)

        # 7. Bảng Phiếu Vay Mượn Nội Bộ - Tab 3 (tbl_ist_transfers)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_ist_transfers (
                plan_date VARCHAR(20) PRIMARY KEY,
                ist_list_json TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 8. Bảng Kiểm Kê Cuối Ngày 22h30 - Tab 4 (tbl_eod_audits)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_eod_audits (
                plan_date VARCHAR(20) PRIMARY KEY,
                locked INTEGER DEFAULT 0,
                locked_time VARCHAR(20),
                locked_by VARCHAR(100),
                records_json TEXT DEFAULT '{}',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 9. Bảng AI Tự Học & Hiệu Chỉnh Định Mức BOM - Tab 5 (tbl_bom_calibrations)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tbl_bom_calibrations (
                item_sku VARCHAR(30) PRIMARY KEY,
                base_rate DECIMAL(10,5) NOT NULL,
                calibrated_rate DECIMAL(10,5) NOT NULL,
                calibrated_by VARCHAR(100),
                calibrated_time VARCHAR(30),
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Seed Outlets
        outlets = [
            ('CK', 'Bếp Trung Tâm (Central Commissary - Hub)', 0, 0, 'CENTRAL_KITCHEN'),
            ('CN1', 'Chi Nhánh 1 (Quận 1 / Trung Tâm)', 24, 118, 'BRANCH'),
            ('CN2', 'Chi Nhánh 2 (Cầu Giấy / Phố Ẩm Thực)', 24, 118, 'BRANCH'),
            ('CN3', 'Chi Nhánh 3 (Đống Đa / Văn Phòng)', 24, 118, 'BRANCH'),
            ('CN4', 'Chi Nhánh 4 (Hà Đông / Khu Dân Cư)', 24, 118, 'BRANCH')
        ]
        cur.executemany("""
            INSERT OR IGNORE INTO tbl_outlets (outlet_id, outlet_name, table_count, seat_capacity, outlet_type)
            VALUES (?, ?, ?, ?, ?)
        """, outlets)

        # Seed Items nếu bảng tbl_items đang trống
        cur.execute("SELECT COUNT(*) AS cnt FROM tbl_items")
        if cur.fetchone()['cnt'] == 0:
            items_to_insert = []
            if os.path.exists(EXCEL_CATALOG_PATH):
                try:
                    import pandas as pd
                    df = pd.read_excel(EXCEL_CATALOG_PATH)
                    df['substitute'] = df['substitute'].fillna('')
                    df['note'] = df['note'].fillna('')
                    df['rate_per_pax'] = df['rate_per_pax'].fillna(0.0)
                    for _, r in df.iterrows():
                        rate = float(r.get('rate_per_pax', 0.0) or 0.0)
                        items_to_insert.append((
                            str(r.get('sku', '')),
                            str(r.get('name', '')),
                            str(r.get('group', '')),
                            str(r.get('type', 'Prep')),
                            str(r.get('uom', 'KG')),
                            rate,
                            round(rate * 150 * 0.25, 2),
                            str(r.get('substitute', '')),
                            str(r.get('note', ''))
                        ))
                except Exception:
                    pass
            elif os.path.exists(ITEMS_JSON_PATH):
                try:
                    with open(ITEMS_JSON_PATH, 'r', encoding='utf-8') as f:
                        raw_items = json.load(f)
                    for r in raw_items:
                        rate = float(r.get('rate_per_pax', 0.0) or 0.0)
                        items_to_insert.append((
                            str(r.get('sku', '')),
                            str(r.get('name', '')),
                            str(r.get('group', '')),
                            str(r.get('type', 'Prep')),
                            str(r.get('uom', 'KG')),
                            rate,
                            round(rate * 150 * 0.25, 2),
                            str(r.get('substitute', '')),
                            str(r.get('note', ''))
                        ))
                except Exception:
                    pass

            if items_to_insert:
                cur.executemany("""
                    INSERT OR IGNORE INTO tbl_items
                    (item_sku, item_name, item_group, item_type, uom, rate_per_pax, min_ss_safety, substitute, note)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, items_to_insert)

        conn.commit()
        conn.close()


def get_full_state(plan_date):
    """Trả về toàn bộ trạng thái 4 Tab của chuỗi cho ngày plan_date."""
    with DB_LOCK:
        conn = get_connection()
        cur = conn.cursor()

        # 1. Lấy tất cả overrides (Tab 1) của mọi chi nhánh trong ngày
        cur.execute("""
            SELECT outlet_id, item_sku, system_qty, phase1_qty, phase2_qty, final_prep_qty, adjusted_by, adjusted_time
            FROM tbl_forecast_details
            WHERE plan_date = ? AND is_overridden = 1
        """, (plan_date,))
        overrides_by_outlet = {}
        for row in cur.fetchall():
            out_id = row['outlet_id']
            sku = str(row['item_sku'])
            if out_id not in overrides_by_outlet:
                overrides_by_outlet[out_id] = {}
            overrides_by_outlet[out_id][sku] = {
                "sku": sku,
                "manualTotal": row['final_prep_qty'],
                "manualP1": row['phase1_qty'],
                "manualP2": row['phase2_qty'],
                "formulaTotal": row['system_qty'],
                "staff": row['adjusted_by'],
                "time": row['adjusted_time'],
                "isOverridden": True
            }

        # 2. Lấy tất cả CK Orders (Tab 2) của mọi chi nhánh trong ngày
        cur.execute("""
            SELECT outlet_id, po_code, status, sent_time, sent_by, items_json
            FROM tbl_ck_orders
            WHERE plan_date = ?
        """, (plan_date,))
        ck_orders_by_outlet = {}
        for row in cur.fetchall():
            out_id = row['outlet_id']
            try:
                items_dict = json.loads(row['items_json'] or '{}')
            except Exception:
                items_dict = {}
            ck_orders_by_outlet[out_id] = {
                "status": row['status'] or 'DRAFT',
                "poCode": row['po_code'],
                "sentTime": row['sent_time'],
                "sentBy": row['sent_by'],
                "items": items_dict
            }

        # 3. Lấy danh sách Phiếu Vay Mượn IST (Tab 3)
        cur.execute("SELECT ist_list_json FROM tbl_ist_transfers WHERE plan_date = ?", (plan_date,))
        ist_row = cur.fetchone()
        if ist_row and ist_row['ist_list_json'] is not None:
            try:
                ist_list = json.loads(ist_row['ist_list_json'])
            except Exception:
                ist_list = DEFAULT_IST_SEED
        else:
            ist_list = DEFAULT_IST_SEED

        # 4. Lấy dữ liệu Kiểm kê EOD (Tab 4)
        cur.execute("SELECT locked, locked_time, locked_by, records_json FROM tbl_eod_audits WHERE plan_date = ?", (plan_date,))
        eod_row = cur.fetchone()
        if eod_row:
            try:
                recs = json.loads(eod_row['records_json'] or '{}')
            except Exception:
                recs = {}
            eod_state = {
                "locked": bool(eod_row['locked']),
                "lockedTime": eod_row['locked_time'],
                "lockedBy": eod_row['locked_by'],
                "records": recs
            }
        else:
            eod_state = {
                "locked": False,
                "lockedTime": None,
                "lockedBy": None,
                "records": {}
            }

        # 5. Đếm tổng số bản ghi lịch sử kiểm toán & Lấy danh sách BOM đã hiệu chỉnh bởi AI (Tab 5)
        cur.execute("SELECT COUNT(*) AS cnt FROM tbl_forecast_adjustments")
        adj_count = cur.fetchone()['cnt']

        cur.execute("""
            SELECT item_sku, base_rate, calibrated_rate, calibrated_by, calibrated_time
            FROM tbl_bom_calibrations
        """)
        bom_calibrations = {}
        for row in cur.fetchall():
            sku = str(row['item_sku'])
            bom_calibrations[sku] = {
                "sku": sku,
                "baseRate": row['base_rate'],
                "calibratedRate": row['calibrated_rate'],
                "staff": row['calibrated_by'],
                "time": row['calibrated_time']
            }

        conn.close()
        return {
            "ok": True,
            "date": plan_date,
            "overrides": overrides_by_outlet,
            "ckOrders": ck_orders_by_outlet,
            "istList": ist_list,
            "eodState": eod_state,
            "bomCalibrations": bom_calibrations,
            "totalAuditLogs": adj_count,
            "serverTime": datetime.now().strftime("%H:%M:%S")
        }


def save_override_action(payload):
    """Lưu hoặc xóa điều chỉnh dự trù (Tab 1) vào tbl_forecast_details & tbl_forecast_adjustments."""
    plan_date = payload.get('date', '')
    outlet_id = payload.get('outletId', 'CN1')
    action = payload.get('action', 'UPSERT')

    with DB_LOCK:
        conn = get_connection()
        cur = conn.cursor()

        if action == 'RESET_ALL':
            cur.execute("DELETE FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ?", (plan_date, outlet_id))
        elif action == 'DELETE_ONE':
            sku = str(payload.get('sku', ''))
            cur.execute("DELETE FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?", (plan_date, outlet_id, sku))
        elif action == 'UPSERT':
            ov = payload.get('override', {})
            sku = str(ov.get('sku', ''))
            sys_qty = float(ov.get('formulaTotal', 0) or 0)
            man_total = float(ov.get('manualTotal', 0) or 0)
            man_p1 = float(ov.get('manualP1', 0) or 0)
            man_p2 = float(ov.get('manualP2', 0) or 0)
            staff = str(ov.get('staff', 'NV'))
            time_str = str(ov.get('time', ''))

            cur.execute("""
                INSERT INTO tbl_forecast_details
                (plan_date, outlet_id, item_sku, system_qty, phase1_qty, phase2_qty, final_prep_qty, adjusted_by, adjusted_time, is_overridden, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
                ON CONFLICT(plan_date, outlet_id, item_sku) DO UPDATE SET
                    system_qty = excluded.system_qty,
                    phase1_qty = excluded.phase1_qty,
                    phase2_qty = excluded.phase2_qty,
                    final_prep_qty = excluded.final_prep_qty,
                    adjusted_by = excluded.adjusted_by,
                    adjusted_time = excluded.adjusted_time,
                    is_overridden = 1,
                    updated_at = CURRENT_TIMESTAMP
            """, (plan_date, outlet_id, sku, sys_qty, man_p1, man_p2, man_total, staff, time_str))

            # Ghi lịch sử vào bảng kiểm toán tbl_forecast_adjustments
            cur.execute("""
                INSERT INTO tbl_forecast_adjustments
                (plan_date, outlet_id, item_sku, system_qty, manual_qty, adjusted_by, reason)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (plan_date, outlet_id, sku, sys_qty, man_total, staff, 'Điều chỉnh trực tiếp trên Bảng Lệnh Dự Trù Bếp (Tab 1)'))

        conn.commit()
        conn.close()
    return {"ok": True}


def save_ck_order_action(payload):
    """Lưu trạng thái Đơn đặt hàng Bếp Trung Tâm (Tab 2) vào tbl_ck_orders."""
    plan_date = payload.get('date', '')
    outlet_id = payload.get('outletId', 'CN1')
    state = payload.get('state', {})

    status = state.get('status', 'DRAFT')
    po_code = state.get('poCode')
    sent_time = state.get('sentTime')
    sent_by = state.get('sentBy')
    items_json = json.dumps(state.get('items', {}), ensure_ascii=False)

    with DB_LOCK:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO tbl_ck_orders (plan_date, outlet_id, po_code, status, sent_time, sent_by, items_json, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(plan_date, outlet_id) DO UPDATE SET
                po_code = excluded.po_code,
                status = excluded.status,
                sent_time = excluded.sent_time,
                sent_by = excluded.sent_by,
                items_json = excluded.items_json,
                updated_at = CURRENT_TIMESTAMP
        """, (plan_date, outlet_id, po_code, status, sent_time, sent_by, items_json))
        conn.commit()
        conn.close()
    return {"ok": True}


def save_ist_action(payload):
    """Lưu danh sách Phiếu Vay Mượn Nội Bộ (Tab 3) vào tbl_ist_transfers."""
    plan_date = payload.get('date', '')
    action = payload.get('action', 'SAVE')

    with DB_LOCK:
        conn = get_connection()
        cur = conn.cursor()
        if action == 'RESET':
            cur.execute("DELETE FROM tbl_ist_transfers WHERE plan_date = ?", (plan_date,))
        else:
            ist_list = payload.get('list', [])
            ist_json = json.dumps(ist_list, ensure_ascii=False)
            cur.execute("""
                INSERT INTO tbl_ist_transfers (plan_date, ist_list_json, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(plan_date) DO UPDATE SET
                    ist_list_json = excluded.ist_list_json,
                    updated_at = CURRENT_TIMESTAMP
            """, (plan_date, ist_json))
        conn.commit()
        conn.close()
    return {"ok": True}


def save_eod_action(payload):
    """Lưu dữ liệu Kiểm Kê Cuối Ngày (Tab 4) vào tbl_eod_audits."""
    plan_date = payload.get('date', '')
    state = payload.get('state', {})
    locked = 1 if state.get('locked') else 0
    locked_time = state.get('lockedTime')
    locked_by = state.get('lockedBy')
    records_json = json.dumps(state.get('records', {}), ensure_ascii=False)

    with DB_LOCK:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO tbl_eod_audits (plan_date, locked, locked_time, locked_by, records_json, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(plan_date) DO UPDATE SET
                locked = excluded.locked,
                locked_time = excluded.locked_time,
                locked_by = excluded.locked_by,
                records_json = excluded.records_json,
                updated_at = CURRENT_TIMESTAMP
        """, (plan_date, locked, locked_time, locked_by, records_json))
        conn.commit()
        conn.close()
    return {"ok": True}


def save_bom_calibration_action(payload):
    """Lưu hoặc khôi phục định mức BOM do AI đề xuất (Tab 5) vào tbl_bom_calibrations & tbl_items."""
    action = payload.get('action', 'UPSERT')

    with DB_LOCK:
        conn = get_connection()
        cur = conn.cursor()

        if action == 'RESET_ALL':
            cur.execute("SELECT item_sku, base_rate FROM tbl_bom_calibrations")
            for row in cur.fetchall():
                cur.execute(
                    "UPDATE tbl_items SET rate_per_pax = ? WHERE item_sku = ?",
                    (row['base_rate'], str(row['item_sku']))
                )
            cur.execute("DELETE FROM tbl_bom_calibrations")
        elif action == 'DELETE_ONE':
            sku = str(payload.get('sku', ''))
            cur.execute("SELECT base_rate FROM tbl_bom_calibrations WHERE item_sku = ?", (sku,))
            r = cur.fetchone()
            if r:
                cur.execute("UPDATE tbl_items SET rate_per_pax = ? WHERE item_sku = ?", (r['base_rate'], sku))
            cur.execute("DELETE FROM tbl_bom_calibrations WHERE item_sku = ?", (sku,))
        elif action == 'UPSERT':
            cal = payload.get('calibration', {})
            sku = str(cal.get('sku', ''))
            base_rate = float(cal.get('baseRate', 0) or 0)
            new_rate = float(cal.get('calibratedRate', 0) or 0)
            staff = str(cal.get('staff', 'Bếp Trưởng'))
            time_str = str(cal.get('time', ''))

            cur.execute("""
                INSERT INTO tbl_bom_calibrations (item_sku, base_rate, calibrated_rate, calibrated_by, calibrated_time, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(item_sku) DO UPDATE SET
                    calibrated_rate = excluded.calibrated_rate,
                    calibrated_by = excluded.calibrated_by,
                    calibrated_time = excluded.calibrated_time,
                    updated_at = CURRENT_TIMESTAMP
            """, (sku, base_rate, new_rate, staff, time_str))

            cur.execute("UPDATE tbl_items SET rate_per_pax = ? WHERE item_sku = ?", (new_rate, sku))

        conn.commit()
        conn.close()
    return {"ok": True}
