# -*- coding: utf-8 -*-
"""Dữ liệu mô phỏng bổ sung phải khớp danh mục, file gốc và quy tắc của app."""
import make_demo_db as demo
from import_december import rows as december


def key_skus(db):
    return {r[0] for r in db.execute('SELECT item_sku FROM tbl_items WHERE is_key = 1')}


def test_so_ban_bo_sung_lap_du_15_ma(db):
    old = {(r['Date'], r['Outlet_ID'], r['SKU']) for r in december('5_kiem_ke_cuoi_ca_eod')}
    new = {(r['Date'], r['Outlet_ID'], r['SKU']) for r in demo.extra('so_ban_5_ma_T12_2026.csv')}
    assert not old & new
    assert {k[2] for k in old | new} == key_skus(db)
    assert len(old | new) == 31 * 4 * 15


def test_csdl_demo_chay_het_thang(db, params):
    # Khoảng 8.000 thao tác, mỗi thao tác một giao dịch: chạy trong bộ nhớ cho nhanh.
    disk, db = db, demo.database.connect(':memory:')
    disk.backup(db)
    stats, _ = demo.build(db, params)
    assert stats['ngay_khoa_so'] == 30 * 4
    # Than và cồn thạch không bao giờ hết; số đếm hôm trước là tồn đầu hôm sau, không tồn nào âm.
    must = tuple(params['stockPolicy']['mustStock'])
    assert db.execute('SELECT MIN(actual_qty) FROM tbl_eod_counts WHERE item_sku IN (?, ?)', must).fetchone()[0] > 0
    for sku, outlet, count, stock in db.execute(
            "SELECT c.item_sku, c.outlet_id, c.actual_qty, (SELECT SUM(qty) FROM tbl_stock_moves m WHERE m.outlet_id = c.outlet_id "
            "AND m.item_sku = c.item_sku AND m.plan_date <= c.plan_date) FROM tbl_eod_counts c").fetchall():
        assert count >= 0 and abs(count - stock) < 1e-6, (sku, outlet)
    # Đủ 167 mã được đếm mỗi ngày; mã chỉ đếm có lượng dùng suy ra và không bao giờ âm.
    assert db.execute('SELECT COUNT(*) FROM tbl_eod_counts').fetchone()[0] == 30 * 4 * 167
    assert db.execute("SELECT COUNT(*) FROM tbl_stock_moves WHERE kind = 'TIEU_THU' AND qty > 0").fetchone()[0] == 0
    # 31/12 còn mở để làm thử; đủ mẫu để hiệu chỉnh mọi mã.
    assert not db.execute("SELECT 1 FROM tbl_eod_locks WHERE plan_date >= ?", (demo.TODAY,)).fetchone()
    assert all(p['suggestedRate'] for p in demo.service.calibration_proposals(db, params))
