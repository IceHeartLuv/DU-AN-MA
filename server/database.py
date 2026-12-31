# -*- coding: utf-8 -*-
"""Cấu trúc CSDL SQLite và chuyển đổi từ phiên bản cũ.

Tồn kho không được lưu thành một con số: tồn = tổng so_luong trong tbl_stock_moves.
"""
import glob
import json
import os
import sqlite3
import time
from contextlib import contextmanager

SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SERVER_DIR, '..'))
DATA_DIR = os.path.join(ROOT_DIR, 'data')
CONFIG_DIR = os.path.join(ROOT_DIR, 'config')
DB_PATH = os.environ.get('KBBQ_DB') or os.path.join(DATA_DIR, 'kbbq_erp.db')
SCHEMA_VERSION = 7
# Giờ Việt Nam; CURRENT_TIMESTAMP của SQLite là giờ UTC.
NOW_SQL = "(datetime('now', '+7 hours'))"
UTC_COLUMNS = {'tbl_daily_forecast': 'updated_at', 'tbl_forecast_details': 'updated_at', 'tbl_ck_order_lines': 'updated_at',
               'tbl_consumption': 'updated_at', 'tbl_eod_counts': 'updated_at', 'tbl_stock_moves': 'created_at',
               'tbl_calibrations': 'created_at', 'tbl_audit_log': 'at'}

INTEGER_UOMS = {'QUA', 'QUẢ', 'PCS', 'LON', 'CHAI', 'CHIẾC', 'HỘP', 'GÓI', 'CỐC', 'BÌNH', 'BỘ', 'CUỘN', 'TỜ', 'SỢI',
                'THÙNG', 'BOX', 'BOT'}

