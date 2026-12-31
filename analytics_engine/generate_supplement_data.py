# -*- coding: utf-8 -*-
"""Sinh phần dữ liệu MÔ PHỎNG còn thiếu, ghi vào data/bo_sung/. Không sửa data/december_2026.

  python analytics_engine/generate_supplement_data.py

  so_ban_5_ma_T12_2026.csv     lượng bán 5 mã đặt hàng chưa có trong file gốc
  khach_doan_9h_T12_2026.csv   số khách đoàn biết lúc 9h, ở các đoàn báo thêm người trong ngày
  khach_dat_T01_2027.csv       khách đã đặt trước cho 01-07/01/2027
  ton_dau_01_12_2026.csv       tồn đầu 01/12 của đủ 15 mã
  so_ban_mau/*.csv             số bán 31/12 từng chi nhánh, để thử nút "Nhập số bán (CSV)"
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

import december_data as dd

fc = dd.fc
OUT = os.path.join(dd.BASE_DIR, 'data', 'bo_sung')
FIRST, LAST = '2026-12-01', '2026-12-31'
# Đoàn báo thêm người sau 9h: (ngày, chi nhánh) -> số người báo thêm.
LATE_GROUP = {('2026-12-10', 'CN2'): 15, ('2026-12-16', 'CN1'): 10, ('2026-12-22', 'CN4'): 15, ('2026-12-29', 'CN2'): 20}
# Phần khách đặt lẻ đã có khi còn cách ngày ăn 1..7 ngày (giả định, thấp hơn mức 35% lúc sáng cùng ngày).
AHEAD = [0.30, 0.25, 0.20, 0.16, 0.12, 0.09, 0.06]


def key_items():
    with open(os.path.join(dd.BASE_DIR, 'data', 'items_data.json'), encoding='utf-8') as f:
        items = json.load(f)
    with open(os.path.join(fc.CONFIG_DIR, 'key_items.json'), encoding='utf-8') as f:
        cfg = json.load(f)
    by_sku = {str(i['sku']): i for i in items + cfg['extraItems']}
    return [{**by_sku[k['sku']], **k} for k in cfg['keyItems']]


def save(df, *path):
    path = os.path.join(OUT, *path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False, encoding='utf-8-sig', lineterminator='\n')
    print(f'{os.path.relpath(path, dd.BASE_DIR)}: {len(df)} dòng')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rng = np.random.default_rng(202701)
    params = fc.load_params()
    traffic, eod = dd.csv('1_khach_dat_va_vang_lai'), dd.csv('5_kiem_ke_cuoi_ca_eod')
    items = key_items()
    counted = {'QUA', 'LON', 'CHAI', 'CỐC'}

    # 1. Bán = khách thực tế x định mức x hệ số rượu bia, dao động -5% đến +6% như dữ liệu gốc.
    rows = []
    for r in traffic.itertuples():
        for it in items:
            if it['sku'] in set(eod.SKU):
                continue
            is_int = it['uom'] in counted
            boost = fc.alcohol_boost(fc.classify_day(r.Date, params), r.Group_Booked_Pax, params) if it['sku'] in params['alcohol']['skus'] else 1
            qty = r.Actual_Total_Pax * it['rate_per_pax'] * boost * rng.uniform(0.95, 1.06)
            rows.append({'Date': r.Date, 'Outlet_ID': r.Outlet_ID, 'SKU': it['sku'], 'Item_Name': it['name'], 'UoM': it['uom'],
                         'POS_Sold': fc.round_half_up(qty, 0 if is_int else 1)})
    extra = pd.DataFrame(rows)
    save(extra, 'so_ban_5_ma_T12_2026.csv')

    # 2. Khách đoàn lúc 9h; số cuối cùng vẫn là số trong file gốc.
    final = traffic.set_index(dd.KEY).Group_Booked_Pax
    save(pd.DataFrame([{'Date': d, 'Outlet_ID': o, 'Group_9h': int(final[d, o]) - n, 'Group_15h': int(final[d, o])}
                       for (d, o), n in LATE_GROUP.items()]), 'khach_doan_9h_T12_2026.csv')

    # 3. Khách đặt trước cho tuần đầu tháng 1. Mức cuối ngày lấy theo trung bình cùng loại ngày của từng chi nhánh.
    traffic['cls'] = [fc.classify_day(x, params) for x in traffic.Date]
    usual = traffic.groupby(['cls', 'Outlet_ID']).Retail_Booked_Pax.mean()
    groups = {('2027-01-02', 'CN1'): 30, ('2027-01-06', 'CN3'): 45}
    rows = []
    for n, share in enumerate(AHEAD, 1):
        day = (pd.Timestamp(LAST) + pd.Timedelta(days=n)).strftime('%Y-%m-%d')
        for o in sorted(traffic.Outlet_ID.unique()):
            rows.append({'Date': day, 'Outlet_ID': o, 'Retail_Booked_So_Far': round(usual[fc.classify_day(day, params), o] * share * rng.uniform(0.85, 1.15)),
                         'Group_Booked_Pax': groups.get((day, o), 0)})
    save(pd.DataFrame(rows), 'khach_dat_T01_2027.csv')

    # 4. Tồn đầu: đủ tới hết ca trưa của ngày giao kế tiếp (hàng khô: Thứ Hai 07/12), làm tròn lên nguyên kiện.
    rows = []
    for o in sorted(traffic.Outlet_ID.unique()):
        for it in items:
            item = {'sku': it['sku'], 'group': it['group'], 'rate': it['rate_per_pax'], 'isInt': it['uom'] in counted}
            none = {'bookedMorning': None, 'bookedAfternoon': None, 'groupPax': 0, 'groupAfternoon': None}

            def demand(d):
                return fc.item_demand(item, d, none, params)
            plan = fc.supply_plan(item, FIRST, demand(FIRST), demand, params)
            # Hàng về hàng ngày chỉ cần đủ ca trưa; hàng khô cần cả kỳ và phần dự trữ.
            need = plan['lunch'] * 1.5 if plan['delivers'] else plan['horizon'] * 1.1 + plan['peak'] * params['stockPolicy']['mustStock'].get(it['sku'], 0)
            rows.append({'Date': FIRST, 'Outlet_ID': o, 'SKU': it['sku'], 'Item_Name': it['name'], 'UoM': it['uom'],
                         'Opening_Qty': math.ceil(need / it['pkgSize']) * it['pkgSize']})
    save(pd.DataFrame(rows), 'ton_dau_01_12_2026.csv')

    # 5. File số bán mẫu: đúng hai cột mà app đọc.
    sold = pd.concat([eod[['Date', 'Outlet_ID', 'SKU', 'POS_Sold']], extra[['Date', 'Outlet_ID', 'SKU', 'POS_Sold']]])
    for o, g in sold[sold.Date == LAST].groupby('Outlet_ID'):
        whole = g.POS_Sold.map(lambda v: f'{v:g}')
        save(pd.DataFrame({'SKU': g.SKU, 'Qty': whole}), 'so_ban_mau', f'so_ban_{o}_{LAST}.csv')


if __name__ == '__main__':
    main()
