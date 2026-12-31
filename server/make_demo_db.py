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
    return math.ceil(max(0, fc.round_half_up(plan['horizon'] + reserve - have, digits)) / it['pkg_size'] - 1e-9)


def build(conn, params):
    rng = random.Random(202612)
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

    for r in extra('ton_dau_01_12_2026.csv'):
        op('opening.set', r['Date'], r['Outlet_ID'], sku=r['SKU'], qty=float(r['Opening_Qty']))

    for day in sorted({d for d, _ in traffic if d < TODAY}):
        service.now = lambda d=day: f'{d} 10:30'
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
            pax(day, o, 'afternoon')
        for t in transfers[day]:
            service.now = lambda d=day, h=t['Time']: f'{d} {h}'
            try:
                res = op('ist.create', day, lender=t['Lender_Outlet'], borrower=t['Borrower_Outlet'], sku=t['SKU'], qty=float(t['Qty']),
                         urgency=t['Urgency'].lower(), reason=t['Reason'])
                op('ist.approve', day, istId=res['istId'])
                op('ist.receive', day, istId=res['istId'])
                stats['phieu_vay_muon'] += 1
            except ApiError as e:
                stats['phieu_bi_tu_choi'] += 1
                print(f"  {t['IST_ID']} không lập được: {e.body['error']}")
        service.now = lambda d=day: f'{d} 22:30'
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
            op('eod.lock', day, o)
            pax(day, o, 'closed')
            stats['ngay_khoa_so'] += 1

    # Ngày đang làm: mới có số khách lúc 9h và một phiếu mượn chờ CN3 duyệt. Khách đặt cho tuần sau.
    service.now = lambda: f'{TODAY} 09:15'
    for o in outlets:
        pax(TODAY, o, 'morning')
    sku = max((i['item_sku'] for i in items if i['uom'] == 'KG' and i['item_sku'] not in must),
              key=lambda s: service.stock_until(conn, 'CN3', s, TODAY))
    lend = max(1, math.floor(service.stock_until(conn, 'CN3', sku, TODAY) / 4))
    op('ist.create', TODAY, lender='CN3', borrower='CN1', sku=sku, qty=lend, urgency='yellow', reason='Bù cho ca trưa 31/12, hàng Bếp Trung Tâm chiều mới về')
    for r in extra('khach_dat_T01_2027.csv'):
        op('forecast.set', r['Date'], r['Outlet_ID'], bookedMorning=int(r['Retail_Booked_So_Far']), groupPax=int(r['Group_Booked_Pax']))

    # Ghi nhãn mô phỏng và đưa giờ ghi về đúng ngày; mã thao tác chỉ cần khi gửi lại qua mạng.
    conn.execute("UPDATE tbl_consumption SET source = 'mo_phong'")
    for table, col in (('tbl_audit_log', 'at'), ('tbl_stock_moves', 'created_at'), ('tbl_daily_forecast', 'updated_at'),
                       ('tbl_ck_order_lines', 'updated_at'), ('tbl_consumption', 'updated_at'), ('tbl_eod_counts', 'updated_at')):
        conn.execute(f"UPDATE {table} SET {col} = MIN(plan_date, ?) || ' 03:30:00'", (TODAY,))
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
    conn = database.connect(tmp)
    conn.execute('PRAGMA synchronous = OFF')
    stats, short = build(conn, fc.load_params())
    users = copy_users(conn, os.path.join(database.DATA_DIR, 'kbbq_erp.db'))
    conn.close()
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
