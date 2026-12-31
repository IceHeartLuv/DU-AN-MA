# -*- coding: utf-8 -*-
import json
import os
import shutil
import sqlite3
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest

import database
import import_december
import service
from conftest import ROOT, USERS
from errors import ApiError

D1, D2 = '2026-12-01', '2026-12-02'
MON = '2026-12-07'
FUEL = [{'sku': 'NL-01', 'packages': 50}, {'sku': 'NL-02', 'packages': 50}]
BO = 'NVL-BO-01'
RAU = '10000737'  # Bắp cải >= 400gram/cây, mã chỉ đếm
PARAMS = service.fc.load_params()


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
        return service.outlet_state(self.conn, outlet, day, PARAMS)['stock'][sku]


@pytest.fixture
def api(db, params):
    return Api(db, params)


def at(monkeypatch, day, hour='22:30'):
    monkeypatch.setattr(service, 'clock', lambda: datetime.fromisoformat(f'{day} {hour}'))


def keys(conn):
    return [r['item_sku'] for r in conn.execute('SELECT item_sku FROM tbl_items WHERE is_key = 1')]


def count_others(api, day=D1, outlet='CN1', qty=5):
    """Đếm mọi mã ngoài 15 mã trọng yếu."""
    for r in api.conn.execute('SELECT item_sku FROM tbl_items WHERE is_key = 0').fetchall():
        api('chef', 'count.set', date=day, outletId=outlet, sku=r[0], qty=qty)


def full_day(api, day=D1, outlet='CN1', opening=20, sold=8, count=11, first=True):
    count_others(api, day, outlet)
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


def test_khach_doan_buoi_chieu_luu_rieng(api, tmp_path):
    f = dict(bookedMorning=20, bookedAfternoon=None, groupPax=10, actualPax=None)
    api('chef', 'forecast.set', **f, groupAfternoon=45)
    state = service.outlet_state(api.conn, 'CN1', D1, PARAMS)['forecast']
    assert (state['groupPax'], state['groupAfternoon']) == (10, 45)
    assert service.outlet_state(api.conn, 'CN1', '2026-11-30', PARAMS)['ahead'][D1]['groupAfternoon'] == 45
    full_day(api)
    api('chef', 'eod.lock')
    api.fails(409, 'chef', 'forecast.set', **f, groupAfternoon=50)


def test_csdl_ban_truoc_them_cot_khach_doan_chieu(tmp_path):
    path = str(tmp_path / 'ban2.db')
    database.init_db(path)
    c = database.connect(path)
    c.execute('ALTER TABLE tbl_daily_forecast DROP COLUMN group_afternoon')
    c.execute("INSERT INTO tbl_daily_forecast (plan_date, outlet_id, group_pax) VALUES (?, 'CN1', 7)", (D1,))
    c.close()
    database.init_db(path)
    database.init_db(path)
    c = database.connect(path)
    f = service.outlet_state(c, 'CN1', D1, PARAMS)['forecast']
    assert (f['groupPax'], f['groupAfternoon']) == (7, None)
    c.close()


def test_khoa_so_can_du_so_lieu(api):
    assert 'Số đếm còn thiếu 167 mã' in api.fails(409, 'chef', 'eod.lock')['error']
    full_day(api)
    api('chef', 'count.set', sku=RAU, qty=None)
    assert 'Số đếm còn thiếu 1 mã' in api.fails(409, 'chef', 'eod.lock')['error']


def test_ma_chi_dem_suy_ra_luong_dung(api, monkeypatch):
    s = lambda day=D1: api.stock(day, sku=RAU)
    moves = lambda day=D1: [tuple(m) for m in api.conn.execute("SELECT kind, qty FROM tbl_stock_moves WHERE item_sku = ? AND plan_date = ? AND ref = 'KIEM_KE'", (RAU, day))]
    api.fails(400, 'chef', 'consumption.set', sku=RAU, qty=1)  # mã chỉ đếm thì không nhập số bán
    api.fails(403, 'thit1', 'count.set', sku=RAU, qty=1)
    # Lần đếm đầu chưa có tồn đầu: chỉ làm tồn đầu ngày sau, dù trong ngày có nhận hàng.
    api('ql1', 'receipt.set', sku=RAU, qty=3)
    full_day(api)
    api('chef', 'eod.lock')
    assert moves() == [('DIEU_CHINH', 2)] and s(D2)['opening'] == 5
    at(monkeypatch, D2)
    # Ngày sau: 5 + 4 nhận - 2.5 đếm = 6.5 đã dùng.
    api('ql1', 'receipt.set', date=D2, sku=RAU, qty=9)
    api('ql1', 'receipt.set', date=D2, sku=RAU, qty=4, baseVersion=1)
    api.fails(409, 'ql1', 'receipt.set', date=D2, sku=RAU, qty=7, baseVersion=1)
    assert (s(D2)['received'], s(D2)['receivedVersion']) == (4, 2)
    full_day(api, day=D2, sold=2, count=9, first=False)
    api('ql1', 'count.set', date=D2, sku=RAU, qty=2.5)
    api('ql1', 'eod.lock', date=D2)
    assert moves(D2) == [('TIEU_THU', -6.5)] and s('2026-12-03')['opening'] == 2.5
    # Mở khóa bỏ phần suy ra; đếm nhiều hơn lượng có thì ghi dư, lượng dùng không âm.
    api('ql1', 'eod.unlock', date=D2, reason='đếm nhầm rau')
    assert moves(D2) == [] and service.stock_until(api.conn, 'CN1', RAU, D2) == 9
    api('ql1', 'count.set', date=D2, sku=RAU, qty=10)
    api('ql1', 'eod.lock', date=D2)
    assert moves(D2) == [('DIEU_CHINH', 1)] and s('2026-12-03')['opening'] == 10
    log = api.conn.execute("SELECT new_value FROM tbl_audit_log WHERE action = 'eod.lock' ORDER BY log_id DESC").fetchone()[0]
    assert json.loads(log)[RAU] == 1


