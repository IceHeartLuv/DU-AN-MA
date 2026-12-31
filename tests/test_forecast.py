# -*- coding: utf-8 -*-
import json
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'server'))
sys.path.insert(0, os.path.join(ROOT, 'analytics_engine'))
import forecast_core as fc  # noqa: E402

P = fc.load_params()
WEEKDAY, WEEKEND, HOLIDAY = '2026-12-02', '2026-12-05', '2026-12-24'


@pytest.mark.parametrize('day', [WEEKDAY, WEEKEND, HOLIDAY])
def test_khong_nhay_bac_khi_it_khach_dat(day):
    pax = [fc.forecast_pax(day, b, 0, P)['rawPax'] for b in range(0, 121)]
    steps = [b - a for a, b in zip(pax, pax[1:])]
    assert min(steps) > 0 and max(steps) < 4


def test_chua_co_booking_dung_trung_binh():
    r = fc.forecast_pax(WEEKDAY, None, 0, P)
    assert not r['hasBooking'] and r['pax'] == 81


def test_khong_vuot_tran_ghe_va_ban():
    for day in (WEEKDAY, WEEKEND, HOLIDAY):
        for b in (0, 45, 200, 1000):
            r = fc.forecast_pax(day, b, 100, P)
            assert r['pax'] <= r['seats'] * r['turn'] + 1
            assert r['pax'] <= 3.6 * r['maxTables']
            assert r['servedTables'] <= r['maxTables'] and r['servedTables'] * 3.6 >= r['pax'] - 1e-6


def test_hai_pha_cong_lai_bang_tong():
    for i in range(400):
        for is_int in (True, False):
            r = fc.split_phases(i * 0.37, i * 0.41, is_int, P)
            assert abs(r['p1'] + r['p2'] - r['total']) < 1e-9 and r['p2'] >= 0


def test_sai_so_tren_du_lieu_thang_12():
    """Bias cuối tuần cũ là +15%; hệ số mới phải dưới 2% trên chính bộ dữ liệu dùng để học."""
    import december_data as dd
    d = dd.traffic(P)
    d['f'] = [fc.forecast_pax(r.Date, r.Retail_Booked_Pax, r.Group_Booked_Pax, P)['pax'] for r in d.itertuples()]
    for _, g in d.groupby('cls'):
        assert abs(g.f.sum() / g.Actual_Total_Pax.sum() - 1) < 0.02


