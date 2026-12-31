# -*- coding: utf-8 -*-
"""Lô hàng theo ngày nhập và hạn dùng (nhập trước dùng trước).

Lô không được lưu riêng mà tính lại từ tbl_stock_moves, nên tổng các lô luôn bằng tồn kho. Dòng nào mang theo lô
có sẵn (hàng mượn, hàng Bếp Trung Tâm giao) thì cột lots giữ ngày nhập gốc: {"2026-12-01": 5}.
tbl_lot_marks là mốc đã tính sẵn để không phải đọc lại toàn bộ sổ từ đầu.
"""
import json
from datetime import date, timedelta

import forecast_core as fc

MIN = 0.0005
IN_ORDER = {'TON_DAU': 0, 'NHAP_CK': 0, 'NHAP_NCC': 0, 'IST_NHAN': 0, 'IST_XUAT': 1, 'XUAT_CN': 1, 'HUY': 1, 'TIEU_THU': 2, 'DIEU_CHINH': 3}


def shift(day, n):
    return (date.fromisoformat(day) + timedelta(days=n)).isoformat()


# ---------- Hạn dùng ----------
def is_fresh_meat(item, params):
    return item['item_sku'] in params['defrost']['chilledSkus'] or item['item_sku'] in params['centralKitchen']['freshSkus']


def shelf_days(item, params):
    """Số ngày dùng được kể từ ngày nhập; None: không theo dõi hạn."""
    s = params['shelfLife']
    if item['item_sku'] in s['skus']:
        return s['skus'][item['item_sku']]
    return s['chilledMeat'] if is_fresh_meat(item, params) else s['groups'].get(item['item_group'])


def is_expired(lot_day, shelf, day):
    return shelf is not None and shift(lot_day, shelf) < day


def good(lots, shelf, day):
    """Các lô còn dùng được trong ngày `day` (hạn dùng tính cả ngày cuối)."""
    return {d: q for d, q in lots.items() if not is_expired(d, shelf, day)}


def expired_qty(lots, shelf, day):
    return round(sum(q for d, q in lots.items() if is_expired(d, shelf, day)), 3)


def describe(lots, shelf, day, params):
    """[[ngày nhập, hạn dùng, lượng, 0 còn hạn | 1 sắp hết hạn | 2 quá hạn]], lô cũ trước."""
    if shelf is None:
        return []
    warn = max(1, fc.round_half_up(shelf * params['shelfLife']['warnShare']))
    out = []
    for d in sorted(lots):
        end = shift(d, shelf)
        out.append([d, end, lots[d], 2 if end < day else 1 if end <= shift(day, warn) else 0])
    return out


# ---------- Tính lô ----------
def take(lots, qty, wanted=None):
    """Lấy `qty` khỏi `lots`: đúng các lô `wanted` trước (nếu có), sau đó lô cũ nhất. Trả về phần đã lấy."""
    taken = {}
    for d, limit in [*sorted((wanted or {}).items()), *((d, qty) for d in sorted(lots))]:
        q = min(qty, limit, lots.get(d, 0))
        if q <= MIN:
            continue
        taken[d] = round(taken.get(d, 0) + q, 3)
        lots[d] = round(lots[d] - q, 3)
        qty -= q
        if lots[d] <= MIN:
            del lots[d]
    return taken


def _apply(lots, moves, day):
    """Cộng trừ các giao dịch trong một ngày của một mặt hàng: nhập, chuyển đi, dùng, rồi mới tới kiểm kê."""
    for kind, qty, own in sorted(moves, key=lambda m: IN_ORDER[m[0]]):
        if qty < 0:
            take(lots, -qty, own)
        elif qty > 0:
            # Đếm dư so với sổ: không biết nhập lúc nào, coi như thuộc lô mới nhất.
            for d, q in (own or {max(lots) if kind == 'DIEU_CHINH' and lots else day: qty}).items():
                lots[d] = round(lots.get(d, 0) + q, 3)


def _replay(conn, outlet, day, sku=None):
    """(lô đầu ngày `day`, giao dịch trong ngày theo mặt hàng)."""
    mark = conn.execute('SELECT plan_date, lots FROM tbl_lot_marks WHERE outlet_id = ? AND plan_date < ? ORDER BY plan_date DESC LIMIT 1',
                        (outlet, day)).fetchone()
    lots = json.loads(mark['lots']) if mark else {}
    if sku is not None:
        lots = {sku: lots.get(sku, {})}
    rows = conn.execute('SELECT plan_date, item_sku, kind, qty, lots FROM tbl_stock_moves WHERE outlet_id = ? AND plan_date > ? AND plan_date <= ? '
                        + ('AND item_sku = ? ' if sku is not None else '') + 'ORDER BY plan_date',
                        (outlet, mark['plan_date'] if mark else '', day, *([sku] if sku is not None else [])))
    days = {}
    for r in rows:
        days.setdefault(r['plan_date'], {}).setdefault(r['item_sku'], []).append((r['kind'], r['qty'], json.loads(r['lots']) if r['lots'] else None))
    today = days.pop(day, {})
    for d, items in days.items():
        for s, moves in items.items():
            _apply(lots.setdefault(s, {}), moves, d)
    return lots, today


def day_lots(conn, outlet, day, sku=None):
    """(lô đầu ngày, lô sau các giao dịch đã ghi trong ngày) theo mặt hàng."""
    lots, today = _replay(conn, outlet, day, sku)
    opening = {s: dict(v) for s, v in lots.items()}
    for s, moves in today.items():
        _apply(opening.setdefault(s, {}), [m for m in moves if m[0] == 'TON_DAU'], day)
        _apply(lots.setdefault(s, {}), moves, day)
    return opening, lots


def current(conn, outlet, sku, day):
    return day_lots(conn, outlet, day, sku)[1].get(sku, {})


def mark(conn, outlet, day):
    """Ghi mốc cuối ngày `day`. Mốc bị xóa khi có giao dịch từ ngày đó trở về trước thay đổi (forget)."""
    lots = {s: v for s, v in day_lots(conn, outlet, day)[1].items() if v}
    conn.execute('INSERT OR REPLACE INTO tbl_lot_marks VALUES (?, ?, ?)', (outlet, day, json.dumps(lots)))


def forget(conn, outlet, day):
    conn.execute('DELETE FROM tbl_lot_marks WHERE outlet_id = ? AND plan_date >= ?', (outlet, day))