def test_khoa_so_tao_ban_sao_luu_khoi_phuc_duoc(api, tmp_path):
    folder = tmp_path / 'backups'
    folder.mkdir(exist_ok=True)
    old, upgrade = folder / 'test_kiem_ke_CN9_x.db', folder / 'test_v3_20250101_000000.db'
    for f in (old, upgrade):
        f.write_bytes(b'x')
        os.utime(f, (time.time() - 25 * 3600,) * 2)
    full_day(api)
    name = api('ql1', 'eod.lock')['backup']
    assert name.startswith('test_kiem_ke_CN1_2026-12-01_')
    assert sorted(os.listdir(folder)) == sorted([name, upgrade.name])  # bản quá 24 giờ bị xóa, bản lúc nâng cấp thì giữ
    # Khôi phục: chép đè file là chạy được, số liệu y như lúc khóa.
    restored = tmp_path / 'khoi_phuc.db'
    shutil.copy2(folder / name, restored)
    database.init_db(str(restored))
    c = database.connect(str(restored))
    for t in ('tbl_stock_moves', 'tbl_eod_counts', 'tbl_eod_locks', 'tbl_users', 'tbl_audit_log'):
        assert [tuple(r) for r in c.execute(f'SELECT * FROM {t}')] == [tuple(r) for r in api.conn.execute(f'SELECT * FROM {t}')], t
    c.close()
    # Bản mới nhất được giữ dù đã quá 24 giờ.
    os.utime(folder / name, (time.time() - 90 * 3600,) * 2)
    database.prune_dumps(database.DB_PATH)
    assert (folder / name).exists()


def test_sao_luu_loi_khong_lam_hong_viec_khoa_so(api, monkeypatch):
    def broken(*_):
        raise OSError('hết chỗ')
    monkeypatch.setattr(service, 'dump', broken)
    full_day(api)
    assert api('ql1', 'eod.lock')['backup'] is None
    assert api.conn.execute('SELECT COUNT(*) FROM tbl_eod_locks').fetchone()[0] == 1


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


def test_khoa_so_can_so_nhan_cua_dong_co_dat(api):
    api('chef', 'order.send', lines=[{'sku': BO, 'packages': 3}, {'sku': 'DU-13', 'packages': 0}, *FUEL])
    full_day(api, count=12)
    error = api.fails(409, 'chef', 'eod.lock')['error']
    assert 'Số nhận còn thiếu 3 mã' in error  # thịt bò, than, cồn; dòng 0 kiện không tính
    for sku in (BO, 'NL-01', 'NL-02'):
        api('chef', 'receipt.set', sku=sku, qty=0)  # không giao thì nhập 0
    api('chef', 'eod.lock')
    assert api.conn.execute("SELECT DISTINCT qty FROM tbl_stock_moves WHERE kind = 'DIEU_CHINH'").fetchall()[0][0] == 0


def test_ngay_da_khoa_chi_con_sua_duoc_khach_thuc_te(api):
    f = dict(bookedMorning=50, bookedAfternoon=60, groupPax=5)
    api('chef', 'forecast.set', **f, actualPax=None)
    api('chef', 'override.set', sku=BO, p1=3, p2=2, formulaTotal=4)
    full_day(api)
    api('chef', 'eod.lock')
    for change in ({'bookedMorning': 51}, {'bookedAfternoon': None}, {'groupPax': 6}):
        api.fails(409, 'chef', 'forecast.set', **{**f, **change}, actualPax=70)
    api.fails(409, 'chef', 'override.set', sku=BO, p1=1, p2=1, formulaTotal=4)
    api.fails(409, 'chef', 'override.delete', sku=BO)
    api.fails(409, 'chef', 'override.reset')
    api.fails(409, 'chef', 'order.line', sku=BO, packages=1)
    api.fails(409, 'chef', 'order.send', lines=FUEL)
    api('chef', 'forecast.set', **f, actualPax=70)
    api('chef', 'forecast.set', date=D2, **f, actualPax=None)
    got = {p['sku']: p for p in service.calibration_proposals(api.conn, api.params)}[BO]
    assert got['samples'] == 1 and got['observedRate'] == pytest.approx(8 / 70)


def test_don_cua_ngay_da_khoa_khong_mo_lai_duoc(api):
    api('chef', 'order.send', lines=FUEL)
    full_day(api)
    for x in FUEL:
        api('chef', 'receipt.set', sku=x['sku'], qty=0)
    api('chef', 'eod.lock')
    assert 'khóa sổ' in api.fails(409, 'chef', 'order.reopen', reason='sửa đơn cũ')['error']


def test_mo_khoa_phai_theo_thu_tu(api, monkeypatch):
    full_day(api)
    api('chef', 'eod.lock')
    at(monkeypatch, D2)
    full_day(api, day=D2, sold=2, count=9, first=False)
    api('chef', 'eod.lock', date=D2)
    assert D2 in api.fails(409, 'chef', 'eod.unlock', reason='sửa ngày đầu')['error']


def test_phai_khoa_ngay_truoc_truoc(api, monkeypatch):
    full_day(api)
    at(monkeypatch, D2)
    assert D1 in api.fails(409, 'chef', 'eod.lock', date=D2)['error']
    # Tồn đầu chưa chốt: vẫn nhận hàng và đếm được, nhưng chưa bán và chưa cho mượn được.
    api('ql1', 'receipt.set', date=D2, sku=RAU, qty=3)
    api('ql1', 'count.set', date=D2, sku=BO, qty=3)
    assert D1 in api.fails(409, 'ql1', 'consumption.set', date=D2, sku=BO, qty=1)['error']
    assert D1 in api.fails(409, 'ql2', 'ist.create', date=D2, lender='CN1', borrower='CN2', sku=BO, qty=1, urgency='red')['error']
    api('chef', 'eod.lock', reason='CN1 quên khóa sổ')
    api('ql1', 'consumption.set', date=D2, sku=BO, qty=1)


def test_dat_va_nhan_tach_rieng(api):
    api.fails(409, 'thit1', 'receipt.set', sku=BO, qty=5)
    api('ql1', 'order.send', lines=[{'sku': BO, 'packages': 3}, *FUEL])
    assert api.stock()['received'] is None and service.stock_until(api.conn, 'CN1', BO, D1) == 0
    api('thit1', 'receipt.set', sku=BO, qty=12.5)
    api('thit1', 'receipt.set', sku=BO, qty=12.5)
    assert service.stock_until(api.conn, 'CN1', BO, D1) == 12.5
    api.fails(409, 'ql1', 'order.line', sku=BO, packages=9)
    api.fails(409, 'ql1', 'order.reopen', reason='muốn đổi số')


def stocks(api):
    return [service.stock_until(api.conn, o, BO, D1) for o in ('CN2', 'CN1')]