@pytest.mark.skipif(not shutil.which('node'), reason='cần Node.js')
def test_javascript_va_python_cho_cung_ket_qua():
    cases = [[d, b, g, s] for d in (WEEKDAY, WEEKEND, HOLIDAY, '2026-12-06', '2027-01-01', '2027-02-06') for b in (None, 0, 1, 17, 37, 45, 50, 63, 120)
             for g in (0, 15, 30, 55) for s in ('morning', 'afternoon', 'final')]
    js = ("const F=require('./frontend/forecast.js'),P=require('./config/params.json');"
          "const c=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "console.log(JSON.stringify(c.map(([d,b,g,s])=>{const r=F.forecastPax(d,b,g,P,s);"
          "return [r.pax,r.servedTables,r.dayClass,r.maxPax,F.alcoholBoost(r.dayClass,g,P),"
          "F.splitPhases(r.pax*.0632,r.pax*.07,false,P)]})))")
    out = subprocess.run(['node', '-e', js], input=json.dumps(cases), capture_output=True, text=True, cwd=ROOT, check=True)
    for (d, b, g, s), got in zip(cases, json.loads(out.stdout)):
        r = fc.forecast_pax(d, b, g, P, s)
        assert got == [r['pax'], r['servedTables'], r['dayClass'], r['maxPax'], fc.alcohol_boost(r['dayClass'], g, P),
                       fc.split_phases(r['pax'] * .0632, r['pax'] * .07, False, P)], (d, b, g, s)


@pytest.mark.skipif(not shutil.which('node'), reason='cần Node.js')
def test_nhu_cau_toi_lan_giao_sau_javascript_va_python_giong_nhau():
    items = [{'sku': 'NL-01', 'group': 'NHIÊN LIỆU & CHẤT ĐỐT', 'rate': 0.125, 'isInt': False},
             {'sku': 'NL-02', 'group': 'NHIÊN LIỆU & CHẤT ĐỐT', 'rate': 0.4167, 'isInt': True},
             {'sku': 'DU-13', 'group': 'ĐỒ UỐNG LON & CHAI', 'rate': 0.65, 'isInt': True},
             {'sku': 'X', 'group': 'THỊT BÒ SƠ CHẾ', 'rate': 0.0632, 'isInt': False}]
    days = [f'2026-12-{d:02d}' for d in range(20, 32)] + ['2027-01-03', '2027-01-04'] \
        + [f'2027-02-{d:02d}' for d in range(1, 16)] + [f'2028-01-{d:02d}' for d in range(23, 32)]
    cases = [[it, d, {'bookedMorning': b, 'bookedAfternoon': a, 'groupPax': g, 'groupAfternoon': h}] for it in items for d in days
             for b, a, g, h in ((None, None, 0, None), (20, None, 0, None), (20, 55, 45, None), (20, None, 10, 45), (60, 30, 45, 0))]
    js = ("const I=require('./frontend/inventory.js'),P=require('./config/params.json');"
          "const c=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(c.map(([i,d,b])=>{"
          "const q=x=>I.kitchenRow(i,x===d?I.outletForecast(x,b,P):I.aheadForecast(x,b,P),null,P).demand,p=I.supplyPlan(i,d,q(d),q,P);"
          "return [p.delivers,p.next,p.peak,p.lunch,p.horizon]})))")
    out = subprocess.run(['node', '-e', js], input=json.dumps(cases), capture_output=True, text=True, cwd=ROOT, check=True)
    for (it, d, b), got in zip(cases, json.loads(out.stdout)):
        def q(x):
            return fc.item_demand(it, x, b, P, ahead=x != d)
        p = fc.supply_plan(it, d, q(d), q, P)
        assert got == [p['delivers'], p['next'], p['peak'], p['lunch'], p['horizon']], (it['sku'], d, b)


@pytest.mark.skipif(not shutil.which('node'), reason='cần Node.js')
def test_nhu_cau_khi_bep_sua_tay_javascript_va_python_giong_nhau():
    items = [{'sku': '35001491', 'group': 'THỊT BÒ SƠ CHẾ', 'rate': 0.0179, 'isInt': False},
             {'sku': 'NL-01', 'group': 'NHIÊN LIỆU & CHẤT ĐỐT', 'rate': 0.125, 'isInt': False},
             {'sku': 'NL-02', 'group': 'NHIÊN LIỆU & CHẤT ĐỐT', 'rate': 0.4167, 'isInt': True}]
    cases = [[it, d, {'bookedMorning': b, 'bookedAfternoon': a, 'groupPax': 0, 'groupAfternoon': h}, q] for it in items
             for d in (WEEKDAY, WEEKEND, HOLIDAY) for b, a, h in ((None, None, None), (60, 30, None), (10, 50, 40)) for q in (0, 5, 20, 90)]
    js = ("const I=require('./frontend/inventory.js'),P=require('./config/params.json');"
          "const c=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(c.map(([i,d,b,q])=>"
          "I.orderDemand(i,I.kitchenRow(i,I.outletForecast(d,b,P),{p1:q,p2:0},P),P))))")
    out = subprocess.run(['node', '-e', js], input=json.dumps(cases), capture_output=True, text=True, cwd=ROOT, check=True)
    for (it, d, b, q), got in zip(cases, json.loads(out.stdout)):
        plan = fc.item_plan(it, d, b, P)
        edited = fc.edited_demand(plan, q, it['isInt'])
        assert got == (max(plan['demand'], edited) if it['sku'] in P['stockPolicy']['mustStock'] else edited), (it['sku'], d, b, q)


def test_tet_duong_gap_doi_ngay_thuong_tet_am_nghi():
    normal, newyear = (fc.forecast_pax(d, None, 0, P, 'final')['rawPax'] for d in ('2027-01-05', '2027-01-01'))
    assert newyear == pytest.approx(2 * normal, abs=0.2)
    normal, newyear = (fc.forecast_pax(d, b, 0, P, 'final')['rawPax'] for d, b in (('2027-01-05', 30), ('2027-01-01', 60)))
    assert newyear == pytest.approx(2 * normal, abs=0.2)
    assert [fc.forecast_pax(d, None, 0, P, 'final')['pax'] > 0 for d in ('2027-02-04', '2027-02-05', '2027-02-09', '2027-02-10')] == [True, False, False, True]


def test_giao_hang_tranh_ngay_nghi():
    beer = {'sku': 'DU-13', 'group': 'ĐỒ UỐNG LON & CHAI', 'rate': 0.65, 'isInt': True}
    meat = {'sku': 'X', 'group': 'THỊT BÒ SƠ CHẾ', 'rate': 0.0632, 'isInt': False}

    def plan(it, d):
        return fc.supply_plan(it, d, 10, lambda x: fc.item_demand(it, x, dict.fromkeys(('bookedMorning', 'bookedAfternoon', 'groupPax', 'groupAfternoon')), P, ahead=True), P)
    # Thứ Hai 08/02/2027 nghỉ Tết: hàng tuần dời sang Thứ Tư 10/02, sau đó về lại Thứ Hai.
    assert plan(beer, '2027-02-01')['next'] == '2027-02-10' and not plan(beer, '2027-02-08')['delivers']
    assert plan(beer, '2027-02-10')['delivers'] and plan(beer, '2027-02-10')['next'] == '2027-02-15'
    assert plan(meat, '2027-02-04')['next'] == '2027-02-10'
