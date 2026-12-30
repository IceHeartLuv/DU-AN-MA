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
    cases = [[d, b, g, s] for d in (WEEKDAY, WEEKEND, HOLIDAY, '2026-12-06') for b in (None, 0, 1, 17, 37, 45, 50, 63, 120)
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