@pytest.mark.parametrize('first, second', [('ql2', 'ql1'), ('ql1', 'ql2')])
def test_vay_muon_hai_ben_duyet_thi_hai_kho_doi_cung_luc(api, first, second):
    ist = dict(lender='CN2', borrower='CN1', sku=BO, qty=4, urgency='red', reason='hết hàng')
    api.fails(409, 'thit1', 'ist.create', **ist)
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    i = api('thit1', 'ist.create', **ist)['istId']
    for who in ('thit2', 'thit1'):
        api.fails(403, who, 'ist.approve', istId=i)
        api.fails(403, who, 'ist.reject', istId=i, reason='không được phép')
    assert api(first, 'ist.approve', istId=i)['completed'] is False
    api.fails(409, first, 'ist.approve', istId=i, side='lender' if first == 'ql1' else 'borrower')  # không ký thay bên kia
    assert stocks(api) == [10, 0]
    assert api(second, 'ist.approve', istId=i)['completed'] is True
    assert stocks(api) == [6, 4]
    for who in ('ql1', 'ql2', 'thit1', 'chef'):  # hàng đã đi, không ai hủy được
        assert 'phiếu ngược' in api.fails(409, who, 'ist.cancel', istId=i, reason='đổi ý không mượn')['error']
    api.fails(409, 'chef', 'ist.approve', istId=i, side='lender')
    api.fails(400, 'thit1', 'ist.receive', istId=i)
    # Trả hàng bằng phiếu ngược.
    back = api('ql1', 'ist.create', lender='CN1', borrower='CN2', sku=BO, qty=4, urgency='yellow')['istId']
    api('ql2', 'ist.approve', istId=back)
    assert stocks(api) == [10, 0]


def test_quan_ly_lap_phieu_la_ben_minh_da_duyet(api):
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    ist = dict(lender='CN2', borrower='CN1', sku=BO, qty=2, urgency='red')
    for who, other in (('ql1', 'ql2'), ('ql2', 'ql1')):
        i = api(who, 'ist.create', **ist)['istId']
        api.fails(409, who, 'ist.approve', istId=i)
        assert api(other, 'ist.approve', istId=i)['completed']
    i = api('chef', 'ist.create', **ist)['istId']  # quản lý chuỗi không thuộc bên nào nên phải duyệt từng bên
    api.fails(400, 'chef', 'ist.approve', istId=i)
    assert [api('chef', 'ist.approve', istId=i, side=s)['completed'] for s in ('borrower', 'lender')] == [False, True]
    assert stocks(api) == [4, 6]


def test_het_hang_sau_khi_ben_cho_muon_duyet_thi_khong_chuyen(api):
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    i = api('ql2', 'ist.create', lender='CN2', borrower='CN1', sku=BO, qty=8, urgency='red')['istId']
    api('chef', 'consumption.set', outletId='CN2', sku=BO, qty=5)
    assert 'chỉ còn 5' in api.fails(409, 'ql1', 'ist.approve', istId=i)['error']
    assert stocks(api) == [5, 0]
    assert api.conn.execute('SELECT status, borrower_approved_by FROM tbl_ist').fetchone()[:] == ('PENDING', None)


def test_hai_ben_bam_duyet_cung_luc(api, params):
    import threading
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=200)
    ids = [api('thit1', 'ist.create', lender='CN2', borrower='CN1', sku=BO, qty=1, urgency='red')['istId'] for _ in range(10)]
    errors, gate = [], threading.Barrier(2)

    def run(who):
        a = Api(database.connect(), params)
        for i in ids:
            gate.wait()
            try:
                a(who, 'ist.approve', istId=i)
            except Exception as e:
                errors.append(e)
        a.conn.close()
    ts = [threading.Thread(target=run, args=(w,)) for w in ('ql1', 'ql2')]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert not errors and stocks(api) == [190, 10]
    assert {r[0] for r in api.conn.execute('SELECT status FROM tbl_ist')} == {'COMPLETED'}


def test_bao_phieu_cho_duyet_dung_nguoi(api, params):
    def waiting(who, day=D1):
        station, outlet = USERS[who]
        return [w['id'] for w in service.get_state(api.conn, {'username': who, 'station': station, 'outlet': outlet}, params, day)['istWaiting']]
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    before = service.revision(api.conn)
    i = api('ql1', 'ist.create', lender='CN2', borrower='CN1', sku=BO, qty=2, urgency='red')['istId']
    assert service.revision(api.conn) > before
    assert [waiting(w) for w in ('ql1', 'ql2', 'chef', 'thit2')] == [[], [i], [i], []]
    assert waiting('ql2', D2) == [i]  # đang xem ngày khác vẫn thấy
    api('ql2', 'ist.approve', istId=i)
    assert waiting('ql2') == waiting('chef') == []


def test_tu_choi_phieu_va_khong_khoa_so_khi_con_phieu_cho(api):
    full_day(api, outlet='CN2')
    ist = dict(lender='CN2', borrower='CN1', sku=BO, qty=4, urgency='red')
    i = api('thit1', 'ist.create', **ist)['istId']
    assert 'chờ duyệt' in api.fails(409, 'ql2', 'eod.lock', outletId='CN2')['error']
    api('ql2', 'ist.reject', istId=i, reason='bên này cũng thiếu')
    api.fails(409, 'ql2', 'ist.approve', istId=i)
    api.fails(409, 'thit1', 'ist.cancel', istId=i, reason='không cần nữa')
    assert service.stock_until(api.conn, 'CN2', BO, D1) == 12
    api('ql2', 'eod.lock', outletId='CN2')


def test_duyet_kiem_lai_ton_luc_duyet(api):
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    ids = [api('thit1', 'ist.create', lender='CN2', borrower='CN1', sku=BO, qty=6, urgency='red')['istId'] for _ in range(2)]
    api('ql1', 'ist.approve', istId=ids[0])
    api('ql2', 'ist.approve', istId=ids[0])
    assert 'chỉ còn 4' in api.fails(409, 'ql2', 'ist.approve', istId=ids[1])['error']


def test_ngay_nghi_tet_khong_dat_hang_khong_nhan_khach(api):
    assert 'nghỉ' in api.fails(409, 'ql1', 'order.send', date='2027-02-06', lines=FUEL)['error']
    kw = dict(date='2027-02-06', bookedMorning=5, bookedAfternoon=None, groupPax=0, actualPax=None)
    assert 'nghỉ' in api.fails(409, 'ql1', 'forecast.set', **kw)['error']


