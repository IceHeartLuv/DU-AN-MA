# -*- coding: utf-8 -*-
import http.client
import json
import uuid

import pytest

import chain_server


def call(port, method, path, body=None, cookie=None, headers=None):
    c = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
    h = {'Content-Type': 'application/json', **(headers or {})}
    if cookie:
        h['Cookie'] = cookie
    raw = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    c.request(method, path, raw, h)
    r = c.getresponse()
    data = r.read()
    c.close()
    try:
        data = json.loads(data)
    except ValueError:
        pass
    return r.status, data, r.headers


@pytest.fixture
def login(server):
    def go(name):
        s, _, h = call(server, 'POST', '/api/login', {'username': name, 'password': 'test-' + name})
        assert s == 200
        assert 'HttpOnly' in h['Set-Cookie'] and 'SameSite=Strict' in h['Set-Cookie']
        return h['Set-Cookie'].split(';')[0]
    return go


def op(**kw):
    return {'opId': str(uuid.uuid4()), 'date': '2026-12-01', 'outletId': 'CN1', 'type': 'count.set', 'sku': 'NVL-BO-01', 'qty': 3, **kw}


def test_chua_dang_nhap_khong_doc_ghi_duoc(server):
    assert call(server, 'GET', '/api/state?date=2026-12-01')[0] == 401
    assert call(server, 'GET', '/api/bootstrap')[0] == 401
    assert call(server, 'POST', '/api/op', op())[0] == 401


def test_ghi_va_doc_lai(server, login):
    k = login('thit1')
    assert call(server, 'POST', '/api/op', op(), k)[:2] == (200, {'ok': True, 'version': 1})
    s, d, h = call(server, 'GET', '/api/state?date=2026-12-01', cookie=k)
    assert d['outlets']['CN1']['stock']['NVL-BO-01']['count'] == 3 and list(d['outlets']) == ['CN1']
    assert 'Access-Control-Allow-Origin' not in h
    assert call(server, 'POST', '/api/logout', {}, k)[0] == 200
    assert call(server, 'GET', '/api/bootstrap', cookie=k)[0] == 401


@pytest.mark.parametrize('body, status', [(b'{hong', 400), (b'[1]', 400), (b'', 413), (b'{"type":"x"}', 400), (b'\xff\xfe', 400),
                                          (b'[' * 5000, 400), (b' ' * 300_000, 413)])
def test_json_hong(server, login, body, status):
    assert call(server, 'POST', '/api/op', body, login('chef'))[0] == status


def test_nhan_vien_quay_khong_nhan_gia_von(server, login):
    staff, manager = (call(server, 'GET', '/api/bootstrap', cookie=login(u))[1] for u in ('thit1', 'ql1'))
    assert not any('cost' in i for i in staff['catalog']) and not {'costs', 'menu'} & set(staff['params'])
    assert any(i['cost'] for i in manager['catalog']) and manager['params']['menu']['tickets']


def test_nhat_ky_chi_cho_quan_ly_dung_chi_nhanh(server, login):
    chef = login('chef')
    for o in ('CN1', 'CN2'):
        assert call(server, 'POST', '/api/op', op(outletId=o), chef)[0] == 200
    get = lambda who, day='2026-12-01': call(server, 'GET', f'/api/audit?date={day}', cookie=login(who))
    assert get('thit1')[0] == 403
    assert call(server, 'GET', '/api/audit?date=2026-12-01')[0] == 401
    assert get('chef', 'x')[0] == 400
    assert [r['outlet'] for r in get('chef')[1]['rows']] == ['CN2', 'CN1']
    rows = get('ql1')[1]['rows']
    assert [(r['outlet'], r['user'], r['action'], r['new']) for r in rows] == [('CN1', 'chef', 'count.set', 3)]
    assert get('ql1', '2026-12-02')[1]['rows'] == []
    plan = op(type='forecast.set', date='2026-12-05', bookedMorning=9)  # nhập hôm nay cho ngày 05: hiện ở cả hai ngày
    assert call(server, 'POST', '/api/op', plan, chef)[0] == 200
    assert len(get('ql1', '2026-12-05')[1]['rows']) == 1 and len(get('ql1')[1]['rows']) == 2


def test_so_phien_ban_doi_khi_co_nguoi_ghi(server, login):
    assert call(server, 'GET', '/api/version')[0] == 401
    k, rev = login('ql2'), lambda: call(server, 'GET', '/api/version', cookie=k)[1]['rev']
    first = rev()
    assert first == rev() == call(server, 'GET', '/api/state?date=2026-12-01', cookie=k)[1]['rev']
    assert call(server, 'POST', '/api/op', op(), login('chef'))[0] == 200
    assert rev() > first


def test_bao_khi_may_chu_chay_ban_cu(server, login, monkeypatch):
    k = login('chef')
    assert call(server, 'GET', '/api/bootstrap', cookie=k)[1]['stale'] is False
    monkeypatch.setattr(chain_server, 'STARTED_WITH', 'ban khac')
    assert call(server, 'GET', '/api/bootstrap', cookie=k)[1]['stale'] is True


def test_nan_trong_json(server, login):
    raw = json.dumps(op(qty=float('nan'))).encode()
    assert call(server, 'POST', '/api/op', raw, login('chef'))[0] == 400


def test_trang_khac_khong_dung_duoc_phien(server, login):
    assert call(server, 'POST', '/api/op', op(), login('chef'), {'Origin': 'http://evil.example'})[0] == 403


def test_sai_mat_khau_nhieu_lan_bi_khoa(server):
    for _ in range(5):
        assert call(server, 'POST', '/api/login', {'username': 'chef', 'password': 'sai'})[0] == 401
    assert call(server, 'POST', '/api/login', {'username': 'chef', 'password': 'test-chef'})[0] == 429


def test_khong_lay_duoc_file_ngoai_frontend(server):
    for p in ('/../data/kbbq_erp.db', '/..%2fserver/auth.py', '/%2e%2e/config/params.json'):
        assert call(server, 'GET', p)[0] == 404
    s, body, h = call(server, 'GET', '/1/')
    assert s == 200 and "default-src 'self'" in h['Content-Security-Policy']


def test_kieu_file_dung(server):
    for f, kind in (('ui.js', 'text/javascript'), ('styles.css', 'text/css'), ('', 'text/html')):
        assert call(server, 'GET', '/' + f)[2]['Content-Type'].startswith(kind)
