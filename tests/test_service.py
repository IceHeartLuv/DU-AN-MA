# -*- coding: utf-8 -*-
import json
import os
import shutil
import sqlite3
import uuid

import pytest

import database
import import_december
import service
from conftest import ROOT, USERS
from errors import ApiError

D1, D2 = '2026-12-01', '2026-12-02'
BO = 'NVL-BO-01'


class Api:
    def __init__(self, conn, params):
        self.conn, self.params = conn, params

    def __call__(self, who, type_, **kw):
        station, outlet = USERS[who]
        user = {'username': who, 'name': who, 'station': station, 'outlet': outlet}
        op = {'opId': str(uuid.uuid4()), 'type': type_, 'date': D1, 'outletId': 'CN1', **kw}
        return service.run_op(self.conn, user, self.params, op)

    def fails(self, status, who, type_, **kw):
        with pytest.raises(ApiError) as e:
            self(who, type_, **kw)
        assert e.value.status == status, e.value.body
        return e.value.body

    def stock(self, day=D1, outlet='CN1', sku=BO):
        return service.outlet_state(self.conn, outlet, day)['stock'][sku]


@pytest.fixture
def api(db, params):
    return Api(db, params)


def keys(conn):
    return [r['item_sku'] for r in conn.execute('SELECT item_sku FROM tbl_items WHERE is_key = 1')]


def full_day(api, day=D1, outlet='CN1', opening=20, sold=8, count=11, first=True):
    for sku in keys(api.conn):
        if first:
            api('chef', 'opening.set', date=day, outletId=outlet, sku=sku, qty=opening)
        api('chef', 'consumption.set', date=day, outletId=outlet, sku=sku, qty=sold)
        api('chef', 'count.set', date=day, outletId=outlet, sku=sku, qty=count)


def test_ngay_moi_khong_co_so_gia(api):
    s = api.stock()
    assert not s['hasOpening'] and s['sold'] is None and s['count'] is None and s['received'] is None
    assert api.conn.execute('SELECT COUNT(*) FROM tbl_ist').fetchone()[0] == 0


def test_ton_cuoi_ngay_thanh_ton_dau_ngay_sau_dung_mot_lan(api):
    full_day(api)
    api('chef', 'eod.lock')
    for _ in range(3):
        api.fails(409, 'chef', 'eod.lock')
        assert api.stock(D2)['opening'] == 11
    assert service.stock_until(api.conn, 'CN1', BO, D1) == 11
    api.fails(409, 'chef', 'opening.set', date=D2, sku=BO, qty=99)


def test_khoa_so_can_du_so_lieu(api):
    assert 'còn thiếu 15 mã' in api.fails(409, 'chef', 'eod.lock')['error']


def test_ngay_da_khoa_khong_sua_duoc_va_mo_khoa_co_ly_do(api):
    full_day(api)
    api('ql1', 'eod.lock')
    api.fails(409, 'thit1', 'consumption.set', sku=BO, qty=1)
    api.fails(409, 'thit1', 'count.set', sku=BO, qty=1)
    api.fails(403, 'thit1', 'eod.unlock', reason='đếm lại cho đúng')
    api.fails(400, 'ql1', 'eod.unlock', reason=' ')
    api('ql1', 'eod.unlock', reason='Đếm nhầm thịt bò')
    log = api.conn.execute("SELECT * FROM tbl_audit_log WHERE action = 'eod.unlock'").fetchone()
    assert log['username'] == 'ql1' and log['reason'] == 'Đếm nhầm thịt bò'
    assert service.stock_until(api.conn, 'CN1', BO, D1) == 12  # 20 - 8, đã bỏ chênh lệch


def test_mo_khoa_phai_theo_thu_tu(api):
    full_day(api)
    api('chef', 'eod.lock')
    full_day(api, day=D2, sold=2, count=9, first=False)
    api('chef', 'eod.lock', date=D2)
    assert D2 in api.fails(409, 'chef', 'eod.unlock', reason='sửa ngày đầu')['error']


def test_phai_khoa_ngay_truoc_truoc(api):
    full_day(api)
    full_day(api, day=D2, sold=2, count=9, first=False)
    assert D1 in api.fails(409, 'chef', 'eod.lock', date=D2)['error']