def test_ngay_lam_viec_keo_toi_4h_sang(api, monkeypatch):
    full_day(api)
    at(monkeypatch, D2, '03:59')
    assert service.today() == D1
    api('ql1', 'count.set', sku=BO, qty=11)
    api('ql1', 'eod.lock')
    api('ql1', 'eod.unlock', reason='đếm lại cho đúng')
    at(monkeypatch, D2, '04:00')
    assert service.today() == D2
    for kind, kw in (('count.set', {'sku': BO, 'qty': 11}), ('eod.lock', {'reason': 'quên khóa sổ'})):
        assert 'quản lý toàn chuỗi' in api.fails(409, 'ql1', kind, **kw)['error']


PAX = dict(bookedMorning=20, bookedAfternoon=None, groupPax=0)
LOAN = dict(lender='CN2', borrower='CN1', sku=BO, qty=1, urgency='red')
REAL = [('receipt.set', {'sku': RAU, 'qty': 1}), ('receipt.set', {'sku': BO, 'qty': 1}), ('consumption.set', {'sku': BO, 'qty': 1}), ('count.set', {'sku': RAU, 'qty': 1}),
        ('opening.set', {'sku': RAU, 'qty': 1}), ('forecast.set', {**PAX, 'actualPax': 50}), ('eod.lock', {'reason': 'khóa trước'}), ('ist.create', LOAN)]
PLAN = [('forecast.set', {**PAX, 'actualPax': None}), ('override.set', {'sku': BO, 'p1': 1, 'p2': 1, 'formulaTotal': 3}), ('override.delete', {'sku': BO}),
        ('override.reset', {}), ('order.line', {'sku': BO, 'packages': 2})]


def rows_of(conn):
    return [[tuple(r) for r in conn.execute(f'SELECT * FROM {t}')] for t in ('tbl_stock_moves', 'tbl_receipts', 'tbl_consumption', 'tbl_eod_counts', 'tbl_eod_locks',
                                                                             'tbl_daily_forecast', 'tbl_ist', 'tbl_ck_order_lines', 'tbl_audit_log')]


def test_ngay_chua_toi_chi_nhap_duoc_ke_hoach(api):
    before = rows_of(api.conn)
    for who in ('chef', 'ql1'):
        for kind, kw in REAL:
            assert 'hôm nay' in api.fails(409, who, kind, date=D2, **kw)['error'], kind
    for kind in ('ck.fill', 'ck.discard', 'ck.receive'):
        api.fails(409, 'chef', kind, date=D2, sku=DUOI, qty=1)
    assert rows_of(api.conn) == before
    for kind, kw in PLAN:
        api('ql1', kind, date=D2, **kw)


def test_ngay_cu_chi_quan_ly_chuoi_nhap_bu(api, monkeypatch):
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    at(monkeypatch, D2)
    before = rows_of(api.conn)
    for kind, kw in REAL + PLAN:
        assert 'hôm nay' in api.fails(409, 'ql1', kind, **kw)['error'], kind
    for kind, kw in (('ist.create', LOAN), ('ck.fill', {}), ('ck.discard', {}), ('ck.receive', {'sku': DUOI, 'qty': 1})):
        assert 'hôm nay' in api.fails(409, 'chef', kind, **kw)['error'], kind  # vay mượn và kho Bếp Trung Tâm: không ai ghi lùi ngày
    assert rows_of(api.conn) == before
    full_day(api)
    api('chef', 'forecast.set', **PAX, actualPax=50)
    api.fails(400, 'chef', 'eod.lock')
    api('chef', 'eod.lock', reason='CN1 quên khóa sổ')
    log = api.conn.execute("SELECT * FROM tbl_audit_log WHERE action = 'eod.lock'").fetchone()
    assert log['reason'] == 'CN1 quên khóa sổ' and api.stock(D2)['opening'] == 11
    assert 'quản lý toàn chuỗi' in api.fails(409, 'ql1', 'eod.unlock', reason='đếm nhầm rồi')['error']
    api('chef', 'eod.unlock', reason='đếm nhầm rồi')


def test_khoa_lai_ngay_cu_khong_lam_kho_am(api, monkeypatch):
    """Lỗi cũ: tồn 5.7 kg, hôm sau cho mượn 5 kg, rồi khóa sổ hôm trước với số đếm 1 kg thì kho âm 4 kg."""
    full_day(api, count=6)
    api('ql1', 'eod.lock')
    at(monkeypatch, D2)
    api('ql2', 'ist.approve', istId=api('ql1', 'ist.create', date=D2, lender='CN1', borrower='CN2', sku=BO, qty=5, urgency='red')['istId'])
    api('chef', 'eod.unlock', reason='đếm nhầm thịt bò')
    api('chef', 'count.set', sku=BO, qty=1)
    assert f'âm 4 KG vào ngày {D2}' in api.fails(409, 'chef', 'eod.lock', reason='khóa lại')['error']
    assert api.stock(D2)['opening'] == 12  # khóa hỏng thì không ghi gì
    api('chef', 'count.set', sku=BO, qty=5)
    api('chef', 'eod.lock', reason='khóa lại')
    assert service.stock_until(api.conn, 'CN1', BO, D2) == 0


def test_mo_khoa_ngay_dem_du_khong_lam_kho_am(api, monkeypatch):
    full_day(api, opening=8, sold=8, count=3)  # sổ hết hàng nhưng đếm còn 3
    api('ql1', 'eod.lock')
    at(monkeypatch, D2)
    api('ql1', 'consumption.set', date=D2, sku=BO, qty=3)
    before = rows_of(api.conn)
    assert f'âm 3 KG vào ngày {D2}' in api.fails(409, 'chef', 'eod.unlock', reason='đếm nhầm thịt')['error']
    assert rows_of(api.conn) == before
    api('ql1', 'consumption.set', date=D2, sku=BO, qty=None)
    api('chef', 'eod.unlock', reason='đếm nhầm thịt')


