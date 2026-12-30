# -*- coding: utf-8 -*-
"""Đọc bộ dữ liệu tháng 12/2026 (chỉ đọc, không ghi vào data/). Đây là dữ liệu MÔ PHỎNG."""
import os
import sys

import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DEC_DIR = os.path.join(BASE_DIR, 'data', 'december_2026')
RESULT_DIR = os.path.join(BASE_DIR, 'docs', 'results')
sys.path.insert(0, os.path.join(BASE_DIR, 'server'))
import forecast_core as fc  # noqa: E402

KEY = ['Date', 'Outlet_ID']


def csv(name):
    return pd.read_csv(os.path.join(DEC_DIR, name + '_T12_2026.csv'), encoding='utf-8-sig')


def traffic(params):
    d = csv('1_khach_dat_va_vang_lai')
    d['cls'] = [fc.classify_day(x, params) for x in d.Date]
    log = csv('7_log_cap_nhat_30phut')
    for slot, col in (('10:00', 'bk_morning'), ('15:00', 'bk_afternoon')):
        s = log[log.Time_Slot_30m == slot].set_index(KEY).Booked_Retail_Cum.rename(col)
        d = d.join(s, on=KEY)
    # Thịt rã đông lúc 15h dùng được từ khoảng 17h30, nên pha 1 phải đủ tới lúc đó.
    s = log[log.Time_Slot_30m == '17:30'].set_index(KEY).Meat_Consumed_Cum_kg.rename('meat_1730')
    d = d.join(s, on=KEY)
    d = d.join(log.groupby(KEY).Meat_Consumed_Cum_kg.max().rename('meat_day'), on=KEY)
    return d


def fit_forecast(d):
    """Hệ số dự báo từ các dòng lịch sử d (gọi với dữ liệu quá khứ khi backtest)."""
    import numpy as np
    out = {}
    for cls, g in d.groupby('cls'):
        ratio = g.Walk_In_Pax.sum() / g.Retail_Booked_Pax.sum()
        a, b = 0.0, ratio
        if len(g) >= 8 and g.Retail_Booked_Pax.std() > 0:
            b, a = np.polyfit(g.Retail_Booked_Pax, g.Walk_In_Pax, 1)
            if a < 0 or b < 0:
                a, b = 0.0, ratio
        no_show = g.No_Show_Pax.sum() / g.Total_Booked_Pax.sum()
        out[cls] = {'a': round(float(a), 3), 'b': round(float(b), 4), 'noShow': round(float(no_show), 4),
                    'meanWalkIn': round(float(g.Walk_In_Pax.mean()), 1),
                    'meanRetailTotal': round(float((g.Actual_Total_Pax - 0.98 * g.Group_Booked_Pax).mean()), 1),
                    'minBooked': int(g.Retail_Booked_Pax.min()), 'days': int(g.Date.nunique()), 'rows': len(g)}
    prog = {'morning': round(float(d.bk_morning.sum() / d.Retail_Booked_Pax.sum()), 3),
            'afternoon': round(float(d.bk_afternoon.sum() / d.Retail_Booked_Pax.sum()), 3), 'final': 1.0}
    return {'classes': out, 'groupShowRate': 0.98, 'bookingProgress': prog}