def test_dat_va_nhan_tach_rieng(api):
    api.fails(409, 'thit1', 'receipt.set', sku=BO, qty=5)
    api('ql1', 'order.send', lines=[{'sku': BO, 'packages': 3}])
    assert api.stock()['received'] is None and service.stock_until(api.conn, 'CN1', BO, D1) == 0
    api('thit1', 'receipt.set', sku=BO, qty=12.5)
    api('thit1', 'receipt.set', sku=BO, qty=12.5)
    assert service.stock_until(api.conn, 'CN1', BO, D1) == 12.5
    api.fails(409, 'ql1', 'order.line', sku=BO, packages=9)
    api.fails(409, 'ql1', 'order.reopen', reason='muốn đổi số')


def test_vay_muon_kiem_ton_va_chi_cong_khi_nhan(api):
    ist = dict(lender='CN2', borrower='CN1', sku=BO, qty=4, urgency='red', reason='hết hàng')
    api.fails(409, 'thit1', 'ist.create', **ist)
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    i = api('thit1', 'ist.create', **ist)['istId']
    assert service.stock_until(api.conn, 'CN2', BO, D1) == 6 and service.stock_until(api.conn, 'CN1', BO, D1) == 0
    api.fails(403, 'thit2', 'ist.receive', istId=i)
    api('thit1', 'ist.receive', istId=i)
    api.fails(409, 'thit1', 'ist.receive', istId=i)
    assert service.stock_until(api.conn, 'CN1', BO, D1) == 4
    api('thit1', 'consumption.set', sku=BO, qty=3)
    api.fails(409, 'chef', 'ist.cancel', istId=i, reason='nhập nhầm')  # hàng đã dùng


def test_huy_phieu_tra_lai_ton_va_giu_lich_su(api):
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    i = api('thit1', 'ist.create', lender='CN2', borrower='CN1', sku=BO, qty=4, urgency='yellow')['istId']
    api('thit1', 'ist.cancel', istId=i, reason='không cần nữa')
    assert service.stock_until(api.conn, 'CN2', BO, D1) == 10
    assert api.conn.execute('SELECT status FROM tbl_ist').fetchone()[0] == 'CANCELLED'


def test_khong_tieu_thu_qua_ton(api):
    api('chef', 'opening.set', sku=BO, qty=5)
    assert 'âm' in api.fails(409, 'thit1', 'consumption.set', sku=BO, qty=6)['error']
    assert api.stock()['sold'] is None


def test_phan_quyen(api):
    api.fails(403, 'thit1', 'count.set', outletId='CN2', sku=BO, qty=1)
    api.fails(403, 'bar1', 'count.set', sku=BO, qty=1)
    api.fails(403, 'thit1', 'order.send', lines=[{'sku': BO, 'packages': 1}])
    api.fails(403, 'thit1', 'forecast.set', bookedMorning=10)
    api.fails(403, 'ql1', 'calibration.apply', sku=BO)
    user = {'username': 'thit1', 'name': 'x', 'station': 'STATION_MEAT', 'outlet': 'CN1'}
    assert list(service.get_state(api.conn, user, api.params, D1)['outlets']) == ['CN1']


@pytest.mark.parametrize('bad', [{'qty': -999}, {'qty': 'abc'}, {'qty': float('nan')}, {'qty': True}, {'qty': 1e12}, {'sku': 'LA-1'},
                                 {'sku': None}, {'outletId': 'CN9'}, {'date': '2026-13-01'}, {'date': "1' OR 1=1"}, {'date': '2026-02-30'}])
def test_du_lieu_sai_bi_tu_choi(api, bad):
    api.fails(400, 'chef', 'count.set', **{'sku': BO, 'qty': 1, **bad})


def test_so_le_bi_tu_choi_voi_hang_dem_chiec(api):
    api.fails(400, 'chef', 'count.set', sku='DU-13', qty=1.5)


def test_gui_lai_cung_ma_khong_ghi_hai_lan(api):
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    op = dict(opId='lap-lai-0001', lender='CN2', borrower='CN1', sku=BO, qty=4, urgency='red')
    assert api('thit1', 'ist.create', **op) == api('thit1', 'ist.create', **op)
    assert api.conn.execute('SELECT COUNT(*) FROM tbl_ist').fetchone()[0] == 1


def test_hai_nguoi_sua_cung_o(api):
    api('thit1', 'count.set', sku=BO, qty=5, baseVersion=0)
    body = api.fails(409, 'chef', 'count.set', sku=BO, qty=7, baseVersion=0)
    assert body['conflict'] and api.stock()['count'] == 5