def test_phieu_muon_qua_ngay_het_hieu_luc(api, params, monkeypatch):
    full_day(api, outlet='CN2')
    i = api('ql1', 'ist.create', **LOAN)['istId']
    at(monkeypatch, D2, '03:59')
    assert 'chờ duyệt' in api.fails(409, 'ql2', 'eod.lock', outletId='CN2')['error']
    at(monkeypatch, D2, '04:00')
    for kind, kw in (('ist.approve', {'side': 'lender'}), ('ist.reject', {'reason': 'không cho mượn'}), ('ist.cancel', {'reason': 'không cần nữa'})):
        assert 'hết hiệu lực' in api.fails(409, 'chef', kind, istId=i, **kw)['error']
    chef = {'username': 'chef', 'station': 'STATION_CHEF', 'outlet': 'ALL'}
    state = service.get_state(api.conn, chef, params, D1)
    assert state['istWaiting'] == [] and [x['status'] for x in state['ist']] == ['EXPIRED']
    api('chef', 'eod.lock', outletId='CN2', reason='CN2 quên khóa sổ')  # phiếu hết hiệu lực không chặn khóa bù
    assert api.stock(D2, outlet='CN2')['opening'] == 11


def test_xoa_so_nhan_nhap_nham(api):
    moves = lambda: sorted(tuple(r) for r in api.conn.execute('SELECT outlet_id, kind, qty FROM tbl_stock_moves WHERE item_sku = ?', (GU,)))
    api('chef', 'ck.receive', sku=GU, qty=50)
    before = moves()
    api('ql1', 'order.send', lines=[{'sku': GU, 'packages': 3}, *FUEL])
    api('thit1', 'receipt.set', sku=GU, qty=15)
    assert moves() == sorted(before + [('CN1', 'NHAP_CK', 15), ('CK', 'XUAT_CN', -15)])
    api.fails(409, 'ql1', 'order.reopen', reason='đặt nhầm số')
    api.fails(409, 'thit1', 'receipt.set', sku=GU, qty=None, baseVersion=0)
    api('thit1', 'receipt.set', sku=GU, qty=None, baseVersion=1)
    assert moves() == before and api.stock(sku=GU)['received'] is None and not api.stock(sku=GU)['hasOpening']
    api('ql1', 'order.reopen', reason='đặt nhầm số')  # xóa hết số nhận thì mở lại đơn được
    api('ql1', 'order.send', lines=[{'sku': GU, 'packages': 2}, *FUEL])
    api('thit1', 'receipt.set', sku=GU, qty=10)
    assert service.central_state(api.conn, D1, PARAMS)[GU]['stock'] == 40
    # Đã bán hàng vừa nhận thì không xóa được.
    api('thit1', 'consumption.set', sku=GU, qty=4)
    assert 'âm 4' in api.fails(409, 'thit1', 'receipt.set', sku=GU, qty=None)['error']
    assert api.stock(sku=GU)['received'] == 10
    # Mã chỉ đếm cũng xóa sạch, không để lại dòng 0.
    api('ql1', 'receipt.set', sku=RAU, qty=3)
    api('ql1', 'receipt.set', sku=RAU, qty=None)
    assert not api.conn.execute('SELECT 1 FROM tbl_stock_moves WHERE item_sku = ?', (RAU,)).fetchone()


TIMES = (('tbl_audit_log', 'at'), ('tbl_stock_moves', 'created_at'), ('tbl_daily_forecast', 'updated_at'), ('tbl_forecast_details', 'updated_at'),
         ('tbl_ck_order_lines', 'updated_at'), ('tbl_consumption', 'updated_at'), ('tbl_eod_counts', 'updated_at'))


def test_moi_gio_ghi_la_gio_viet_nam(tmp_path, params, monkeypatch):
    """CSDL cũ có giờ mặc định UTC trong cấu trúc bảng; mọi thao tác vẫn phải ghi giờ Việt Nam."""
    path = str(tmp_path / 'v3.db')
    monkeypatch.setattr(database, 'SCHEMA', database.SCHEMA.replace(database.NOW_SQL, 'CURRENT_TIMESTAMP'))
    database.init_db(path)
    c = database.connect(path)
    monkeypatch.setattr(service, 'clock', lambda: datetime(2026, 12, 1, 22, 30))
    a = Api(c, params)
    a('chef', 'forecast.set', bookedMorning=20)
    a('chef', 'override.set', sku=BO, p1=1, p2=1, formulaTotal=3)
    a('chef', 'order.line', sku=BO, packages=2)
    a('chef', 'order.line', sku=BO, packages=3)
    full_day(a)
    a('chef', 'consumption.set', sku=BO, qty=7)
    for table, col in TIMES:
        assert {r[0] for r in c.execute(f'SELECT {col} FROM {table}')} == {'2026-12-01 22:30:00'}, table
    c.close()


def test_dong_ho_theo_gio_viet_nam(monkeypatch):
    real = datetime.now(timezone(timedelta(hours=7))).replace(tzinfo=None)
    assert abs(service.clock() - real) < timedelta(seconds=5)
    monkeypatch.setenv('KBBQ_TODAY', '2026-12-31')
    assert service.today() == '2026-12-31'


def test_nang_cap_v3_doi_gio_cu_dung_mot_lan(tmp_path):
    path = str(tmp_path / 'v3.db')
    database.init_db(path)
    c = database.connect(path)
    c.execute("INSERT INTO tbl_audit_log (at, username, action) VALUES ('2026-12-31 20:15:09', 'a', 'x'), (NULL, 'a', 'y')")
    c.execute('PRAGMA user_version = 3')
    c.close()
    for _ in range(3):
        database.init_db(path)
    c = database.connect(path)
    assert [r[0] for r in c.execute('SELECT at FROM tbl_audit_log ORDER BY log_id')] == ['2027-01-01 03:15:09', None]
    c.close()


def test_may_chu_danh_gia_chenh_lech(api):
    """Ngưỡng 60,000 đ; ba chỉ bò 185,000 đ/kg nên 0.3 kg còn trong ngưỡng, 0.4 kg thì không. Hàng đếm chiếc không có ngưỡng."""
    def ok(sku, count, opening=20, sold=8):
        for kind, qty in (('opening', opening), ('consumption', sold), ('count', count)):
            api('chef', kind + '.set', sku=sku, qty=qty)
        return api.stock(sku=sku)['varianceOk']
    assert 'varianceOk' not in api.stock()
    assert [ok(BO, n) for n in (12, 11.7, 12.3, 11.6)] == [True, True, True, False]
    assert ok('DU-13', 11) is False


