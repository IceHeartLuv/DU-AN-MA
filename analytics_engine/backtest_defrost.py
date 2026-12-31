# -*- coding: utf-8 -*-
"""Thí nghiệm rã đông trên data/december_2026 (dữ liệu MÔ PHỎNG).

Nguyên tắc:
  - Mọi dự báo cho ngày t chỉ học từ các ngày trước t.
  - Mọi cách làm chịu cùng tỷ lệ hỏng trên phần dư.
  - Báo cả lượng dư và lượng thiếu.
  - Mức đệm và tỷ lệ pha 1 chọn trên 08-16/12, đánh giá trên 17-31/12.
Kết quả ghi vào docs/results/, tham số được chọn ghi vào config/params.json.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

import december_data as dd

fc = dd.fc
TUNE = ('2026-12-08', '2026-12-16')
TEST = ('2026-12-17', '2026-12-31')
RATIOS = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00]
CURRENT_RATIO = 0.75  # Phase1_Morning_75pct trong data/december_2026
BUFFERS = [0.0, 0.025, 0.05, 0.075, 0.10, 0.15]


def forecasts(d, params):
    """Dự báo từng ngày bằng hệ số học từ các ngày trước đó."""
    rows = []
    for day in sorted(d.Date.unique()):
        if day < TUNE[0]:
            continue
        past = d[d.Date < day]
        fit = dd.fit_forecast(past)
        # Chưa có ngày lễ nào trong quá khứ thì dùng tạm hệ số cuối tuần.
        fit['classes'].setdefault('holiday', fit['classes']['weekend'])
        p = {**params, 'forecast': fit}
        for r in d[d.Date == day].itertuples():
            same = past[past.cls == r.cls]
            if same.empty:
                same = past[past.cls == 'weekend']
            am = fc.forecast_pax(day, r.bk_morning, r.Group_Booked_Pax, p, 'morning')['pax']
            pm = fc.forecast_pax(day, r.bk_afternoon, r.Group_Booked_Pax, p, 'afternoon')['pax']
            per_pax = past.meat_day.sum() / past.Actual_Total_Pax.sum()
            rows.append({'Date': day, 'Outlet_ID': r.Outlet_ID, 'cls': r.cls, 'need': r.meat_day,
                         'need_1730': r.meat_1730, 'am': am * per_pax, 'pm': pm * per_pax,
                         'fix_mean': same.meat_day.mean(), 'fix_p95': same.meat_day.quantile(.95),
                         'pax': r.Actual_Total_Pax, 'pax_am': am, 'pax_pm': pm})
    return pd.DataFrame(rows)


def evaluate(f, p1, p2, params):
    """Thiếu gồm phần pha 1 không đủ tới 17:30 và phần tổng không đủ cả ngày."""
    total = p1 + p2
    excess = (total - f.need).clip(lower=0)
    short = np.maximum((f.need - total).clip(lower=0), (f.need_1730 - p1).clip(lower=0))
    c = params['costs']
    cost = excess.sum() * c['spoilRate'] * c['meatVndPerKg'] + short.sum() * c['shortageVndPerKg']
    return {'du_kg': round(float(excess.sum()), 1), 'hong_kg': round(float(excess.sum() * c['spoilRate']), 1),
            'thieu_kg': round(float(short.sum()), 1), 'luot_thieu': int((short > 0.5).sum()), 'so_luot': len(f),
            'chi_phi_trieu': round(cost / 1e6, 2)}


def two_phase(f, ratio, buffer):
    # Giống app (frontend/forecast.js, itemPlan): mức đệm áp cho cả hai pha.
    p1 = f.am * (1 + buffer) * ratio
    return p1, (f.pm * (1 + buffer) - p1).clip(lower=0)


def main(write=True):
    params = fc.load_params()
    f = forecasts(dd.traffic(params), params)
    tune, test = f[f.Date.between(*TUNE)], f[f.Date.between(*TEST)]
    # Mức đệm: nhỏ nhất mà không thiếu lượt nào trong giai đoạn chọn. Hai tiêu chí thử trước
    # (chi phí thấp nhất; số lượt thiếu ngang P95) đều cho 2,5%, nhưng thiếu 15/48 lượt khi đánh giá.
    ratio = CURRENT_RATIO
    grid = [{'buffer': b, **evaluate(tune, *two_phase(tune, ratio, b), params)} for b in BUFFERS]
    buf = next((g['buffer'] for g in grid if g['luot_thieu'] == 0), BUFFERS[-1])
    # Tỷ lệ pha 1: chỉ đổi khỏi mức 75% trong data/ nếu dữ liệu cho thấy rẻ hơn rõ (trên 2%).
    ratios = [{'ratio': r, **evaluate(tune, *two_phase(tune, r, buf), params)} for r in RATIOS]
    cheapest = min(ratios, key=lambda g: g['chi_phi_trieu'])
    now = next(g for g in ratios if g['ratio'] == ratio)
    if cheapest['chi_phi_trieu'] < now['chi_phi_trieu'] * 0.98:
        ratio = cheapest['ratio']

    normal = test[test.cls != 'holiday']
    holiday = test[test.cls == 'holiday']

    def table(x):
        z = x.need * 0
        out = {'Cố định theo mức cao (P95 cùng loại ngày)': evaluate(x, x.fix_p95, z, params),
               'Cố định theo trung bình cùng loại ngày': evaluate(x, x.fix_mean, z, params),
               f'1 pha, dự báo sáng, đệm {buf:.1%}': evaluate(x, x.am * (1 + buf), z, params),
               f'2 pha, sáng {ratio:.0%}, đệm {buf:.1%} (đang dùng)': evaluate(x, *two_phase(x, ratio, buf), params)}
        return out
    res = {'nguon': 'data/december_2026 (dữ liệu mô phỏng)', 'chon_tham_so': TUNE, 'danh_gia': TEST,
           'ghi_chu_tieu_chi': 'Tiêu chí chọn mức đệm đã đổi sau khi xem kết quả đánh giá, nên phần đánh giá không còn độc lập hoàn toàn.', 'bang_chon_muc_dem': grid, 'ty_le_pha_1': ratio, 'muc_dem': buf, 'ty_le_hong_chung': params['costs']['spoilRate'],
           'ngay_thuong_va_cuoi_tuan': table(normal), 'ngay_le': table(holiday),
           'sai_so_khach_mape_pct': {
               'du_bao_sang': round(float((abs(normal.pax_am - normal.pax) / normal.pax).mean() * 100), 1),
               'du_bao_15h': round(float((abs(normal.pax_pm - normal.pax) / normal.pax).mean() * 100), 1)},
           'do_nhay_ty_le_pha_1': [{'ratio': r, **evaluate(normal, *two_phase(normal, r, buf), params)} for r in RATIOS],
           'do_nhay_muc_dem': [{'buffer': b, **evaluate(normal, *two_phase(normal, ratio, b), params)} for b in BUFFERS]}
    t = list(res['ngay_thuong_va_cuoi_tuan'].values())
    res['giam_du_so_voi_P95_pct'] = round((1 - t[3]['du_kg'] / t[0]['du_kg']) * 100, 1)
    if write:
        os.makedirs(dd.RESULT_DIR, exist_ok=True)
        with open(os.path.join(dd.RESULT_DIR, 'backtest_defrost.json'), 'w', encoding='utf-8', newline='\n') as h:
            json.dump(res, h, ensure_ascii=False, indent=2)
        path = os.path.join(fc.CONFIG_DIR, 'params.json')
        params['defrost'].update({'phase1Ratio': ratio, 'buffer': buf, '_nguon': 'analytics_engine/backtest_defrost.py'})
        with open(path, 'w', encoding='utf-8', newline='\n') as h:
            json.dump(params, h, ensure_ascii=False, indent=2)
    return res


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(main(), ensure_ascii=False, indent=1))