SCHEMA = """
CREATE TABLE IF NOT EXISTS tbl_outlets (
    outlet_id TEXT PRIMARY KEY, outlet_name TEXT NOT NULL, table_count INTEGER DEFAULT 24,
    seat_capacity INTEGER DEFAULT 118, outlet_type TEXT DEFAULT 'BRANCH');
CREATE TABLE IF NOT EXISTS tbl_items (
    item_sku TEXT PRIMARY KEY, item_name TEXT NOT NULL, item_group TEXT, item_type TEXT, uom TEXT,
    rate_per_pax REAL DEFAULT 0, min_ss_safety REAL DEFAULT 0, substitute TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS tbl_daily_forecast (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    booked_morning INTEGER CHECK (booked_morning >= 0), booked_afternoon INTEGER CHECK (booked_afternoon >= 0),
    group_pax INTEGER NOT NULL DEFAULT 0 CHECK (group_pax >= 0), actual_pax INTEGER CHECK (actual_pax >= 0),
    group_afternoon INTEGER CHECK (group_afternoon >= 0),
    updated_by TEXT, updated_at TEXT DEFAULT {now}, version INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (plan_date, outlet_id));
CREATE TABLE IF NOT EXISTS tbl_forecast_details (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku), system_qty REAL NOT NULL DEFAULT 0,
    phase1_qty REAL NOT NULL CHECK (phase1_qty >= 0), phase2_qty REAL NOT NULL CHECK (phase2_qty >= 0),
    adjusted_by TEXT, updated_at TEXT DEFAULT {now}, version INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (plan_date, outlet_id, item_sku));
CREATE TABLE IF NOT EXISTS tbl_ck_orders (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    po_code TEXT, status TEXT NOT NULL DEFAULT 'DRAFT' CHECK (status IN ('DRAFT', 'SENT')),
    sent_at TEXT, sent_by TEXT, version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY (plan_date, outlet_id));
CREATE TABLE IF NOT EXISTS tbl_ck_order_lines (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL, item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku),
    packages INTEGER NOT NULL CHECK (packages >= 0), pkg_size REAL NOT NULL, is_custom INTEGER NOT NULL DEFAULT 0,
    received_qty REAL CHECK (received_qty >= 0), received_by TEXT, updated_by TEXT,
    updated_at TEXT DEFAULT {now}, version INTEGER NOT NULL DEFAULT 1,
    received_version INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (plan_date, outlet_id, item_sku),
    FOREIGN KEY (plan_date, outlet_id) REFERENCES tbl_ck_orders(plan_date, outlet_id));
CREATE TABLE IF NOT EXISTS tbl_ist (
    ist_id TEXT PRIMARY KEY, plan_date TEXT NOT NULL,
    lender_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id), borrower_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku), qty REAL NOT NULL CHECK (qty > 0),
    urgency TEXT NOT NULL, reason TEXT, status TEXT NOT NULL CHECK (status IN ('PENDING', 'IN_TRANSIT', 'COMPLETED', 'CANCELLED', 'REJECTED')),
    created_by TEXT, created_at TEXT, closed_by TEXT, closed_at TEXT, approved_by TEXT, approved_at TEXT,
    borrower_approved_by TEXT, borrower_approved_at TEXT, CHECK (lender_id <> borrower_id));
CREATE TABLE IF NOT EXISTS tbl_consumption (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku), qty REAL NOT NULL CHECK (qty >= 0),
    source TEXT NOT NULL DEFAULT 'nhap_tay', updated_by TEXT, updated_at TEXT DEFAULT {now},
    version INTEGER NOT NULL DEFAULT 1, PRIMARY KEY (plan_date, outlet_id, item_sku));
CREATE TABLE IF NOT EXISTS tbl_receipts (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku), qty REAL NOT NULL CHECK (qty >= 0),
    received_by TEXT, updated_at TEXT DEFAULT {now}, version INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (plan_date, outlet_id, item_sku));
CREATE TABLE IF NOT EXISTS tbl_eod_counts (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku), actual_qty REAL NOT NULL CHECK (actual_qty >= 0),
    counted_by TEXT, updated_at TEXT DEFAULT {now}, version INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (plan_date, outlet_id, item_sku));
CREATE TABLE IF NOT EXISTS tbl_eod_locks (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id),
    locked_by TEXT, locked_at TEXT, PRIMARY KEY (plan_date, outlet_id));
CREATE TABLE IF NOT EXISTS tbl_stock_moves (
    move_id INTEGER PRIMARY KEY AUTOINCREMENT, plan_date TEXT NOT NULL, created_at TEXT DEFAULT {now},
    outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id), item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku),
    kind TEXT NOT NULL CHECK (kind IN ('TON_DAU', 'NHAP_CK', 'TIEU_THU', 'IST_XUAT', 'IST_NHAN', 'HUY', 'DIEU_CHINH', 'NHAP_NCC', 'XUAT_CN')),
    qty REAL NOT NULL, ref TEXT NOT NULL DEFAULT '', created_by TEXT, lots TEXT,
    UNIQUE (plan_date, outlet_id, item_sku, kind, ref));
CREATE INDEX IF NOT EXISTS ix_moves ON tbl_stock_moves (outlet_id, item_sku, plan_date);
CREATE TABLE IF NOT EXISTS tbl_lot_marks (
    outlet_id TEXT NOT NULL REFERENCES tbl_outlets(outlet_id), plan_date TEXT NOT NULL, lots TEXT NOT NULL,
    PRIMARY KEY (outlet_id, plan_date));
CREATE TABLE IF NOT EXISTS tbl_calibrations (
    calibration_id INTEGER PRIMARY KEY AUTOINCREMENT, item_sku TEXT NOT NULL REFERENCES tbl_items(item_sku),
    old_rate REAL NOT NULL, observed_rate REAL, new_rate REAL NOT NULL, sample_count INTEGER NOT NULL,
    created_by TEXT, created_at TEXT DEFAULT {now});
CREATE TABLE IF NOT EXISTS tbl_calibration_samples (
    plan_date TEXT NOT NULL, outlet_id TEXT NOT NULL, item_sku TEXT NOT NULL,
    calibration_id INTEGER NOT NULL REFERENCES tbl_calibrations(calibration_id),
    PRIMARY KEY (plan_date, outlet_id, item_sku));
CREATE TABLE IF NOT EXISTS tbl_users (
    username TEXT PRIMARY KEY, display_name TEXT NOT NULL, station TEXT NOT NULL, outlet_id TEXT NOT NULL,
    pw_salt BLOB NOT NULL, pw_hash BLOB NOT NULL, pw_iterations INTEGER NOT NULL, active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS tbl_sessions (
    token_hash TEXT PRIMARY KEY, username TEXT NOT NULL REFERENCES tbl_users(username) ON DELETE CASCADE,
    expires_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS tbl_ops (
    op_id TEXT PRIMARY KEY, username TEXT NOT NULL, response TEXT NOT NULL, created_at REAL NOT NULL);
CREATE INDEX IF NOT EXISTS ix_ops_time ON tbl_ops (created_at);
CREATE TABLE IF NOT EXISTS tbl_audit_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT DEFAULT {now}, username TEXT NOT NULL,
    action TEXT NOT NULL, plan_date TEXT, outlet_id TEXT, item_sku TEXT, old_value TEXT, new_value TEXT, reason TEXT);
CREATE INDEX IF NOT EXISTS ix_audit_day ON tbl_audit_log (plan_date);
CREATE INDEX IF NOT EXISTS ix_audit_at ON tbl_audit_log (at);
""".replace('{now}', NOW_SQL)