def test_may_chu_chan_don_thieu_than_hoac_con(api):
    for sku in ('NL-01', 'NL-02'):
        lines = [x for x in FUEL if x['sku'] != sku]
        assert 'không được để hết' in api.fails(409, 'ql1', 'order.send', date=MON, lines=lines)['error']
        assert 'không được để hết' in api.fails(409, 'ql1', 'order.send', date=MON, lines=lines + [{'sku': sku, 'packages': 1}])['error']
    assert api.conn.execute('SELECT COUNT(*) FROM tbl_ck_order_lines').fetchone()[0] == 0
    api('ql1', 'order.send', date=MON, lines=FUEL)


def test_khong_cho_muon_than_can_cho_minh(api):
    lend = dict(lender='CN2', borrower='CN1', sku='NL-01', urgency='red')
    api('chef', 'opening.set', outletId='CN2', sku='NL-01', qty=200)
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    error = api.fails(409, 'chef', 'ist.create', **lend, qty=200)['error']
    spare = float(error.split('tối đa ')[1].split()[0])
    assert 0 < spare < 200
    api.fails(409, 'chef', 'ist.create', **lend, qty=round(spare + 0.1, 1))
    api('ql2', 'ist.approve', istId=api('ql1', 'ist.create', **lend, qty=spare)['istId'])
    api.fails(409, 'chef', 'ist.create', **lend, qty=0.1)
    api('chef', 'ist.create', **{**lend, 'sku': BO}, qty=10)


def test_cho_muon_truoc_khi_gui_don_thi_don_phai_bu(api, monkeypatch):
    at(monkeypatch, MON)
    def least():
        error = api.fails(409, 'chef', 'order.send', date=MON, outletId='CN2', lines=[{'sku': 'NL-02', 'packages': 50}])['error']
        return int(error.split('ít nhất ')[1].split()[0])
    api('chef', 'opening.set', date=MON, outletId='CN2', sku='NL-01', qty=50)
    before = least()
    i = api('ql1', 'ist.create', date=MON, lender='CN2', borrower='CN1', sku='NL-01', qty=30, urgency='red')['istId']
    api('ql2', 'ist.approve', istId=i)
    assert least() == before + 3


def least(api, **kw):
    """Số thùng than tối thiểu mà máy chủ yêu cầu."""
    error = api.fails(409, 'chef', 'order.send', lines=[{'sku': 'NL-02', 'packages': 90}], **kw)['error']
    return int(error.split('ít nhất ')[1].split()[0])


def test_khach_dat_som_cho_ngay_toi_khong_lam_giam_than(api):
    before = least(api, date=MON)
    for d in range(8, 15):
        api('chef', 'forecast.set', date=f'2026-12-{d:02d}', bookedMorning=3, bookedAfternoon=None, groupPax=0, actualPax=None)
    assert least(api, date=MON) == before
    api('chef', 'forecast.set', date='2026-12-12', bookedMorning=3, bookedAfternoon=None, groupPax=60, actualPax=None, baseVersion=1)
    assert least(api, date=MON) > before


def test_sua_than_ve_0_khong_lam_giam_muc_bat_buoc(api):
    day = '2026-12-13'
    before = least(api, date=day)
    api('chef', 'override.set', date=day, sku='NL-01', p1=0, p2=0, formulaTotal=10)
    assert least(api, date=day) == before
    api('chef', 'override.set', date=day, sku='NL-01', p1=60, p2=0, formulaTotal=10)
    assert least(api, date=day) > before


def test_chua_khoa_ngay_truoc_thi_chua_gui_don_va_chua_cho_muon(api, monkeypatch):
    full_day(api, opening=200, sold=8, count=192)
    at(monkeypatch, D2)
    lend = dict(date=D2, lender='CN1', borrower='CN2', sku='NL-01', qty=1, urgency='red')
    assert service.outlet_state(api.conn, 'CN1', D2, PARAMS)['eod']['previousOpen'] == D1
    assert D1 in api.fails(409, 'chef', 'order.send', date=D2, lines=FUEL)['error']
    for sku in ('NL-01', BO):
        assert D1 in api.fails(409, 'chef', 'ist.create', **{**lend, 'sku': sku})['error']
    api('chef', 'eod.lock', reason='CN1 quên khóa sổ')
    assert service.outlet_state(api.conn, 'CN1', D2, PARAMS)['eod']['previousOpen'] is None
    api('chef', 'ist.create', **lend)
    api('chef', 'order.send', date=D2, lines=FUEL)


def test_huy_phieu_tra_lai_ton_va_giu_lich_su(api):
    api('chef', 'opening.set', outletId='CN2', sku=BO, qty=10)
    i = api('thit1', 'ist.create', lender='CN2', borrower='CN1', sku=BO, qty=4, urgency='yellow')['istId']
    api('ql2', 'ist.approve', istId=i)  # mới một bên duyệt thì còn rút được
    api('thit1', 'ist.cancel', istId=i, reason='không cần nữa')
    assert service.stock_until(api.conn, 'CN2', BO, D1) == 10
    assert api.conn.execute('SELECT status FROM tbl_ist').fetchone()[0] == 'CANCELLED'


def test_trang_thai_co_khach_dat_7_ngay_toi(api):
    for day, pax in (('2026-12-01', 1), ('2026-12-02', 2), ('2026-12-08', 8), ('2026-12-09', 9)):
        api('chef', 'forecast.set', date=day, bookedMorning=pax, bookedAfternoon=None, groupPax=0, actualPax=None)
    ahead = service.outlet_state(api.conn, 'CN1', D1, PARAMS)['ahead']
    assert {d: f['bookedMorning'] for d, f in ahead.items()} == {'2026-12-02': 2, '2026-12-08': 8}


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


def test_nang_cap_v2_giu_phieu_vay_muon(tmp_path):
    path = str(tmp_path / 'v2.db')
    database.init_db(path)
    c = database.connect(path)
    c.execute('DROP TABLE tbl_ist')
    c.execute("""CREATE TABLE tbl_ist (ist_id TEXT PRIMARY KEY, plan_date TEXT, lender_id TEXT, borrower_id TEXT, item_sku TEXT, qty REAL,
        urgency TEXT, reason TEXT, status TEXT CHECK (status IN ('IN_TRANSIT', 'COMPLETED', 'CANCELLED')),
        created_by TEXT, created_at TEXT, closed_by TEXT, closed_at TEXT)""")
    c.execute("INSERT INTO tbl_ist VALUES ('P1', ?, 'CN2', 'CN1', ?, 4, 'red', 'x', 'IN_TRANSIT', 'a', 'b', NULL, NULL)", (D1, BO))
    c.execute('PRAGMA user_version = 2')
    c.close()
    database.init_db(path)
    database.init_db(path)
    c = database.connect(path)
    r = c.execute('SELECT * FROM tbl_ist').fetchone()
    assert (r['ist_id'], r['qty'], r['status'], r['approved_by']) == ('P1', 4, 'COMPLETED', None)
    # Phiếu đang đi: bên mượn được cộng kho đúng một lần.
    assert [tuple(m) for m in c.execute('SELECT outlet_id, kind, qty FROM tbl_stock_moves')] == [('CN1', 'IST_NHAN', 4)]
    c.execute("UPDATE tbl_ist SET status = 'PENDING'")
    c.close()
    assert len(os.listdir(tmp_path / 'backups')) == 1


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
    assert json.loads(json.dumps(service.outlet_state(c, 'CN1', D1, PARAMS)))
    c.close()


