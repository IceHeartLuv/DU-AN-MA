# -*- coding: utf-8 -*-
"""Dự báo khách và lượng thịt cho một ngày, dùng chung công thức và tham số với app.

  python analytics_engine/kbbq_forecast_calculator.py 2026-12-15 --booked 45
  python analytics_engine/kbbq_forecast_calculator.py 2026-12-24 --booked 80 --group 30
"""
import argparse
import json
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(BASE_DIR, 'server'))
import forecast_core as fc  # noqa: E402

DAY_NAMES = {'weekday': 'ngày thường', 'weekend': 'cuối tuần (T7, CN)', 'holiday': 'ngày lễ'}


def chilled_share(params):
    """Tỷ trọng thịt gọi món (giữ lạnh, không rã) trong tổng định mức thịt của danh mục."""
    items = []
    for path, key in (('data/items_data.json', None), ('config/key_items.json', 'extraItems')):
        with open(os.path.join(BASE_DIR, path), encoding='utf-8') as f:
            data = json.load(f)
        items += data[key] if key else data
    d = params['defrost']
    meat = [i for i in items if i['group'] in d['meatGroups'] and i['uom'] == 'KG']
    return sum(i['rate_per_pax'] for i in meat if str(i['sku']) in d['chilledSkus']) / sum(i['rate_per_pax'] for i in meat)


def forecast_demand(date_str, booked=None, group=0, stage='final', params=None):
    params = params or fc.load_params()
    r = fc.forecast_pax(date_str, booked, group, params, stage)
    meat = r['pax'] * params['forecast']['meatPerPax']
    chilled = meat * chilled_share(params)
    defrost = (meat - chilled) * (1 + params['defrost']['buffer'])
    return {**r, 'meatKg': fc.round_half_up(meat, 1), 'chilledKg': fc.round_half_up(chilled, 1), 'defrost': fc.split_phases(defrost, defrost, False, params)}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('date')
    p.add_argument('--booked', type=int, help='khách đặt lẻ; bỏ trống nếu chưa có')
    p.add_argument('--group', type=int, default=0, help='khách đoàn')
    p.add_argument('--stage', choices=['morning', 'afternoon', 'final'], default='final', help='số đặt ghi lúc nào')
    a = p.parse_args()
    if (a.booked or 0) < 0 or a.group < 0:
        p.error('số khách không được âm')
    r = forecast_demand(a.date, a.booked, a.group, a.stage)
    print(f"{a.date}: {DAY_NAMES[r['dayClass']]}, Khu C {'mở' if r['zoneC'] else 'đóng'}, trần {r['maxPax']} khách")
    print(f"Dự báo {r['pax']} khách, {r['servedTables']} lượt bàn" + ('' if r['hasBooking'] else ' (chưa có booking)'))
    d = r['defrost']
    print(f"Thịt: nhu cầu {r['meatKg']} kg; buffet rã {d['p1']} kg lúc 9h + {d['p2']} kg lúc 15h = {d['total']} kg; "
          f"gọi món giữ lạnh {r['chilledKg']} kg")


if __name__ == '__main__':
    main()