ITEM_COLUMNS = {'base_rate': 'REAL', 'cost': 'REAL', 'pkg': 'TEXT', 'pkg_size': 'REAL', 'pkg_unit': 'TEXT', 'cost_src': 'TEXT',
                'is_key': 'INTEGER NOT NULL DEFAULT 0', 'is_int': 'INTEGER NOT NULL DEFAULT 0', 'sort_order': 'INTEGER'}
LEGACY = ('tbl_daily_forecast', 'tbl_forecast_details', 'tbl_ck_orders', 'tbl_ist_transfers', 'tbl_eod_audits',
          'tbl_bom_calibrations')


def connect(path=None):
    conn = sqlite3.connect(path or DB_PATH, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


@contextmanager
def transaction(conn):
    conn.execute('BEGIN IMMEDIATE')
    try:
        yield conn
    except BaseException:
        conn.execute('ROLLBACK')
        raise
    conn.execute('COMMIT')


DUMP_HOURS = 24


def _dumps(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    return sorted(glob.glob(os.path.join(glob.escape(os.path.dirname(path)), 'backups', glob.escape(stem) + '_kiem_ke_*.db')), key=os.path.getmtime)


def prune_dumps(path):
    """Xóa bản sao lưu kiểm kê quá 24 giờ, luôn giữ bản mới nhất. Không đụng tới bản sao lưu lúc nâng cấp."""
    for f in _dumps(path)[:-1]:
        if time.time() - os.path.getmtime(f) > DUMP_HOURS * 3600:
            try:
                os.remove(f)
            except OSError:
                pass  # đang có chương trình mở, lần sau xóa


def dump(conn, label):
    """Sao lưu toàn bộ CSDL sau khi khóa sổ. Trả về tên file; CSDL trong bộ nhớ thì không có gì để lưu."""
    path = conn.execute('PRAGMA database_list').fetchone()['file']
    if not path:
        return None
    folder = os.path.join(os.path.dirname(path), 'backups')
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, f"{os.path.splitext(os.path.basename(path))[0]}_kiem_ke_{label}_{time.strftime('%Y%m%d_%H%M%S')}.db")
    tmp = target + '.tmp'
    try:
        copy = sqlite3.connect(tmp)
        try:
            conn.backup(copy)
            if copy.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise sqlite3.DatabaseError('Bản sao lưu bị hỏng')
        finally:
            copy.close()
        os.replace(tmp, target)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    prune_dumps(path)
    return os.path.basename(target)


def _read_json(*parts):
    with open(os.path.join(*parts), encoding='utf-8') as f:
        return json.load(f)


def _tables(conn):
    return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def _seed(conn):
    """Nạp chi nhánh và danh mục. Lỗi đọc file sẽ dừng chương trình thay vì để danh mục rỗng."""
    for o in _read_json(CONFIG_DIR, 'params.json')['outlets']:
        size = (24, 118) if o['type'] == 'BRANCH' else (0, 0)
        conn.execute('INSERT INTO tbl_outlets VALUES (?, ?, ?, ?, ?) '
                     'ON CONFLICT (outlet_id) DO UPDATE SET outlet_name = excluded.outlet_name',
                     (o['code'], o['fullName'], *size, o['type']))
    key_cfg = _read_json(CONFIG_DIR, 'key_items.json')
    items = _read_json(DATA_DIR, 'items_data.json') + key_cfg['extraItems']
    for i, r in enumerate(items):
        rate = float(r.get('rate_per_pax') or 0)
        conn.execute('INSERT OR IGNORE INTO tbl_items (item_sku, item_name, item_group, item_type, uom, rate_per_pax, '
                     'substitute, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                     (str(r['sku']), r['name'], r['group'], r['type'], r['uom'], rate, r.get('substitute') or '', r.get('note') or ''))
        conn.execute('UPDATE tbl_items SET base_rate = COALESCE(base_rate, ?), is_int = ?, sort_order = ?, note = ? WHERE item_sku = ?',
                     (rate, int(r['uom'].upper() in INTEGER_UOMS), i, r.get('note') or '', str(r['sku'])))
    costs = {k['sku']: (1, k['cost'], k['pkg'], k['pkgSize'], k['pkgUnit'], k['src']) for k in key_cfg['keyItems']}
    costs.update((sku, (0, *v)) for sku, v in _read_json(CONFIG_DIR, 'item_costs.json')['items'].items())
    for sku, v in costs.items():
        if conn.execute('UPDATE tbl_items SET is_key = ?, cost = ?, pkg = ?, pkg_size = ?, pkg_unit = ?, cost_src = ? WHERE item_sku = ?', (*v, sku)).rowcount != 1:
            raise RuntimeError(f'Mặt hàng {sku} trong config không có trong danh mục')


def _migrate_v1(conn):
    """Chuyển từ CSDL cũ. Bảng cũ còn dữ liệu được giữ lại với tiền tố legacy_, không xóa."""
    tables = _tables(conn)
    for t in LEGACY:
        if t not in tables:
            continue
        if conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:
            conn.execute(f'ALTER TABLE {t} RENAME TO legacy_{t}')
        else:
            conn.execute(f'DROP TABLE {t}')


def _copy_legacy_overrides(conn):
    if 'legacy_tbl_forecast_details' in _tables(conn):
        conn.execute("""INSERT OR IGNORE INTO tbl_forecast_details
            (plan_date, outlet_id, item_sku, system_qty, phase1_qty, phase2_qty, adjusted_by, updated_at)
            SELECT plan_date, outlet_id, item_sku, system_qty, phase1_qty, phase2_qty, adjusted_by, updated_at
            FROM legacy_tbl_forecast_details WHERE is_overridden = 1 AND phase1_qty >= 0 AND phase2_qty >= 0
              AND outlet_id IN (SELECT outlet_id FROM tbl_outlets) AND item_sku IN (SELECT item_sku FROM tbl_items)""")


def init_db(path=None):
    """Tạo mới hoặc nâng cấp CSDL. Chạy lại nhiều lần cho cùng kết quả."""
    path = path or DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = connect(path)
    try:
        version = conn.execute('PRAGMA user_version').fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RuntimeError(f'CSDL phiên bản {version} mới hơn chương trình ({SCHEMA_VERSION})')
        if version < SCHEMA_VERSION and 'tbl_items' in _tables(conn):
            backup_dir = os.path.join(os.path.dirname(path), 'backups')
            os.makedirs(backup_dir, exist_ok=True)
            # Dùng backup của SQLite để lấy cả phần còn trong nhật ký ghi.
            copy = sqlite3.connect(os.path.join(backup_dir, time.strftime(f'kbbq_erp_v{version or 1}_%Y%m%d_%H%M%S.db')))
            conn.backup(copy)
            copy.close()
        with transaction(conn):
            if version == 0:
                _migrate_v1(conn)
            old_ist = 0 < version < 3
            if old_ist:  # thêm bước duyệt: SQLite không sửa được CHECK nên phải dựng lại bảng
                conn.execute('ALTER TABLE tbl_ist RENAME TO tbl_ist_v2')
            old_moves = 0 < version < 7  # thêm loại giao dịch của Bếp Trung Tâm và cột lots
            if old_moves:
                conn.execute('DROP INDEX IF EXISTS ix_moves')
                conn.execute('ALTER TABLE tbl_stock_moves RENAME TO tbl_stock_moves_v6')
            for stmt in SCHEMA.split(';\n'):
                if stmt.strip():
                    conn.execute(stmt)
            if old_ist:
                cols = 'ist_id, plan_date, lender_id, borrower_id, item_sku, qty, urgency, reason, status, created_by, created_at, closed_by, closed_at'
                conn.execute(f'INSERT INTO tbl_ist ({cols}) SELECT {cols} FROM tbl_ist_v2')
                conn.execute('DROP TABLE tbl_ist_v2')
            if old_moves:
                cols = 'move_id, plan_date, created_at, outlet_id, item_sku, kind, qty, ref, created_by'
                conn.execute(f'INSERT INTO tbl_stock_moves ({cols}) SELECT {cols} FROM tbl_stock_moves_v6')
                conn.execute('DROP TABLE tbl_stock_moves_v6')
            have = {r['name'] for r in conn.execute('PRAGMA table_info(tbl_items)')}
            for col, kind in ITEM_COLUMNS.items():
                if col not in have:
                    conn.execute(f'ALTER TABLE tbl_items ADD COLUMN {col} {kind}')
            if 'group_afternoon' not in {r['name'] for r in conn.execute('PRAGMA table_info(tbl_daily_forecast)')}:
                conn.execute('ALTER TABLE tbl_daily_forecast ADD COLUMN group_afternoon INTEGER CHECK (group_afternoon >= 0)')
            if 0 < version < 4:  # các bản trước ghi giờ UTC
                for table, col in UTC_COLUMNS.items():
                    conn.execute(f"UPDATE {table} SET {col} = COALESCE(datetime({col}, '+7 hours'), {col})")
            if 'borrower_approved_by' not in {r['name'] for r in conn.execute('PRAGMA table_info(tbl_ist)')}:
                conn.execute('ALTER TABLE tbl_ist ADD COLUMN borrower_approved_by TEXT')
                conn.execute('ALTER TABLE tbl_ist ADD COLUMN borrower_approved_at TEXT')
            if 0 < version < 5:
                # Trước đây hàng rời kho rồi mới chờ bên mượn nhận. Nay hai kho đổi cùng lúc, nên phiếu đang đi được cộng luôn cho bên mượn.
                conn.execute("INSERT OR IGNORE INTO tbl_stock_moves (plan_date, outlet_id, item_sku, kind, qty, ref, created_by) "
                             "SELECT plan_date, borrower_id, item_sku, 'IST_NHAN', qty, ist_id, 'nang_cap' FROM tbl_ist WHERE status = 'IN_TRANSIT'")
                conn.execute("UPDATE tbl_ist SET status = 'COMPLETED', closed_by = 'nang_cap' WHERE status = 'IN_TRANSIT'")
            _seed(conn)
            if version == 0:
                _copy_legacy_overrides(conn)
            conn.execute(f'PRAGMA user_version = {SCHEMA_VERSION}')
    finally:
        conn.close()