# ---------- Hạn dùng theo lô ----------
GU = '35001491'      # lõi vai thịt lạnh: hạn 7 ngày
DUOI = '35002184'    # cuộn đùi heo, thịt đông ngoài 15 mã: hạn 90 ngày


def lots_of(api, day, outlet='CN1', sku=GU):
    return service.lot.day_lots(api.conn, outlet, day)[1].get(sku, {})


def move(api, day, outlet, sku, kind, qty, **kw):
    service.put_move(api.conn, day, outlet, sku, kind, qty, kw.pop('ref', ''), 'x', **kw)


def test_nhap_truoc_dung_truoc_va_han_dung(api):
    for day, qty in ((D1, 5), ('2026-12-03', 4)):
        move(api, day, 'CN1', GU, 'NHAP_CK', qty)
    move(api, '2026-12-04', 'CN1', GU, 'TIEU_THU', -3)
    assert lots_of(api, '2026-12-04') == {D1: 2, '2026-12-03': 4}
    s = lambda day: api.stock(day, sku=GU)
    # Nhập 01/12, hạn 7 ngày: dùng hết ngày 08/12, từ 09/12 là quá hạn.
    assert [x[3] for x in s('2026-12-06')['lots']] == [0, 0]
    assert s('2026-12-07')['lots'][0] == [D1, '2026-12-08', 2, 1] and s('2026-12-08')['expired'] == 0
    assert s('2026-12-09')['expired'] == 2 and [x[3] for x in s('2026-12-09')['lots']] == [2, 1]
    # Than không theo dõi hạn.
    move(api, D1, 'CN1', 'NL-01', 'NHAP_CK', 9)
    assert api.stock('2030-01-01', sku='NL-01')['expired'] == 0 and api.stock(D1, sku='NL-01')['lots'] == []


def test_khoa_so_ghi_moc_lo_va_mo_khoa_xoa_moc(api):
    marks = lambda: [tuple(r) for r in api.conn.execute('SELECT outlet_id, plan_date FROM tbl_lot_marks')]
    full_day(api)
    api('chef', 'eod.lock')
    assert marks() == [('CN1', D1)] and lots_of(api, D2) == {D1: 11}
    move(api, D2, 'CN1', GU, 'NHAP_CK', 5)
    assert marks() == [('CN1', D1)] and lots_of(api, D2) == {D1: 11, D2: 5}
    # Có mốc hay không thì kết quả như nhau.
    api.conn.execute('DELETE FROM tbl_lot_marks')
    assert lots_of(api, D2) == {D1: 11, D2: 5}
    service.lot.mark(api.conn, 'CN1', D1)
    api.conn.execute('DELETE FROM tbl_stock_moves WHERE plan_date = ?', (D2,))
    api('chef', 'eod.unlock', reason='đếm nhầm thịt')
    assert marks() == [] and lots_of(api, D1) == {D1: 12}


def test_hang_muon_giu_ngay_nhap_goc_va_khong_cho_muon_hang_qua_han(api, monkeypatch):
    day = '2026-12-09'
    at(monkeypatch, day)
    move(api, D1, 'CN1', GU, 'NHAP_CK', 3)
    move(api, '2026-12-05', 'CN1', GU, 'NHAP_CK', 4)
    move(api, day, 'CN1', GU, 'NHAP_CK', 5)
    for d in (D1, '2026-12-05'):
        api.conn.execute("INSERT INTO tbl_eod_locks VALUES (?, 'CN1', 'x', 'x')", (d,))
    loan = lambda qty: api('ql2', 'ist.create', date=day, lender='CN1', borrower='CN2', sku=GU, qty=qty, urgency='red', reason='thiếu')['istId']
    assert '3 đã quá hạn' in api.fails(409, 'ql2', 'ist.create', date=day, lender='CN1', borrower='CN2', sku=GU, qty=10, urgency='red')['error']
    api('ql1', 'ist.approve', istId=loan(6))
    assert lots_of(api, day, 'CN2') == {'2026-12-05': 4, day: 2}
    assert lots_of(api, day) == {D1: 3, day: 3}


# ---------- Kho Bếp Trung Tâm ----------
def test_bep_trung_tam_chua_nhap_ton_thi_khong_gioi_han(api):
    api('ql1', 'receipt.set', sku=DUOI, qty=500)
    assert api.conn.execute("SELECT COUNT(*) FROM tbl_stock_moves WHERE outlet_id = 'CK'").fetchone()[0] == 0
    assert not service.central_state(api.conn, D1, PARAMS)[DUOI]['tracked']


def test_muc_chuan_thit_mat_3_ngay_thit_dong_7_ngay(api):
    import math
    pax = lambda n: sum(service.fc.ahead_pax(service.shift_day(D1, i), service.booking_of(None), PARAMS, i > 0) for i in range(n)) * 4
    k = service.central_state(api.conn, D1, PARAMS)
    assert k[GU]['target'] == math.ceil(0.0179 * pax(3) * 1.2 / 5) * 5 and k[GU]['chilled']
    assert k[DUOI]['target'] == math.ceil(0.0051 * pax(7) * 1.5) and not k[DUOI]['chilled']
    assert '10009804' not in k and len(k) == 38  # kim chi không thuộc kho thịt


