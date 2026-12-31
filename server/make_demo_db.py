# -*- coding: utf-8 -*-
"""Tạo CSDL demo từ dữ liệu MÔ PHỎNG (data/december_2026 và data/bo_sung).

  python server/make_demo_db.py

Ghi ra data/kbbq_demo.db, không đụng tới data/kbbq_erp.db (chỉ đọc để chép tài khoản).
Mỗi ngày đi qua đúng các thao tác của app (đặt, nhận, vay mượn, bán, đếm, khóa sổ), nên số liệu tuân theo mọi
quy tắc của máy chủ. 01-30/12 đã khóa sổ; 31/12 mới có số khách lúc 9h để làm thử trọn một ngày.
"""
import csv
import math
import os
import random
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import database  # noqa: E402
import forecast_core as fc  # noqa: E402
import service  # noqa: E402
from errors import ApiError  # noqa: E402
from import_december import rows as december  # noqa: E402

EXTRA = os.path.join(database.DATA_DIR, 'bo_sung')
DEMO_DB = os.path.join(database.DATA_DIR, 'kbbq_demo.db')
TODAY = '2026-12-31'
BOT = {'username': 'mo_phong', 'name': 'Mô phỏng', 'station': 'STATION_CHEF', 'outlet': 'ALL'}


def extra(name):
    with open(os.path.join(EXTRA, name), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def suggested_packages(conn, it, outlet, day, params):
    """Số kiện máy đề xuất, theo cùng công thức với orderRow trong frontend/inventory.js."""
    item = {'sku': it['item_sku'], 'group': it['item_group'], 'rate': it['rate_per_pax'], 'isInt': bool(it['is_int'])}

    def demand_on(d):
        f = conn.execute('SELECT * FROM tbl_daily_forecast WHERE plan_date = ? AND outlet_id = ?', (d, outlet)).fetchone()
        return fc.item_demand(item, d, service.booking_of(f), params, ahead=d != day)
    plan = fc.supply_plan(item, day, demand_on(day), demand_on, params)
    ratio = params['stockPolicy']['mustStock'].get(it['item_sku'], 0)
    if not plan['delivers'] and not ratio:
        return 0
    digits = 0 if it['is_int'] else 1
    extra_qty = plan['peak'] * ratio if ratio else plan['horizon'] * params['stockPolicy']['weeklyExtra'].get(it['item_sku'], 0)
    reserve = fc.round_half_up(extra_qty, digits) if plan['delivers'] else 0
    have = service.stock_until(conn, outlet, it['item_sku'], day)
    have -= service.lot.expired_qty(service.lot.current(conn, outlet, it['item_sku'], day), service.lot.shelf_days(it, params), day)
    return math.ceil(max(0, fc.round_half_up(plan['horizon'] + reserve - have, digits)) / it['pkg_size'] - 1e-9)


def build(conn, params):
    real, service.DUMP_AFTER_LOCK = service.clock, False
    try:
        return _build(conn, params)
    finally:
        service.clock, service.DUMP_AFTER_LOCK = real, True


def set_clock(day, hour):
    service.clock = lambda: datetime.fromisoformat(f'{day} {hour}')


def _build(conn, params):
    rng, rng2 = random.Random(202612), random.Random(152)  # rng2 riêng, để số liệu 15 mã trọng yếu không đổi
    stats, seq = Counter(), iter(range(1, 10 ** 9))
    short = defaultdict(float)

    def op(kind, day, outlet=None, **kw):
        return service.run_op(conn, BOT, params, {'type': kind, 'opId': f'demo-{next(seq):08d}', 'date': day, 'outletId': outlet, **kw})

    traffic = {(r['Date'], r['Outlet_ID']): r for r in december('1_khach_dat_va_vang_lai')}
    booked = {(r['Date'], r['Outlet_ID'], r['Time_Slot_30m']): int(r['Booked_Retail_Cum']) for r in december('7_log_cap_nhat_30phut')}
    group_9h = {(r['Date'], r['Outlet_ID']): int(r['Group_9h']) for r in extra('khach_doan_9h_T12_2026.csv')}
    sold = {(r['Date'], r['Outlet_ID'], r['SKU']): float(r['POS_Sold'])
            for r in december('5_kiem_ke_cuoi_ca_eod') + extra('so_ban_5_ma_T12_2026.csv')}
    transfers = defaultdict(list)
    for r in december('4_vay_muon_noi_bo_ist'):
        transfers[r['Date']].append(r)
    items = conn.execute('SELECT * FROM tbl_items WHERE is_key = 1 ORDER BY sort_order').fetchall()
    by_sku = {i['item_sku']: i for i in items}
    outlets = service.BRANCHES
    must = params['stockPolicy']['mustStock']

    def qty(it, v):
        return fc.round_half_up(v, 0 if it['is_int'] else 1)

    def pax(day, o, stage):
        t, final = traffic[day, o], None
        final = int(t['Group_Booked_Pax'])
        first = group_9h.get((day, o), final)
        row = {'bookedMorning': booked[day, o, '10:00'], 'groupPax': first}  # file gốc chưa có mốc 9h
        if stage != 'morning':
            row.update(bookedAfternoon=booked[day, o, '15:00'], groupAfternoon=final if final != first else None)
        if stage == 'closed':
            row['actualPax'] = int(t['Actual_Total_Pax'])
        op('forecast.set', day, o, **row)

    # Mã chỉ đếm: nhập đủ dùng, lượng dùng = định mức x khách thực tế, dao động 10%.
    others = conn.execute('SELECT * FROM tbl_items WHERE is_key = 0 ORDER BY sort_order').fetchall()
    guests = {k: int(t['Actual_Total_Pax']) for k, t in traffic.items()}
    left = {}

    def round_other(it, v, up=False):
        if it['is_int']:
            return math.ceil(v - 1e-9) if up else math.floor(v + rng2.random())
        return round(v, 2)

    def enough(it, day, o):
        """Lượng cần có tới lần giao sau: hàng tuần 8 ngày, hàng ngày tới hết trưa mai."""
        weekly = it['item_group'] in params['schedule']['weeklyGroups']
        ahead = [guests.get((service.shift_day(day, n), o), 100) for n in range(8 if weekly else 2)]
        return it['rate_per_pax'] * (sum(ahead) if weekly else ahead[0] + 0.5 * ahead[1]) * 1.2

    def receive_others(day, o):
        for it in others:
            weekly = it['item_group'] in params['schedule']['weeklyGroups']
            if weekly and service.date.fromisoformat(day).weekday() != 0:
                continue
            more = round_other(it, max(0, enough(it, day, o) - left[o, it['item_sku']]), up=True)
            if more:
                op('receipt.set', day, o, sku=it['item_sku'], qty=more)
                left[o, it['item_sku']] += more

    def count_others(day, o):
        for it in others:
            k = o, it['item_sku']
            use = round_other(it, it['rate_per_pax'] * guests[day, o] * rng2.uniform(0.9, 1.1))
            left[k] = round(max(0, left[k] - use), 2)
            if rng2.random() < 0.002:
                left[k] += 1  # quên ghi một lần nhận hàng
            op('count.set', day, o, sku=it['item_sku'], qty=left[k])

    set_clock('2026-12-01', '08:00')
    for o in outlets:
        for it in others:
            left[o, it['item_sku']] = round_other(it, enough(it, '2026-12-01', o) or 5, up=True)
            op('opening.set', '2026-12-01', o, sku=it['item_sku'], qty=left[o, it['item_sku']])
    for r in extra('ton_dau_01_12_2026.csv'):
        op('opening.set', r['Date'], r['Outlet_ID'], sku=r['SKU'], qty=float(r['Opening_Qty']))

    for day in sorted({d for d, _ in traffic if d < TODAY}):
        set_clock(day, '06:00')
        op('ck.fill', day)
        set_clock(day, '10:30')
        for o in outlets:
            pax(day, o, 'morning')
            lines = [{'sku': i['item_sku'], 'packages': suggested_packages(conn, i, o, day, params)} for i in items]
            op('order.send', day, o, lines=lines)
            for ln in lines:
                it, n = by_sku[ln['sku']], ln['packages']
                stats['kien_dat'] += n
                if n and ln['sku'] not in must and rng.random() < 0.02:
                    n -= 1  # Bếp Trung Tâm giao thiếu một kiện
                    stats['dong_giao_thieu'] += 1
                op('receipt.set', day, o, sku=ln['sku'], qty=n * it['pkg_size'])
            receive_others(day, o)
            pax(day, o, 'afternoon')
        for t in transfers[day]:
            set_clock(day, t['Time'])
            try:
                res = op('ist.create', day, lender=t['Lender_Outlet'], borrower=t['Borrower_Outlet'], sku=t['SKU'], qty=float(t['Qty']),
                         urgency=t['Urgency'].lower(), reason=t['Reason'])
                for side in ('lender', 'borrower'):
                    op('ist.approve', day, istId=res['istId'], side=side)
                stats['phieu_vay_muon'] += 1
            except ApiError as e:
                stats['phieu_bi_tu_choi'] += 1
                print(f"  {t['IST_ID']} không lập được: {e.body['error']}")
        set_clock(day, '22:30')
        for o in outlets:
            for it in items:
                have = service.stock_until(conn, o, it['item_sku'], day)
                want = sold[day, o, it['item_sku']]
                real = qty(it, max(0, min(want, have)))
                if want > have + 0.05:
                    short[it['item_name']] += want - have
                    stats['luot_het_hang'] += 1
                op('consumption.set', day, o, sku=it['item_sku'], qty=real)
                # Lệch kiểm kê: phần lớn khớp, còn lại hụt hoặc dư nhẹ như dữ liệu gốc.
                roll, gap = rng.random(), 0
                if roll > 0.96:
                    gap = rng.choice([1, 2]) if it['is_int'] else rng.uniform(0.2, 0.5)
                elif roll > 0.90:
                    gap = -rng.choice([2, 3, 4]) if it['is_int'] else -rng.uniform(0.4, 0.9)
                elif roll > 0.72:
                    gap = -1 if it['is_int'] else rng.uniform(-0.3, 0.1)
                op('count.set', day, o, sku=it['item_sku'], qty=qty(it, max(0, have - real + gap)))
            count_others(day, o)
            op('eod.lock', day, o)
            pax(day, o, 'closed')
            stats['ngay_khoa_so'] += 1

    # Ngày đang làm: mới có số khách lúc 9h và một phiếu mượn chờ hai bên duyệt. Khách đặt cho tuần sau.
    set_clock(TODAY, '06:00')
    op('ck.fill', TODAY)
    set_clock(TODAY, '09:15')
    for o in outlets:
        pax(TODAY, o, 'morning')
    sku = max((i['item_sku'] for i in items if i['uom'] == 'KG' and i['item_sku'] not in must),
              key=lambda s: service.stock_until(conn, 'CN3', s, TODAY))
    lend = max(1, math.floor(service.stock_until(conn, 'CN3', sku, TODAY) / 4))
    op('ist.create', TODAY, lender='CN3', borrower='CN1', sku=sku, qty=lend, urgency='yellow', reason='Bù cho ca trưa 31/12, hàng Bếp Trung Tâm chiều mới về')
    for r in extra('khach_dat_T01_2027.csv'):
        op('forecast.set', r['Date'], r['Outlet_ID'], bookedMorning=int(r['Retail_Booked_So_Far']), groupPax=int(r['Group_Booked_Pax']))

    # Ghi nhãn mô phỏng; mã thao tác chỉ cần khi gửi lại qua mạng.
    conn.execute("UPDATE tbl_consumption SET source = 'mo_phong'")
    conn.execute('DELETE FROM tbl_ops')
    return stats, dict(short)


def copy_users(conn, source):
    """Chép tài khoản để đăng nhập bản demo bằng mật khẩu đang dùng."""
    if not os.path.exists(source):
        return 0
    src = sqlite3.connect(f'file:{source}?mode=ro'.replace('\\', '/'), uri=True)
    try:
        users = src.execute('SELECT username, display_name, station, outlet_id, pw_salt, pw_hash, pw_iterations, active FROM tbl_users').fetchall()
    finally:
        src.close()
    conn.executemany('INSERT OR REPLACE INTO tbl_users VALUES (?, ?, ?, ?, ?, ?, ?, ?)', users)
    return len(users)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    tmp = DEMO_DB + '.tmp'
    if os.path.exists(tmp):
        os.remove(tmp)
    database.init_db(tmp)
    # Hàng chục nghìn thao tác, mỗi thao tác một giao dịch: dựng trong bộ nhớ rồi mới chép ra file.
    disk, conn = database.connect(tmp), database.connect(':memory:')
    disk.backup(conn)
    stats, short = build(conn, fc.load_params())
    users = copy_users(conn, os.path.join(database.DATA_DIR, 'kbbq_erp.db'))
    conn.backup(disk)
    conn.close()
    disk.close()
    try:
        os.replace(tmp, DEMO_DB)
    except PermissionError:
        sys.exit('Bản demo đang được máy chủ mở. Tắt máy chủ demo rồi chạy lại.')
    for k, v in stats.items():
        print(f'{k}: {v}')
    print('Hết hàng theo mã:', {k: round(v, 1) for k, v in short.items()} or 'không có')
    print(f'{users} tài khoản. Đã ghi {DEMO_DB}')


if __name__ == '__main__':
    main()
