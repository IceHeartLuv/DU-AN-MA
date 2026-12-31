# -*- coding: utf-8 -*-
"""Công thức dự báo khách và rã đông. Bản JavaScript tương ứng: frontend/forecast.js.

Hai bản phải cho cùng kết quả; tests/test_forecast.py đối chiếu chúng.
"""
import json
import math
import os
from datetime import date, timedelta

CONFIG_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config'))


def load_params(path=None):
    with open(path or os.path.join(CONFIG_DIR, 'params.json'), encoding='utf-8') as f:
        return json.load(f)


def round_half_up(x, digits=0):
    """Làm tròn giống Math.round của JavaScript (Python round() làm tròn về số chẵn)."""
    m = 10 ** digits
    r = math.floor(x * m + 0.5 + 1e-9) / m
    return int(r) if digits == 0 else r


def is_closed(date_str, params):
    return any(c['from'] <= date_str <= c['to'] for c in params['closures'])


def classify_day(date_str, params):
    if is_closed(date_str, params):
        return 'closed'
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
    if day_class == 'closed':
        return {'pax': 0, 'rawPax': 0, 'dayClass': day_class, 'servedTables': 0, 'hasBooking': booked is not None, 'capped': False,
                'zoneC': False, 'tables': 0, 'seats': 0, 'turn': 0, 'maxTables': 0, 'maxPax': 0}
    # Ngày có hệ số riêng: cả khách đặt lẫn khách vãng lai bằng `times` lần ngày thường.
    times = params['holidayMultiple'].get(date_str[5:])
    cls = fc['classes']['weekday' if times else day_class]
    times = times or 1
    group = group or 0
    final_booked = None if booked is None else booked / fc['bookingProgress'][stage]
    cap = capacity(day_class, final_booked, group, params)
    if final_booked is None:
        retail = times * cls['meanRetailTotal']
    else:
        retail = final_booked * (1 - cls['noShow']) + times * expected_walk_in(final_booked / times, cls)
    raw = retail + group * fc['groupShowRate']
    pax = min(round_half_up(raw), cap['maxPax'])
    served = min(math.ceil(pax / params['capacity']['paxPerTable'] - 1e-9), cap['maxTables'])
    return {'pax': pax, 'rawPax': raw, 'dayClass': day_class, 'servedTables': served,
            'hasBooking': booked is not None, 'capped': round_half_up(raw) > cap['maxPax'], **cap}


def alcohol_boost(day_class, group, params):
    b = params['alcohol']['boost']
    if day_class == 'holiday':
        return b['holiday']
    return b['largeGroup'] if (group or 0) >= b['largeGroupMin'] else b.get(day_class, 1)


def item_plan(item, day, booking, params):
    """Nhu cầu cả ngày và tổng hai pha rã đông. item: group, sku, rate, isInt. Khớp với outletForecast + itemPlan bên JavaScript."""
    group = booking['groupPax'] if booking.get('groupAfternoon') is None else booking['groupAfternoon']
    morning = forecast_pax(day, booking['bookedMorning'], booking['groupPax'], params, 'morning')
    if booking['bookedAfternoon'] is None:
        latest = forecast_pax(day, booking['bookedMorning'], group, params, 'morning')
    else:
        latest = forecast_pax(day, booking['bookedAfternoon'], group, params, 'afternoon')

    def rate_for(g):
        return item['rate'] * (alcohol_boost(latest['dayClass'], g, params) if item['sku'] in params['alcohol']['skus'] else 1)
    d = params['defrost']
    if item['sku'] in d['chilledSkus']:  # thịt gọi món giữ lạnh: không rã, không đệm
        demand = round_half_up(latest['pax'] * rate_for(group), 0 if item['isInt'] else 1)
        return {'demand': demand, 'total': demand, 'buffer': 1}
    buffer = 1 + d['buffer'] if item['group'] in d['meatGroups'] and not item['isInt'] else 1
    phases = split_phases(morning['pax'] * rate_for(booking['groupPax']) * buffer, latest['pax'] * rate_for(group) * buffer, item['isInt'], params)
    return {'demand': round_half_up(latest['pax'] * rate_for(group), 0 if item['isInt'] else 1), 'total': phases['total'], 'buffer': buffer}


def item_demand(item, day, booking, params, ahead=False):
    """ahead: ngày chưa tới, số đặt mới có một phần nên không để thấp hơn trung bình cùng loại ngày (aheadForecast)."""
    demand = item_plan(item, day, booking, params)['demand']
    if ahead:
        demand = max(demand, item_plan(item, day, {**booking, 'bookedMorning': None, 'bookedAfternoon': None}, params)['demand'])
    return demand


def ahead_pax(day, booking, params, ahead=False):
    """Số khách dùng để tính nhu cầu; ahead như trong item_demand."""
    group = booking['groupPax'] if booking.get('groupAfternoon') is None else booking['groupAfternoon']
    stage, booked = ('morning', booking['bookedMorning']) if booking['bookedAfternoon'] is None else ('afternoon', booking['bookedAfternoon'])
    pax = forecast_pax(day, booked, group, params, stage)['pax']
    return max(pax, forecast_pax(day, None, group, params, 'morning')['pax']) if ahead else pax


def edited_demand(plan, total, is_int):
    """Nhu cầu khi bếp sửa tổng rã đông thành `total`. Khớp với kitchenRow bên JavaScript."""
    if total >= plan['total']:
        need = plan['demand'] + (total - plan['total']) / plan['buffer']
    else:
        need = min(plan['demand'], total / plan['buffer'])
    return round_half_up(need, 0 if is_int else 1)


def supply_plan(item, day, today, demand_on, params):
    """Nhu cầu từ hôm nay tới hết ca trưa của ngày giao kế tiếp. Bản JavaScript: supplyPlan trong frontend/inventory.js."""
    sc = params['schedule']
    weekly = item['group'] in sc['weeklyGroups']

    def shift(d, n):
        return (date.fromisoformat(d) + timedelta(days=n)).isoformat()

    def delivery_day(d):
        """Ngày nghỉ không giao. Hàng tuần trúng ngày nghỉ thì giao vào ngày mở cửa đầu tiên sau đó."""
        if is_closed(d, params):
            return False
        while weekly and date.fromisoformat(d).isoweekday() % 7 != sc['weeklyWeekday']:
            d = shift(d, -1)
            if not is_closed(d, params):
                return False
        return True
    digits = 0 if item['isInt'] else 1
    nxt, horizon, peak = shift(day, 1), today, today
    while not delivery_day(nxt):
        q = demand_on(nxt)
        horizon += q
        peak = max(peak, q)
        nxt = shift(nxt, 1)
    return {'delivers': delivery_day(day), 'next': nxt, 'peak': peak,
            'lunch': round_half_up(today * sc['lunchShare'], digits),
            'horizon': round_half_up(horizon + demand_on(nxt) * sc['lunchShare'], digits)}


def split_phases(morning_need, latest_need, is_int, params):
    """Pha 1 chốt theo dự báo sáng; pha 2 = nhu cầu mới nhất - pha 1. Tổng luôn bằng hai pha cộng lại."""
    d = params['defrost']
    digits = 0 if is_int else 1
    p1 = round_half_up(morning_need * d['phase1Ratio'], digits)
    total = max(p1, round_half_up(latest_need, digits))
    return {'p1': p1, 'p2': round_half_up(total - p1, digits), 'total': total}