def test_chi_nhanh_nhan_bao_nhieu_bep_trung_tam_tru_bay_nhieu(api, monkeypatch):
    api('chef', 'ck.receive', sku=DUOI, qty=10)
    at(monkeypatch, '2026-12-03')
    api('chef', 'ck.receive', date='2026-12-03', sku=DUOI, qty=6)
    k = lambda: service.central_state(api.conn, '2026-12-03', PARAMS)[DUOI]
    api('ql1', 'receipt.set', date='2026-12-03', sku=DUOI, qty=12)
    assert (k()['stock'], k()['delivered']) == (4, 12)
    assert k()['deliveredTo'] == {'CN1': 12}
    assert 'sẽ âm' in api.fails(409, 'chef', 'ck.receive', date='2026-12-03', sku=DUOI, qty=0)['error']  # đã giao thì không rút số nhập được
    assert lots_of(api, '2026-12-03', sku=DUOI) == {D1: 10, '2026-12-03': 2}  # hạn tính từ ngày Bếp Trung Tâm nhập
    api('ql1', 'receipt.set', date='2026-12-03', sku=DUOI, qty=3, baseVersion=1)
    assert (k()['stock'], k()['delivered']) == (13, 3)
    assert 'chỉ còn 13' in api.fails(409, 'ql2', 'receipt.set', date='2026-12-03', outletId='CN2', sku=DUOI, qty=14)['error']
    assert (k()['stock'], k()['delivered']) == (13, 3)
    api('ql1', 'receipt.set', date='2026-12-03', sku=DUOI, qty=None, baseVersion=2)
    assert k()['stock'] == 16


def test_nhap_ton_sau_khi_chi_nhanh_da_nhan(api):
    api('ql1', 'receipt.set', sku=DUOI, qty=4)
    api.fails(409, 'chef', 'ck.receive', sku=DUOI, qty=3)
    api('chef', 'ck.receive', sku=DUOI, qty=10)
    assert service.central_state(api.conn, D1, PARAMS)[DUOI]['stock'] == 6


def test_don_khong_vuot_hang_bep_trung_tam(api):
    for o in ('CN1', 'CN2'):
        for sku in keys(api.conn):
            api('chef', 'opening.set', outletId=o, sku=sku, qty=20)
    api('chef', 'ck.receive', sku=GU, qty=25)
    order = lambda n: {'lines': FUEL + [{'sku': GU, 'packages': n}]}
    api('ql1', 'order.send', **order(3))
    k = service.central_state(api.conn, D1, PARAMS)[GU]
    assert (k['stock'], k['reserved'], k['free']) == (25, 15, 10)
    assert 'còn 2 túi' in api.fails(409, 'ql2', 'order.send', outletId='CN2', **order(3))['error']
    api('ql2', 'order.send', outletId='CN2', **order(2))
    api('ql1', 'receipt.set', sku=GU, qty=10)
    k = service.central_state(api.conn, D1, PARAMS)[GU]
    assert (k['stock'], k['reserved'], k['free']) == (15, 10, 5)


def test_nhap_bu_ve_muc_chuan_va_bo_hang_qua_han(api, monkeypatch):
    k = lambda day: service.central_state(api.conn, day, PARAMS)
    api('chef', 'ck.fill', date=D1)
    assert all(x['stock'] == x['target'] for x in k(D1).values())
    before = [tuple(r) for r in api.conn.execute('SELECT * FROM tbl_stock_moves')]
    assert api('chef', 'ck.fill', date=D1)['items'] == 0  # bấm lần nữa không nhập thêm
    assert [tuple(r) for r in api.conn.execute('SELECT * FROM tbl_stock_moves')] == before
    # Bỏ quên tới 09/12: thịt mát nhập 01/12 đã quá hạn, không giao được, không tính là đủ.
    day = '2026-12-09'
    at(monkeypatch, day)
    assert k(day)[GU]['free'] == 0 and k(day)[GU]['stock'] > 0 and k(day)[DUOI]['free'] > 0
    api.fails(409, 'ql1', 'receipt.set', date=day, sku='35001573', qty=1)
    old = k(day)[GU]['stock']
    api('chef', 'ck.fill', date=day)
    assert k(day)[GU]['free'] == k(day)[GU]['target']
    api('chef', 'ck.discard', date=day)
    assert (k(day)[GU]['stock'], k(day)[GU]['discarded']) == (k(day)[GU]['target'], old)
    api.fails(409, 'chef', 'ck.discard', date=day)


def test_quyen_sua_kho_bep_trung_tam(api, monkeypatch):
    for who in ('ql1', 'thit1'):
        for kind in ('ck.receive', 'ck.fill', 'ck.discard'):
            api.fails(403, who, kind, sku=DUOI, qty=1)
    api.fails(409, 'chef', 'ck.fill', date='2026-12-03')
    api.fails(400, 'chef', 'ck.receive', sku=RAU, qty=1)


def test_nang_cap_so_kho_giu_nguyen_du_lieu(tmp_path):
    path = str(tmp_path / 'ban6.db')
    database.init_db(path)
    c = database.connect(path)
    c.execute('DROP TABLE tbl_lot_marks')
    c.execute('DROP TABLE tbl_stock_moves')
    c.execute("CREATE TABLE tbl_stock_moves (move_id INTEGER PRIMARY KEY AUTOINCREMENT, plan_date TEXT NOT NULL, created_at TEXT, outlet_id TEXT NOT NULL, "
              "item_sku TEXT NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('TON_DAU', 'NHAP_CK')), qty REAL NOT NULL, ref TEXT NOT NULL DEFAULT '', created_by TEXT, "
              'UNIQUE (plan_date, outlet_id, item_sku, kind, ref))')
    c.execute('CREATE INDEX ix_moves ON tbl_stock_moves (outlet_id, item_sku, plan_date)')
    c.execute("INSERT INTO tbl_stock_moves VALUES (7, ?, '2026-12-01 08:00:00', 'CN1', ?, 'TON_DAU', 3, '', 'a')", (D1, GU))
    c.execute('PRAGMA user_version = 6')
    c.close()
    database.init_db(path)
    c = database.connect(path)
    assert [tuple(r) for r in c.execute('SELECT * FROM tbl_stock_moves')] == [(7, D1, '2026-12-01 08:00:00', 'CN1', GU, 'TON_DAU', 3, '', 'a', None)]
    assert c.execute("SELECT 1 FROM sqlite_master WHERE name = 'ix_moves'").fetchone() and not c.execute("SELECT 1 FROM sqlite_master WHERE name = 'tbl_stock_moves_v6'").fetchone()
    service.put_move(c, D1, 'CK', GU, 'NHAP_NCC', 1, '', 'x')
    c.close()