def test_hai_chi_nhanh_khong_ghi_de_nhau(api):
    api('thit1', 'count.set', sku=BO, qty=5)
    api('thit2', 'count.set', outletId='CN2', sku=BO, qty=6)
    assert api.stock()['count'] == 5 and api.stock(outlet='CN2')['count'] == 6


def test_dinh_muc_chi_doi_mot_lan_voi_cung_mau(api):
    api.conn.execute('BEGIN')
    for d in range(1, 9):
        day = f'2026-12-{d:02d}'
        api.conn.execute('INSERT INTO tbl_daily_forecast (plan_date, outlet_id, actual_pax) VALUES (?, ?, 100)', (day, 'CN1'))
        api.conn.execute('INSERT INTO tbl_consumption (plan_date, outlet_id, item_sku, qty) VALUES (?, ?, ?, 9)', (day, 'CN1', BO))
        api.conn.execute('INSERT INTO tbl_eod_locks VALUES (?, ?, ?, ?)', (day, 'CN1', 'x', 'x'))
    api.conn.execute('COMMIT')
    assert api('chef', 'calibration.apply', sku=BO)['rate'] == pytest.approx(0.055)  # chặn ở +10%
    for _ in range(4):
        api.fails(409, 'chef', 'calibration.apply', sku=BO)
    assert api('chef', 'calibration.revert', sku=BO)['rate'] == 0.05


def test_thang_12_khop_file_kiem_ke(db):
    result = import_december.run(db)
    rows = import_december.rows('5_kiem_ke_cuoi_ca_eod')
    for r in rows:
        got = service.stock_until(db, r['Outlet_ID'], r['SKU'], r['Date'])
        assert got == pytest.approx(float(r['Actual_Count_22h30']), abs=0.01)
    assert len(rows) == 1240 and result['ban_vuot_ton'] == 16
    with pytest.raises(RuntimeError):
        import_december.run(db)


def test_nang_cap_csdl_cu(tmp_path):
    """Nâng cấp bản sao CSDL cũ hai lần: giữ dữ liệu cũ, không mất danh mục."""
    path = str(tmp_path / 'cu.db')
    c = sqlite3.connect(path)
    c.executescript("""CREATE TABLE tbl_items (item_sku TEXT PRIMARY KEY, item_name TEXT, item_group TEXT, item_type TEXT, uom TEXT,
        rate_per_pax REAL, min_ss_safety REAL, substitute TEXT, note TEXT);
        INSERT INTO tbl_items VALUES ('35001769', 'Tên cũ', 'THỊT BÒ SƠ CHẾ', 'Prep', 'KG', 0.0632, 0, '', '');
        CREATE TABLE tbl_forecast_details (plan_date TEXT, outlet_id TEXT, item_sku TEXT, system_qty REAL, phase1_qty REAL, phase2_qty REAL,
        final_qty REAL, is_overridden INTEGER, adjusted_by TEXT, updated_at TEXT);
        INSERT INTO tbl_forecast_details VALUES ('2026-12-30', 'CN2', '35001769', 10, 8, 4, 12, 1, 'A', 'x');
        CREATE TABLE tbl_eod_audits (plan_date TEXT, outlet_id TEXT);""")
    c.close()
    database.init_db(path)
    database.init_db(path)
    c = database.connect(path)
    r = c.execute('SELECT * FROM tbl_forecast_details').fetchall()
    assert len(r) == 1 and (r[0]['phase1_qty'], r[0]['phase2_qty']) == (8, 4)
    assert c.execute('SELECT COUNT(*) FROM legacy_tbl_forecast_details').fetchone()[0] == 1
    assert c.execute('SELECT COUNT(*) FROM tbl_items').fetchone()[0] == 167
    assert len(os.listdir(tmp_path / 'backups')) == 1
    c.close()


def test_nap_danh_muc_loi_thi_dung(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DATA_DIR', str(tmp_path))
    with pytest.raises(FileNotFoundError):
        database.init_db(str(tmp_path / 'moi.db'))


def test_ban_sao_csdl_that_nang_cap_duoc(tmp_path):
    src = os.path.join(ROOT, 'data', 'kbbq_erp.db')
    if not os.path.exists(src):
        pytest.skip('không có CSDL')
    path = str(tmp_path / 'that.db')
    shutil.copy2(src, path)
    database.init_db(path)
    c = database.connect(path)
    assert not c.execute('PRAGMA foreign_key_check').fetchall()
    assert json.loads(json.dumps(service.outlet_state(c, 'CN1', D1)))
    c.close()
