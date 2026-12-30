# -*- coding: utf-8 -*-
"""Công thức dự báo khách và rã đông. Bản JavaScript tương ứng: frontend/forecast.js.

Hai bản phải cho cùng kết quả; tests/test_forecast.py đối chiếu chúng.
"""
import json
import math
import os
from datetime import date

CONFIG_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config'))


def load_params(path=None):
    with open(path or os.path.join(CONFIG_DIR, 'params.json'), encoding='utf-8') as f:
        return json.load(f)


def round_half_up(x, digits=0):
    """Làm tròn giống Math.round của JavaScript (Python round() làm tròn về số chẵn)."""
    m = 10 ** digits
    r = math.floor(x * m + 0.5 + 1e-9) / m
    return int(r) if digits == 0 else r


def classify_day(date_str, params):
    d = date.fromisoformat(date_str)
    if date_str[5:] in params['holidays']:
        return 'holiday'
    return 'weekend' if d.weekday() >= 5 else 'weekday'


def capacity(day_class, booked, group, params):
    c = params['capacity']
    zone_c = (day_class != 'weekday' or group >= c['openZoneC']['minGroup']
              or (booked or 0) >= c['openZoneC']['minBooked'])
    area = c['full'] if zone_c else c['base']
    key = 'weekdayLargeGroup' if day_class == 'weekday' and group >= c['largeGroupPax'] else day_class
    turn = c['turnRate'][key]
    max_tables = round_half_up(area['tables'] * turn)
    # Trần khách là trần nhỏ hơn trong hai trần ghế và bàn.
    max_pax = min(round_half_up(area['seats'] * turn), math.floor(c['paxPerTable'] * max_tables + 1e-9))
    return {'zoneC': zone_c, 'tables': area['tables'], 'seats': area['seats'], 'turn': turn,
            'maxTables': max_tables, 'maxPax': max_pax}


def expected_walk_in(booked, cls):
    """Khách vãng lai = a + b x khách đặt lẻ, học theo từng loại ngày.

    Dưới vùng đã học (booked < minBooked) thì chuyển dần về mức trung bình, vì ngày
    ít người đặt trước vẫn có khách vãng lai.
    """
    lo = cls['minBooked']
    if booked >= lo:
        return cls['a'] + cls['b'] * booked
    t = booked / lo
    return (1 - t) * cls['meanWalkIn'] + t * (cls['a'] + cls['b'] * lo)


def forecast_pax(date_str, booked, group, params, stage='final'):
    """booked=None: chưa có số đặt lẻ, dùng trung bình của cùng loại ngày.

    stage: số booked được ghi lúc nào ('morning', 'afternoon', 'final'); số ghi sớm
    được quy về số đặt cuối ngày theo tiến độ đặt bàn đã học.
    """
    fc = params['forecast']
    day_class = classify_day(date_str, params)
    cls = fc['classes'][day_class]
    group = group or 0
    final_booked = None if booked is None else booked / fc['bookingProgress'][stage]
    cap = capacity(day_class, final_booked, group, params)
    if final_booked is None:
        retail = cls['meanRetailTotal']
    else:
        retail = final_booked * (1 - cls['noShow']) + expected_walk_in(final_booked, cls)
    raw = retail + group * fc['groupShowRate']
    pax = min(round_half_up(raw), cap['maxPax'])
    served = min(math.ceil(pax / params['capacity']['paxPerTable'] - 1e-9), cap['maxTables'])
    return {'pax': pax, 'rawPax': raw, 'dayClass': day_class, 'servedTables': served,
            'hasBooking': booked is not None, 'capped': round_half_up(raw) > cap['maxPax'], **cap}


def alcohol_boost(day_class, group, params):
    b = params['alcohol']['boost']
    if day_class == 'holiday':
        return b['holiday']
    return b['largeGroup'] if (group or 0) >= b['largeGroupMin'] else b[day_class]


def split_phases(morning_need, latest_need, is_int, params):
    """Pha 1 chốt theo dự báo sáng; pha 2 = nhu cầu mới nhất - pha 1. Tổng luôn bằng hai pha cộng lại."""
    d = params['defrost']
    digits = 0 if is_int else 1
    p1 = round_half_up(morning_need * d['phase1Ratio'], digits)
    total = max(p1, round_half_up(latest_need, digits))
    return {'p1': p1, 'p2': round_half_up(total - p1, digits), 'total': total}
