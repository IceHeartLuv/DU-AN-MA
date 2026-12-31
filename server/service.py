# -*- coding: utf-8 -*-
"""Nghiệp vụ: mỗi thao tác ghi là một 'op' có mã duy nhất, chạy trọn trong một giao dịch CSDL."""
import json
import math
import os
import re
import time
import traceback
from datetime import date, datetime, timedelta, timezone

import forecast_core as fc
import lots as lot
from auth import Access
from database import dump, transaction
from errors import ApiError

BRANCHES = ('CN1', 'CN2', 'CN3', 'CN4')
MAX_QTY = 100_000
EPS = 1e-6
DUMP_AFTER_LOCK = True  # tắt khi dựng bản demo
VN = timezone(timedelta(hours=7))
DAY_ENDS = 4  # ngày làm việc kéo tới 4h sáng, để quán đếm hàng quá nửa đêm vẫn khóa sổ được


# ---------- Giờ ----------
def clock():
    """Giờ Việt Nam. KBBQ_TODAY cố định ngày, chỉ dùng cho bản demo."""
    t = datetime.now(VN).replace(tzinfo=None)
    fixed = os.environ.get('KBBQ_TODAY')
    return datetime.combine(date.fromisoformat(fixed) + timedelta(days=t.hour < DAY_ENDS), t.time()) if fixed else t


def now():
    return clock().strftime('%Y-%m-%d %H:%M')


def stamp():
    return clock().strftime('%Y-%m-%d %H:%M:%S')


def today():
    """Ngày làm việc: trước 4h sáng vẫn tính là ngày hôm trước."""
    return (clock() - timedelta(hours=DAY_ENDS)).date().isoformat()


# ---------- Kiểm tra dữ liệu vào ----------
def clean_date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ApiError(400, 'Ngày không hợp lệ (cần dạng YYYY-MM-DD).')
    try:
        d = date.fromisoformat(value)
    except ValueError:
        raise ApiError(400, 'Ngày không tồn tại.')
    if not 2020 <= d.year <= 2100:
        raise ApiError(400, 'Năm nằm ngoài khoảng cho phép.')
    return value


def clean_branch(value):
    if value not in BRANCHES:
        raise ApiError(400, 'Chi nhánh không hợp lệ.')
    return value


def clean_number(value, name, integer=False, maximum=MAX_QTY):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ApiError(400, f'{name} phải là số.')
    if value < 0 or value > maximum:
        raise ApiError(400, f'{name} phải từ 0 đến {maximum:,}.')
    if integer:
        if value != int(value):
            raise ApiError(400, f'{name} phải là số nguyên.')
        return int(value)
    return round(float(value), 3)


def clean_text(value, name, maximum=300, minimum=0):
    if value is None:
        value = ''
    if not isinstance(value, str):
        raise ApiError(400, f'{name} phải là chữ.')
    value = value.strip()
    if not minimum <= len(value) <= maximum:
        raise ApiError(400, f'{name} phải dài từ {minimum} đến {maximum} ký tự.')
    return value


def get_item(conn, sku, key_only=False):
    row = conn.execute('SELECT * FROM tbl_items WHERE item_sku = ?', (sku,)).fetchone() if isinstance(sku, str) else None
    if not row or (key_only and not row['is_key']):
        raise ApiError(400, 'Mã hàng không có trong danh mục.')
    return row


# ---------- Tồn kho ----------
def stock_until(conn, outlet, sku, day, inclusive=True):
    op = '<=' if inclusive else '<'
    return conn.execute(f'SELECT COALESCE(SUM(qty), 0) FROM tbl_stock_moves WHERE outlet_id = ? AND item_sku = ? '
                        f'AND plan_date {op} ?', (outlet, sku, day)).fetchone()[0]


def put_move(conn, day, outlet, sku, kind, qty, ref, who, lots=None):
    """lots: ngày nhập gốc của hàng, khi hàng chuyển từ kho khác sang hoặc lấy đúng lô."""
    lot.forget(conn, outlet, day)
    conn.execute('INSERT INTO tbl_stock_moves (plan_date, outlet_id, item_sku, kind, qty, ref, created_by, created_at, lots) '
                 'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (plan_date, outlet_id, item_sku, kind, ref) '
                 'DO UPDATE SET qty = excluded.qty, created_by = excluded.created_by, created_at = excluded.created_at, lots = excluded.lots',
                 (day, outlet, sku, kind, qty, ref, who, stamp(), json.dumps(lots) if lots else None))


def require_no_negative(conn, outlet, item, day):
    """Tồn cuối mỗi ngày kể từ `day` không được âm."""
    total = stock_until(conn, outlet, item['item_sku'], day, inclusive=False)
    rows = conn.execute('SELECT plan_date, SUM(qty) q FROM tbl_stock_moves WHERE outlet_id = ? AND item_sku = ? '
                        'AND plan_date >= ? GROUP BY plan_date ORDER BY plan_date', (outlet, item['item_sku'], day))
    for r in rows:
        total += r['q']
        if total < -EPS:
            raise ApiError(409, f"{outlet}: {item['item_name']} sẽ âm {abs(round(total, 1)):g} {item['uom']} vào ngày "
                                f"{r['plan_date']}. Kiểm tra lại tồn đầu, phiếu nhận hoặc vay mượn.")


def require_open(conn, outlet, day):
    r = conn.execute('SELECT MAX(plan_date) d FROM tbl_eod_locks WHERE outlet_id = ? AND plan_date >= ?', (outlet, day)).fetchone()
    if r['d']:
        raise ApiError(409, f"{outlet} đã khóa sổ ngày {r['d']}. Cần mở khóa trước khi sửa số liệu ngày {day}.")


def previous_open(conn, outlet, day):
    """Ngày sớm nhất trước `day` có phát sinh kho mà chưa khóa sổ; khi đó tồn đầu ngày `day` mới là tạm tính."""
    return conn.execute('SELECT MIN(plan_date) d FROM tbl_stock_moves m WHERE outlet_id = ? AND plan_date < ? AND NOT EXISTS '
                        '(SELECT 1 FROM tbl_eod_locks l WHERE l.outlet_id = m.outlet_id AND l.plan_date = m.plan_date)',
                        (outlet, day)).fetchone()['d']


def require_previous_closed(conn, outlet, day):
    pending = previous_open(conn, outlet, day)
    if pending:
        raise ApiError(409, f'Ngày {pending} của {outlet} chưa khóa sổ nên tồn đầu còn là tạm tính. Hãy khóa ngày đó trước.')


def require_not_past(c, day):
    """Ngày cũ chỉ để xem. Chi nhánh quên khóa sổ thì quản lý toàn chuỗi nhập bù, rồi khóa bù có lý do."""
    if day < today() and not (c.access.chain and c.access.manager):
        raise ApiError(409, f'Chỉ nhập được số liệu của hôm nay ({today()}). Ngày {day} cần quản lý toàn chuỗi nhập bù.')


def require_today(c, day):
    """Số liệu thật (nhận, bán, đếm, khách thực tế) chỉ ghi cho hôm nay."""
    if day > today():
        raise ApiError(409, f'Ngày {day} chưa tới, chỉ nhập được số liệu của hôm nay ({today()}).')
    require_not_past(c, day)


def has_opening(conn, outlet, sku, day):
    return conn.execute("SELECT 1 FROM tbl_stock_moves WHERE outlet_id = ? AND item_sku = ? AND (plan_date < ? OR "
                        "(plan_date = ? AND kind = 'TON_DAU')) LIMIT 1", (outlet, sku, day, day)).fetchone() is not None


class Context:
    def __init__(self, conn, user, params, op):
        self.conn, self.user, self.params, self.op = conn, user, params, op
        self.access = Access(user, params)
        self.who = user['name']

    def day(self):
        return clean_date(self.op.get('date'))

    def branch(self):
        b = clean_branch(self.op.get('outletId'))
        self.access.outlet(b)
        return b

    def item(self, key_only=True):
        it = get_item(self.conn, self.op.get('sku'), key_only)
        self.access.item(it)
        return it

    def audit(self, day=None, outlet=None, sku=None, old=None, new=None, reason=None):
        def text(v):
            return None if v is None else v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
        self.conn.execute('INSERT INTO tbl_audit_log (at, username, action, plan_date, outlet_id, item_sku, old_value, new_value, reason) '
                          'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                          (stamp(), self.user['username'], self.op['type'], day, outlet, sku, text(old), text(new), reason))

    def check_version(self, current, shown):
        """baseVersion là phiên bản người dùng nhìn thấy khi sửa; khác hiện tại nghĩa là người khác đã sửa trước."""
        base = self.op.get('baseVersion')
        if base is not None and base != (current or 0):
            raise ApiError(409, 'Người khác đã sửa số này trước bạn. Bản mới nhất đã được giữ lại.', conflict=True, current=shown)


# ---------- Dự báo và dự trù ----------
def op_forecast_set(c):
    day, outlet = c.day(), c.branch()
    if not (c.access.manager or c.user['station'] == 'STATION_FLOOR'):
        raise ApiError(403, 'Chỉ quản lý hoặc giám sát sảnh được nhập số khách.')

    def pax(name, label, default=None):
        v = c.op.get(name)
        return default if v is None else clean_number(v, label, integer=True, maximum=2000)
    new = {'booked_morning': pax('bookedMorning', 'Khách đặt buổi sáng'), 'booked_afternoon': pax('bookedAfternoon', 'Khách đặt lúc 15h'),
           'group_pax': pax('groupPax', 'Khách đoàn', 0), 'group_afternoon': pax('groupAfternoon', 'Khách đoàn lúc 15h'), 'actual_pax': pax('actualPax', 'Khách thực tế')}
    old = c.conn.execute('SELECT * FROM tbl_daily_forecast WHERE plan_date = ? AND outlet_id = ?', (day, outlet)).fetchone()
    c.check_version(old and old['version'], old and dict(old))
    if fc.is_closed(day, c.params) and any(new.values()):
        raise ApiError(409, f'Ngày {day} nhà hàng nghỉ, không nhận khách.')
    if new['actual_pax'] != (old['actual_pax'] if old else None):
        require_today(c, day)
    else:
        require_not_past(c, day)
    # Khách thực tế thường nhập sau khi khóa sổ (dùng cho hiệu chỉnh định mức), nên chỉ chặn sửa số khách đặt.
    if any(new[k] != (old[k] if old else 0 if k == 'group_pax' else None) for k in new if k != 'actual_pax'):
        require_open(c.conn, outlet, day)
    version = (old['version'] if old else 0) + 1
    c.conn.execute('INSERT OR REPLACE INTO tbl_daily_forecast (plan_date, outlet_id, booked_morning, booked_afternoon, group_pax, '
                   'group_afternoon, actual_pax, updated_by, updated_at, version) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                   (day, outlet, *new.values(), c.who, stamp(), version))
    c.audit(day, outlet, old={k: old[k] for k in new} if old else None, new=new)
    return {'version': version}


def op_override_set(c):
    day, outlet, it = c.day(), c.branch(), c.item(key_only=False)
    require_not_past(c, day)
    require_open(c.conn, outlet, day)
    p1 = clean_number(c.op.get('p1'), 'Ca 1', integer=bool(it['is_int']))
    p2 = clean_number(c.op.get('p2'), 'Ca 2', integer=bool(it['is_int']))
    system = clean_number(c.op.get('formulaTotal'), 'Số máy tính')
    key = (day, outlet, it['item_sku'])
    old = c.conn.execute('SELECT * FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key).fetchone()
    c.check_version(old and old['version'], old and dict(old))
    version = (old['version'] if old else 0) + 1
    c.conn.execute('INSERT OR REPLACE INTO tbl_forecast_details (plan_date, outlet_id, item_sku, system_qty, phase1_qty, phase2_qty, '
                   'adjusted_by, updated_at, version) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', (*key, system, p1, p2, c.who, stamp(), version))
    c.audit(*key, old=[old['phase1_qty'], old['phase2_qty']] if old else system, new=[p1, p2])
    return {'version': version}


def op_override_delete(c):
    day, outlet, it = c.day(), c.branch(), c.item(key_only=False)
    require_not_past(c, day)
    require_open(c.conn, outlet, day)
    key = (day, outlet, it['item_sku'])
    old = c.conn.execute('SELECT * FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key).fetchone()
    if old:
        c.conn.execute('DELETE FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key)
        c.audit(*key, old=[old['phase1_qty'], old['phase2_qty']])
    return {}


def op_override_reset(c):
    day, outlet = c.day(), c.branch()
    c.access.need_manager()
    require_not_past(c, day)
    require_open(c.conn, outlet, day)
    rows = c.conn.execute('SELECT item_sku, phase1_qty, phase2_qty FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ?',
                          (day, outlet)).fetchall()
    c.conn.execute('DELETE FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ?', (day, outlet))
    c.audit(day, outlet, old={r['item_sku']: [r['phase1_qty'], r['phase2_qty']] for r in rows})
    return {'removed': len(rows)}


# ---------- Hàng không được để hết (than, cồn thạch) ----------
def booking_of(f):
    """Số khách đặt của một dòng tbl_daily_forecast (hoặc None nếu chưa nhập)."""
    return {'bookedMorning': f and f['booked_morning'], 'bookedAfternoon': f and f['booked_afternoon'],
            'groupPax': f['group_pax'] if f else 0, 'groupAfternoon': f and f['group_afternoon']}


def must_stock(c, outlet, it, day):
    """Nhu cầu tới lần giao sau, mức dự trữ và lượng đang có (tồn đầu ngày và vay mượn, chưa tính hàng giao trong ngày)."""
    item = {'sku': it['item_sku'], 'group': it['item_group'], 'rate': it['rate_per_pax'], 'isInt': bool(it['is_int'])}

    def booking(d):
        return booking_of(c.conn.execute('SELECT * FROM tbl_daily_forecast WHERE plan_date = ? AND outlet_id = ?', (d, outlet)).fetchone())

    def demand_on(d):
        return fc.item_demand(item, d, booking(d), c.params, ahead=d != day)
    edited = c.conn.execute('SELECT phase1_qty + phase2_qty q FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?',
                            (day, outlet, it['item_sku'])).fetchone()
    # Sửa giảm ở Tab 1 không làm giảm mức phải giữ.
    today = demand_on(day)
    if edited:
        today = max(today, fc.edited_demand(fc.item_plan(item, day, booking(day), c.params), round(edited['q'], 3), item['isInt']))
    plan = fc.supply_plan(item, day, today, demand_on, c.params)
    have = stock_until(c.conn, outlet, it['item_sku'], day, inclusive=False) + c.conn.execute(
        "SELECT COALESCE(SUM(qty), 0) FROM tbl_stock_moves WHERE outlet_id = ? AND item_sku = ? AND plan_date = ? "
        "AND kind IN ('TON_DAU', 'IST_NHAN', 'IST_XUAT')", (outlet, it['item_sku'], day)).fetchone()[0]
    reserve = fc.round_half_up(plan['peak'] * c.params['stockPolicy']['mustStock'][it['item_sku']], 0 if it['is_int'] else 1)
    return plan, reserve, have


def require_order_covers(c, outlet, day, packages):
    """Đơn phải đủ than, cồn thạch tới lần giao sau; ngày giao hàng khô thì cộng thêm dự trữ."""
    for sku in c.params['stockPolicy']['mustStock']:
        it = get_item(c.conn, sku, key_only=True)
        plan, reserve, have = must_stock(c, outlet, it, day)
        need = plan['horizon'] + (reserve if plan['delivers'] else 0) - have
        least = max(0, math.ceil(round(need, 1) / it['pkg_size'] - 1e-9))
        if packages.get(sku, 0) < least:
            raise ApiError(409, f"{it['item_name']} không được để hết. Cần đặt ít nhất {least} {it['pkg_unit']} để đủ tới trưa ngày {plan['next']}.")


def require_lender_keeps(c, lender, it, day, qty):
    """Chi nhánh cho mượn phải giữ đủ than, cồn thạch cho mình tới lần giao sau, cộng dự trữ."""
    if it['item_sku'] not in c.params['stockPolicy']['mustStock']:
        return
    plan, reserve, have = must_stock(c, lender, it, day)
    order = c.conn.execute('SELECT o.status, l.packages, l.pkg_size, l.received_qty FROM tbl_ck_orders o JOIN tbl_ck_order_lines l '
                           'USING (plan_date, outlet_id) WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?',
                           (day, lender, it['item_sku'])).fetchone()
    sent = bool(order and order['status'] == 'SENT')
    if sent:
        have += order['packages'] * order['pkg_size'] if order['received_qty'] is None else order['received_qty']
    # Ngày giao mà chưa gửi đơn: chỉ cần giữ đủ ca trưa, vì đơn gửi sau sẽ phải bù phần đã cho mượn.
    keep = plan['lunch'] if plan['delivers'] and not sent else plan['horizon'] + reserve
    if have - qty < keep - EPS:
        spare = max(0, math.floor((have - keep) * (1 if it['is_int'] else 10) + EPS) / (1 if it['is_int'] else 10))
        raise ApiError(409, f"{lender} phải giữ {keep:g} {it['uom']} {it['item_name']} cho tới lần giao sau, chỉ cho mượn được tối đa {spare:g} {it['uom']}.")


# ---------- Đặt hàng và nhận hàng ----------
def _order(c, day, outlet):
    c.conn.execute('INSERT OR IGNORE INTO tbl_ck_orders (plan_date, outlet_id) VALUES (?, ?)', (day, outlet))
    return c.conn.execute('SELECT * FROM tbl_ck_orders WHERE plan_date = ? AND outlet_id = ?', (day, outlet)).fetchone()


def _line(c, day, outlet, sku):
    return c.conn.execute('SELECT * FROM tbl_ck_order_lines WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?',
                          (day, outlet, sku)).fetchone()


def _put_line(c, day, outlet, it, packages, custom):
    c.conn.execute('INSERT INTO tbl_ck_order_lines (plan_date, outlet_id, item_sku, packages, pkg_size, is_custom, updated_by, updated_at) '
                   'VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (plan_date, outlet_id, item_sku) DO UPDATE SET '
                   'packages = excluded.packages, pkg_size = excluded.pkg_size, is_custom = excluded.is_custom, '
                   'updated_by = excluded.updated_by, updated_at = excluded.updated_at, version = version + 1',
                   (day, outlet, it['item_sku'], packages, it['pkg_size'], int(custom), c.who, stamp()))


def op_order_line(c):
    """packages = null: bỏ số sửa tay, quay về số máy đề xuất."""
    day, outlet, it = c.day(), c.branch(), c.item()
    c.access.need_manager()
    require_not_past(c, day)
    require_open(c.conn, outlet, day)
    if _order(c, day, outlet)['status'] == 'SENT':
        raise ApiError(409, 'Đơn đã gửi. Cần mở lại đơn trước khi sửa.')
    old = _line(c, day, outlet, it['item_sku'])
    c.check_version(old and old['version'], old and dict(old))
    value = c.op.get('packages')
    if value is None:
        c.conn.execute('DELETE FROM tbl_ck_order_lines WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?',
                       (day, outlet, it['item_sku']))
    else:
        _put_line(c, day, outlet, it, clean_number(value, 'Số kiện', integer=True), True)
    c.audit(day, outlet, it['item_sku'], old=old and old['packages'], new=value)
    line = _line(c, day, outlet, it['item_sku'])
    return {'version': line['version'] if line else 0}


def op_order_send(c):
    day, outlet = c.day(), c.branch()
    c.access.need_manager()
    require_not_past(c, day)
    require_open(c.conn, outlet, day)
    if _order(c, day, outlet)['status'] == 'SENT':
        raise ApiError(409, 'Đơn này đã được gửi trước đó.')
    if fc.is_closed(day, c.params):
        raise ApiError(409, f'Ngày {day} nhà hàng nghỉ, không có giao hàng.')
    require_previous_closed(c.conn, outlet, day)
    lines = c.op.get('lines')
    if not isinstance(lines, list) or not lines:
        raise ApiError(400, 'Đơn hàng chưa có dòng nào.')
    seen = {}
    for ln in lines:
        if not isinstance(ln, dict):
            raise ApiError(400, 'Dòng đơn hàng không hợp lệ.')
        it = get_item(c.conn, ln.get('sku'), key_only=True)
        if it['item_sku'] in seen:
            raise ApiError(400, 'Mã hàng bị lặp trong đơn.')
        n = clean_number(ln.get('packages'), 'Số kiện', integer=True)
        old = _line(c, day, outlet, it['item_sku'])
        _put_line(c, day, outlet, it, n, bool(old and old['is_custom'] and old['packages'] == n))
        seen[it['item_sku']] = n
    require_order_covers(c, outlet, day, seen)
    require_central_has(c, day, seen)
    po = f"PO-CK-{outlet}-{day.replace('-', '')}"
    c.conn.execute("UPDATE tbl_ck_orders SET status = 'SENT', po_code = ?, sent_at = ?, sent_by = ?, version = version + 1 "
                   'WHERE plan_date = ? AND outlet_id = ?', (po, now(), c.who, day, outlet))
    c.audit(day, outlet, new=seen)
    return {'poCode': po}


def op_order_reopen(c):
    day, outlet = c.day(), c.branch()
    c.access.need_manager()
    require_not_past(c, day)
    reason = clean_text(c.op.get('reason'), 'Lý do mở lại đơn', minimum=5)
    require_open(c.conn, outlet, day)
    if _order(c, day, outlet)['status'] != 'SENT':
        raise ApiError(409, 'Đơn chưa gửi.')
    if c.conn.execute('SELECT 1 FROM tbl_ck_order_lines WHERE plan_date = ? AND outlet_id = ? AND received_qty IS NOT NULL LIMIT 1',
                      (day, outlet)).fetchone():
        raise ApiError(409, 'Đơn đã có hàng nhận, không mở lại được.')
    c.conn.execute("UPDATE tbl_ck_orders SET status = 'DRAFT', version = version + 1 WHERE plan_date = ? AND outlet_id = ?", (day, outlet))
    c.audit(day, outlet, old='SENT', new='DRAFT', reason=reason)
    return {}


def op_receipt_set(c):
    """Lượng thực nhận; chỉ lượng này mới vào kho. qty = null: xóa số nhập nhầm. Mã không đặt qua Tab 2 thì nhập thẳng, không cần đơn."""
    day, outlet, it = c.day(), c.branch(), c.item(key_only=False)
    require_today(c, day)
    if not it['is_key']:
        *_, qty, version = _set_daily(c, 'tbl_receipts', 'qty', 'received_by', 'Số nhận', key_only=False)
        _put_receipt(c, day, outlet, it, qty, 'TRUC_TIEP')
        return {'version': version}
    require_open(c.conn, outlet, day)
    line = _line(c, day, outlet, it['item_sku'])
    if _order(c, day, outlet)['status'] != 'SENT' or not line:
        raise ApiError(409, 'Chưa có đơn đã gửi cho mặt hàng này.')
    c.check_version(line['received_version'], dict(line))
    qty = c.op.get('qty')
    if qty is not None:
        qty = clean_number(qty, 'Số nhận', integer=bool(it['is_int']))
    c.conn.execute('UPDATE tbl_ck_order_lines SET received_qty = ?, received_by = ?, received_version = received_version + 1 '
                   'WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', (qty, c.who, day, outlet, it['item_sku']))
    _put_receipt(c, day, outlet, it, qty, 'CK')
    c.audit(day, outlet, it['item_sku'], old=line['received_qty'], new=qty)
    return {'version': line['received_version'] + 1}


def _put_receipt(c, day, outlet, it, qty, ref):
    """Ghi hàng nhận vào kho chi nhánh và trừ kho Bếp Trung Tâm; qty = None thì gỡ cả hai."""
    sku = it['item_sku']
    put_move(c.conn, day, outlet, sku, 'NHAP_CK', qty or 0, ref, c.who, _central_out(c, day, outlet, it, qty or 0))
    if qty is None:
        c.conn.execute("DELETE FROM tbl_stock_moves WHERE plan_date = ? AND item_sku = ? AND ((outlet_id = ? AND kind = 'NHAP_CK' AND ref = ?) "
                       "OR (outlet_id = 'CK' AND kind = 'XUAT_CN' AND ref = ?))", (day, sku, outlet, ref, outlet))
    require_no_negative(c.conn, outlet, it, day)


# ---------- Kho Bếp Trung Tâm ----------
def in_central(it, params):
    return it['item_group'] in params['defrost']['meatGroups']


def central_tracked(conn, sku, day):
    """Bếp Trung Tâm chưa nhập tồn mặt hàng này thì chưa kiểm soát, chi nhánh vẫn đặt và nhận như trước."""
    return conn.execute("SELECT 1 FROM tbl_stock_moves WHERE outlet_id = 'CK' AND item_sku = ? AND plan_date <= ? LIMIT 1", (sku, day)).fetchone() is not None


def _central_out(c, day, outlet, it, qty):
    """Chi nhánh nhận bao nhiêu thì Bếp Trung Tâm trừ bấy nhiêu. Trả về ngày nhập gốc của hàng đã giao."""
    sku = it['item_sku']
    if not in_central(it, c.params) or not central_tracked(c.conn, sku, day):
        return None
    put_move(c.conn, day, 'CK', sku, 'XUAT_CN', 0, outlet, c.who)  # bỏ số cũ khi sửa số nhận
    have = lot.good(lot.current(c.conn, 'CK', sku, day), lot.shelf_days(it, c.params), day)
    if sum(have.values()) + EPS < qty:
        raise ApiError(409, f"Bếp Trung Tâm chỉ còn {round(sum(have.values()), 1):g} {it['uom']} {it['item_name']} còn hạn, không giao được {qty:g}.")
    taken = lot.take(have, qty)
    put_move(c.conn, day, 'CK', sku, 'XUAT_CN', -qty, outlet, c.who, taken)
    require_no_negative(c.conn, 'CK', it, day)
    return taken


def central_reserved(conn, day):
    """Lượng đã đặt mà chưa nhận, của ngày `day` và hôm trước."""
    return {r['item_sku']: r['q'] for r in conn.execute(
        "SELECT l.item_sku, SUM(l.packages * l.pkg_size) q FROM tbl_ck_order_lines l JOIN tbl_ck_orders o USING (plan_date, outlet_id) "
        "WHERE o.status = 'SENT' AND l.received_qty IS NULL AND plan_date BETWEEN ? AND ? GROUP BY l.item_sku", (shift_day(day, -1), day))}


def require_central_has(c, day, packages):
    """Không gửi được đơn vượt quá hàng còn hạn của Bếp Trung Tâm, sau khi trừ đơn các chi nhánh khác đang chờ giao."""
    reserved, short = central_reserved(c.conn, day), []
    for sku, n in packages.items():
        it = get_item(c.conn, sku)
        if not n or not in_central(it, c.params) or not central_tracked(c.conn, sku, day):
            continue
        have = sum(lot.good(lot.current(c.conn, 'CK', sku, day), lot.shelf_days(it, c.params), day).values()) - reserved.get(sku, 0)
        if have + EPS < n * it['pkg_size']:
            short.append(f"{it['item_name']} (còn {max(0, math.floor(have / it['pkg_size'] + EPS))} {it['pkg_unit']})")
    if short:
        raise ApiError(409, 'Bếp Trung Tâm không đủ hàng: ' + ', '.join(short) + '. Giảm số kiện hoặc chờ Bếp Trung Tâm nhập thêm.')


def central_targets(conn, day, params):
    """Mức chuẩn mỗi mặt hàng: thịt mát 120% nhu cầu 3 ngày, thịt đông 150% nhu cầu 7 ngày của cả chuỗi (config: centralKitchen)."""
    cfg = params['centralKitchen']
    last = shift_day(day, max(cfg['chilled']['days'], cfg['frozen']['days']) - 1)
    booked = {(r['plan_date'], r['outlet_id']): r
              for r in conn.execute('SELECT * FROM tbl_daily_forecast WHERE plan_date BETWEEN ? AND ?', (day, last))}
    pax = {}
    for kind in ('chilled', 'frozen'):
        days = [shift_day(day, n) for n in range(cfg[kind]['days'])]
        pax[kind] = sum(fc.ahead_pax(d, booking_of(booked.get((d, o))), params, ahead=d != day) for d in days for o in BRANCHES)
    out = {}
    for it in conn.execute('SELECT * FROM tbl_items ORDER BY item_group, is_key DESC, sort_order').fetchall():
        if in_central(it, params):
            kind = 'chilled' if lot.is_fresh_meat(it, params) else 'frozen'
            size = it['pkg_size'] or 1  # làm tròn lên theo kiện
            out[it['item_sku']] = it, kind, math.ceil(pax[kind] * it['rate_per_pax'] * cfg[kind]['ratio'] / size - 1e-9) * size
    return out


def _central_day(c):
    c.access.need_manager()
    c.access.outlet('CK')
    day = c.day()
    if day != today():
        raise ApiError(409, f'Kho Bếp Trung Tâm chỉ sửa được số liệu của hôm nay ({today()}).')
    return day


def _central_backfill(c, day, it):
    """Chi nhánh đã nhận hàng trước khi Bếp Trung Tâm bắt đầu nhập tồn: trừ bù để hai bên khớp."""
    rows = c.conn.execute(
        "SELECT plan_date, outlet_id, qty FROM (SELECT plan_date, outlet_id, item_sku, received_qty qty FROM tbl_ck_order_lines WHERE received_qty IS NOT NULL "
        "UNION ALL SELECT plan_date, outlet_id, item_sku, qty FROM tbl_receipts WHERE outlet_id <> 'CK') r WHERE item_sku = ? AND plan_date >= ? AND NOT EXISTS "
        "(SELECT 1 FROM tbl_stock_moves m WHERE m.outlet_id = 'CK' AND m.kind = 'XUAT_CN' AND m.plan_date = r.plan_date AND m.item_sku = r.item_sku "
        'AND m.ref = r.outlet_id)', (it['item_sku'], day)).fetchall()
    for r in rows:
        put_move(c.conn, r['plan_date'], 'CK', it['item_sku'], 'XUAT_CN', -r['qty'], r['outlet_id'], c.who)


def op_central_receive(c):
    """Lượng Bếp Trung Tâm nhập trong ngày. qty = null: xóa số đã nhập."""
    day, it = _central_day(c), c.item(key_only=False)
    if not in_central(it, c.params):
        raise ApiError(400, 'Kho Bếp Trung Tâm chỉ theo dõi thịt và hải sản.')
    *_, qty, version = _set_daily(c, 'tbl_receipts', 'qty', 'received_by', 'Số nhập', key_only=False, outlet='CK')
    _central_backfill(c, day, it)
    put_move(c.conn, day, 'CK', it['item_sku'], 'NHAP_NCC', qty or 0, '', c.who)
    require_no_negative(c.conn, 'CK', it, day)
    return {'version': version}


def op_central_fill(c):
    """Nhập bù mọi mặt hàng về mức chuẩn (số mô phỏng, thay cho phiếu nhập từ nhà cung cấp)."""
    day, added = _central_day(c), {}
    if c.conn.execute("SELECT 1 FROM tbl_stock_moves WHERE outlet_id = 'CK' AND plan_date < ? LIMIT 1", (day,)).fetchone():
        lot.mark(c.conn, 'CK', shift_day(day, -1))
    for sku, (it, _, target) in central_targets(c.conn, day, c.params).items():
        _central_backfill(c, day, it)
        have = stock_until(c.conn, 'CK', sku, day) - lot.expired_qty(lot.current(c.conn, 'CK', sku, day), lot.shelf_days(it, c.params), day)
        size = it['pkg_size'] or 1
        more = max(0, math.ceil((target - have) / size - 1e-9) * size)
        old = c.conn.execute("SELECT qty, version FROM tbl_receipts WHERE plan_date = ? AND outlet_id = 'CK' AND item_sku = ?", (day, sku)).fetchone()
        if not more and (old or central_tracked(c.conn, sku, day)):
            continue
        qty = clean_number((old['qty'] if old else 0) + more, 'Số nhập')
        c.conn.execute("INSERT OR REPLACE INTO tbl_receipts VALUES (?, 'CK', ?, ?, ?, ?, ?)", (day, sku, qty, c.who, stamp(), (old['version'] if old else 0) + 1))
        put_move(c.conn, day, 'CK', sku, 'NHAP_NCC', qty, '', c.who)
        require_no_negative(c.conn, 'CK', it, day)
        added[sku] = more
    c.audit(day, 'CK', new=added)
    return {'items': len(added)}


def op_central_discard(c):
    """Bỏ hàng quá hạn khỏi kho Bếp Trung Tâm."""
    day, gone = _central_day(c), {}
    for sku, have in lot.day_lots(c.conn, 'CK', day)[1].items():
        it = get_item(c.conn, sku)
        shelf = lot.shelf_days(it, c.params)
        dead = {d: q for d, q in have.items() if lot.is_expired(d, shelf, day)}
        if not dead:
            continue
        old = c.conn.execute("SELECT qty, lots FROM tbl_stock_moves WHERE outlet_id = 'CK' AND plan_date = ? AND item_sku = ? AND kind = 'HUY'", (day, sku)).fetchone()
        gone[sku] = round(sum(dead.values()), 3)
        for d, q in (json.loads(old['lots']) if old and old['lots'] else {}).items():
            dead[d] = round(dead.get(d, 0) + q, 3)
        put_move(c.conn, day, 'CK', sku, 'HUY', -round(sum(dead.values()), 3), '', c.who, dead)
        require_no_negative(c.conn, 'CK', it, day)
    if not gone:
        raise ApiError(409, 'Không có hàng quá hạn.')
    c.audit(day, 'CK', new=gone)
    return {'items': len(gone)}


def central_state(conn, day, params):
    """Tồn Bếp Trung Tâm theo ngày. free: còn hạn và chưa có chi nhánh nào đặt."""
    opening, now_lots = lot.day_lots(conn, 'CK', day)
    before = {r['item_sku']: r['q'] for r in conn.execute("SELECT item_sku, SUM(qty) q FROM tbl_stock_moves WHERE outlet_id = 'CK' AND plan_date < ? GROUP BY item_sku", (day,))}
    moved = {}
    for r in conn.execute("SELECT item_sku, kind, SUM(qty) q FROM tbl_stock_moves WHERE outlet_id = 'CK' AND plan_date = ? GROUP BY item_sku, kind", (day,)):
        moved.setdefault(r['item_sku'], {})[r['kind']] = r['q']
    sent = {}
    for r in conn.execute("SELECT item_sku, ref, SUM(qty) q FROM tbl_stock_moves WHERE outlet_id = 'CK' AND plan_date = ? AND kind = 'XUAT_CN' GROUP BY item_sku, ref", (day,)):
        sent.setdefault(r['item_sku'], {})[r['ref']] = round(-r['q'], 3) + 0
    received = {r['item_sku']: r for r in conn.execute("SELECT * FROM tbl_receipts WHERE outlet_id = 'CK' AND plan_date = ?", (day,))}
    reserved, out = central_reserved(conn, day), {}
    for sku, (it, kind, target) in central_targets(conn, day, params).items():
        m, r, shelf, have = moved.get(sku, {}), received.get(sku), lot.shelf_days(it, params), now_lots.get(sku, {})
        stock = round(before.get(sku, 0) + sum(m.values()), 3)
        out[sku] = {'tracked': sku in before or sku in moved, 'chilled': kind == 'chilled', 'opening': round(before.get(sku, 0), 3),
                    'received': r and r['qty'], 'receivedVersion': r['version'] if r else 0, 'delivered': round(-m.get('XUAT_CN', 0), 3) + 0, 'deliveredTo': sent.get(sku, {}),
                    'discarded': round(-m.get('HUY', 0), 3) + 0, 'reserved': reserved.get(sku, 0), 'stock': stock, 'target': target,
                    'free': round(max(0, stock - lot.expired_qty(have, shelf, day) - reserved.get(sku, 0)), 3), 'lots': lot.describe(have, shelf, day, params)}
    return out


# ---------- Tồn đầu, tiêu thụ, kiểm kê ----------
def op_opening_set(c):
    day, outlet, it = c.day(), c.branch(), c.item(key_only=False)
    c.access.need_manager()
    require_today(c, day)
    require_open(c.conn, outlet, day)
    if c.conn.execute('SELECT 1 FROM tbl_stock_moves WHERE outlet_id = ? AND item_sku = ? AND plan_date < ? LIMIT 1',
                      (outlet, it['item_sku'], day)).fetchone():
        raise ApiError(409, 'Tồn đầu đã được chuyển từ ngày trước, không nhập tay được.')
    qty = clean_number(c.op.get('qty'), 'Tồn đầu', integer=bool(it['is_int']))
    old = c.conn.execute("SELECT qty FROM tbl_stock_moves WHERE outlet_id = ? AND item_sku = ? AND plan_date = ? AND kind = 'TON_DAU'",
                         (outlet, it['item_sku'], day)).fetchone()
    put_move(c.conn, day, outlet, it['item_sku'], 'TON_DAU', qty, '', c.who)
    require_no_negative(c.conn, outlet, it, day)
    c.audit(day, outlet, it['item_sku'], old=old and old['qty'], new=qty)
    return {}


def _set_daily(c, table, column, by, label, key_only=True, outlet=None):
    day, outlet, it = c.day(), outlet or c.branch(), c.item(key_only)
    require_today(c, day)
    require_open(c.conn, outlet, day)
    key = (day, outlet, it['item_sku'])
    old = c.conn.execute(f'SELECT * FROM {table} WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key).fetchone()
    c.check_version(old and old['version'], old and dict(old))
    raw = c.op.get('qty')
    if raw is None:
        c.conn.execute(f'DELETE FROM {table} WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key)
        qty, version = None, 0
    else:
        qty = clean_number(raw, label, integer=bool(it['is_int']))
        version = (old['version'] if old else 0) + 1
        c.conn.execute(f'INSERT OR REPLACE INTO {table} (plan_date, outlet_id, item_sku, {column}, {by}, updated_at, version) '
                       'VALUES (?, ?, ?, ?, ?, ?, ?)', (*key, qty, c.who, stamp(), version))
    c.audit(*key, old=old and old[column], new=qty)
    return day, outlet, it, qty, version


def op_consumption_set(c):
    day, outlet, it, qty, version = _set_daily(c, 'tbl_consumption', 'qty', 'updated_by', 'Lượng bán/tiêu thụ')
    if qty is None:
        c.conn.execute("DELETE FROM tbl_stock_moves WHERE plan_date = ? AND outlet_id = ? AND item_sku = ? AND kind = 'TIEU_THU'",
                       (day, outlet, it['item_sku']))
    else:
        require_previous_closed(c.conn, outlet, day)  # tồn đầu chưa chốt mà đã trừ kho thì khóa sổ ngày trước có thể làm kho âm
        put_move(c.conn, day, outlet, it['item_sku'], 'TIEU_THU', -qty, '', c.who)
        require_no_negative(c.conn, outlet, it, day)
    return {'version': version}


def op_count_set(c):
    return {'version': _set_daily(c, 'tbl_eod_counts', 'actual_qty', 'counted_by', 'Số đếm', key_only=False)[4]}


def lock_reason(c, day):
    """Chi nhánh chỉ khóa sổ hôm nay. Ngày cũ: quản lý toàn chuỗi khóa bù, có lý do (không thì chi nhánh quên khóa sẽ bị kẹt)."""
    require_today(c, day)
    return clean_text(c.op.get('reason'), 'Lý do khóa bù', minimum=5) if day < today() else None


def shift_day(day, n):
    return (date.fromisoformat(day) + timedelta(days=n)).isoformat()


def require_later_ok(c, outlet, day):
    """Đổi số chốt của ngày cũ không được làm kho các ngày sau bị âm."""
    for r in c.conn.execute('SELECT DISTINCT item_sku FROM tbl_stock_moves WHERE outlet_id = ? AND plan_date > ?', (outlet, day)).fetchall():
        require_no_negative(c.conn, outlet, get_item(c.conn, r['item_sku']), day)


def op_eod_lock(c):
    """Khóa sổ: ghi phần lệch để tồn sổ = số đếm; số này thành tồn đầu ngày sau.

    Mã trọng yếu có số bán nên phần lệch là thất thoát hoặc dư. Mã còn lại chỉ đếm: phần giảm là lượng đã dùng.
    """
    day, outlet = c.day(), c.branch()
    c.access.need_manager()
    require_open(c.conn, outlet, day)
    reason = lock_reason(c, day)
    require_previous_closed(c.conn, outlet, day)
    # Phiếu của ngày cũ đã hết hiệu lực nên không chặn khóa bù.
    if day == today() and c.conn.execute("SELECT 1 FROM tbl_ist WHERE plan_date = ? AND ? IN (lender_id, borrower_id) AND status = 'PENDING' LIMIT 1",
                      (day, outlet)).fetchone():
        raise ApiError(409, 'Còn phiếu vay mượn chờ duyệt. Hãy duyệt, từ chối hoặc hủy phiếu trước.')
    sent = _order(c, day, outlet)['status'] == 'SENT'
    missing = {'Tồn đầu': [], 'Số nhận': [], 'Lượng bán': [], 'Số đếm': []}
    diffs, used = [], []
    for it in c.conn.execute('SELECT * FROM tbl_items ORDER BY is_key DESC, sort_order').fetchall():
        key = (day, outlet, it['item_sku'])
        if not it['is_key']:
            count = c.conn.execute('SELECT actual_qty FROM tbl_eod_counts WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key).fetchone()
            if not count:
                missing['Số đếm'].append(it['item_name'])
                continue
            diff = round(count['actual_qty'] - stock_until(c.conn, outlet, it['item_sku'], day), 3)
            # Lần đếm đầu tiên chưa có tồn đầu: số đếm chỉ để làm tồn đầu ngày sau, chưa suy ra được lượng dùng.
            first = not has_opening(c.conn, outlet, it['item_sku'], day)
            used.append((it['item_sku'], 'DIEU_CHINH' if first or diff > 0 else 'TIEU_THU', diff, diff > 0 and not first))
            continue
        sold = c.conn.execute('SELECT 1 FROM tbl_consumption WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key).fetchone()
        count = c.conn.execute('SELECT actual_qty FROM tbl_eod_counts WHERE plan_date = ? AND outlet_id = ? AND item_sku = ?', key).fetchone()
        if not has_opening(c.conn, outlet, it['item_sku'], day):
            missing['Tồn đầu'].append(it['item_name'])
        line = _line(c, day, outlet, it['item_sku']) if sent else None
        if line and line['packages'] and line['received_qty'] is None:
            missing['Số nhận'].append(it['item_name'])  # không giao thì nhập 0
        if not sold:
            missing['Lượng bán'].append(it['item_name'])
        if not count:
            missing['Số đếm'].append(it['item_name'])
        else:
            diffs.append((it['item_sku'], round(count['actual_qty'] - stock_until(c.conn, outlet, it['item_sku'], day), 3)))
    missing = {k: v for k, v in missing.items() if v}
    if missing:
        raise ApiError(409, 'Chưa khóa sổ được. ' + '; '.join(f"{k} còn thiếu {len(v)} mã ({', '.join(v[:3])}{'…' if len(v) > 3 else ''})"
                                                              for k, v in missing.items()) + '.')
    for sku, diff in diffs:
        put_move(c.conn, day, outlet, sku, 'DIEU_CHINH', diff, 'KIEM_KE', c.who)
    for sku, kind, diff, _ in used:
        put_move(c.conn, day, outlet, sku, kind, diff, 'KIEM_KE', c.who)
    # Mở khóa ngày cũ rồi đếm ít đi: ngày sau có thể đã bán hoặc cho mượn nhiều hơn số còn lại.
    require_later_ok(c, outlet, day)
    c.conn.execute('INSERT INTO tbl_eod_locks VALUES (?, ?, ?, ?)', (day, outlet, c.who, now()))
    lot.mark(c.conn, outlet, day)
    c.audit(day, outlet, new={**{s: d for s, d in diffs if d}, **{s: d for s, _, d, over in used if over}}, reason=reason)
    return {}


def op_eod_unlock(c):
    day, outlet = c.day(), c.branch()
    c.access.need_manager()
    reason = clean_text(c.op.get('reason'), 'Lý do mở khóa', minimum=5)
    require_not_past(c, day)
    if not c.conn.execute('SELECT 1 FROM tbl_eod_locks WHERE plan_date = ? AND outlet_id = ?', (day, outlet)).fetchone():
        raise ApiError(409, 'Ngày này chưa khóa sổ.')
    later = c.conn.execute('SELECT MAX(plan_date) d FROM tbl_eod_locks WHERE outlet_id = ? AND plan_date > ?', (outlet, day)).fetchone()['d']
    if later:
        raise ApiError(409, f'Phải mở khóa ngày {later} trước, vì tồn đầu của ngày đó lấy từ ngày này.')
    c.conn.execute("DELETE FROM tbl_stock_moves WHERE plan_date = ? AND outlet_id = ? AND (kind = 'DIEU_CHINH' OR ref = 'KIEM_KE')", (day, outlet))
    require_later_ok(c, outlet, day)  # phần đếm dư của ngày này có thể đã bán ở ngày sau; khi đó xóa số bán ngày sau trước
    lot.forget(c.conn, outlet, day)
    c.conn.execute('DELETE FROM tbl_eod_locks WHERE plan_date = ? AND outlet_id = ?', (day, outlet))
    c.audit(day, outlet, old='LOCKED', new='OPEN', reason=reason)
    return {}


# ---------- Vay mượn nội bộ ----------
def _either_side(c, lender, borrower):
    if not c.access.chain and c.user['outlet'] not in (lender, borrower):
        raise ApiError(403, 'Phiếu không thuộc chi nhánh của bạn.')


def _require_can_lend(c, lender, it, day, qty):
    require_previous_closed(c.conn, lender, day)
    have = stock_until(c.conn, lender, it['item_sku'], day)
    if have + EPS < qty:
        raise ApiError(409, f"{lender} chỉ còn {max(0, round(have, 1)):g} {it['uom']} {it['item_name']}, không đủ để cho mượn {qty:g}.")
    dead = lot.expired_qty(lot.current(c.conn, lender, it['item_sku'], day), lot.shelf_days(it, c.params), day)
    if dead and have - dead + EPS < qty:
        raise ApiError(409, f"{lender} có {round(have, 1):g} {it['uom']} {it['item_name']} nhưng {round(dead, 1):g} đã quá hạn, không đủ để cho mượn {qty:g}.")
    require_lender_keeps(c, lender, it, day, qty)


def op_ist_create(c):
    """Phiếu mới chỉ là đề nghị; hai kho chỉ đổi khi quản lý cả hai bên đã duyệt. Quản lý chi nhánh tự lập thì coi như bên mình đã duyệt."""
    day = c.day()
    if day != today():
        raise ApiError(409, f'Phiếu vay mượn chỉ lập được cho hôm nay ({today()}).')
    lender, borrower = clean_branch(c.op.get('lender')), clean_branch(c.op.get('borrower'))
    if lender == borrower:
        raise ApiError(400, 'Hai chi nhánh phải khác nhau.')
    _either_side(c, lender, borrower)
    it = c.item()
    qty = clean_number(c.op.get('qty'), 'Số lượng mượn', integer=bool(it['is_int']))
    if qty <= 0:
        raise ApiError(400, 'Số lượng mượn phải lớn hơn 0.')
    urgency = c.op.get('urgency')
    if urgency not in ('red', 'yellow'):
        raise ApiError(400, 'Mức khẩn cấp không hợp lệ.')
    reason = clean_text(c.op.get('reason'), 'Lý do')
    require_open(c.conn, lender, day)
    require_open(c.conn, borrower, day)
    _require_can_lend(c, lender, it, day, qty)
    n = c.conn.execute('SELECT COUNT(*) FROM tbl_ist WHERE plan_date = ?', (day,)).fetchone()[0] + 1
    while c.conn.execute('SELECT 1 FROM tbl_ist WHERE ist_id = ?', (f"IST-{day.replace('-', '')}-{n:03d}",)).fetchone():
        n += 1
    ist_id = f"IST-{day.replace('-', '')}-{n:03d}"
    c.conn.execute('INSERT INTO tbl_ist (ist_id, plan_date, lender_id, borrower_id, item_sku, qty, urgency, reason, status, created_by, '
                   "created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'PENDING', ?, ?)",
                   (ist_id, day, lender, borrower, it['item_sku'], qty, urgency, reason, c.who, now()))
    c.audit(day, lender, it['item_sku'], new={'ist': ist_id, 'borrower': borrower, 'qty': qty}, reason=reason)
    side = {lender: 'lender', borrower: 'borrower'}.get(c.user['outlet'])
    if c.access.manager and side:
        _sign(c, ist_id, side)
    return {'istId': ist_id}


def _ist(c):
    r = c.conn.execute('SELECT * FROM tbl_ist WHERE ist_id = ?', (c.op.get('istId'),)).fetchone() if isinstance(c.op.get('istId'), str) else None
    if not r:
        raise ApiError(400, 'Không tìm thấy phiếu.')
    return r


SIDES = {'lender': ('lender_id', 'approved_by', 'approved_at'), 'borrower': ('borrower_id', 'borrower_approved_by', 'borrower_approved_at')}


def _sign(c, ist_id, side):
    _, by, at = SIDES[side]
    c.conn.execute(f'UPDATE tbl_ist SET {by} = ?, {at} = ? WHERE ist_id = ?', (c.who, now(), ist_id))


def ist_expired(r):
    """Chưa đủ hai bên duyệt trong ngày thì phiếu hết hiệu lực."""
    return r['status'] == 'PENDING' and r['plan_date'] < today()


def _ist_live(c):
    r = _ist(c)
    if ist_expired(r):
        raise ApiError(409, f"Phiếu ngày {r['plan_date']} đã hết hiệu lực. Nếu vẫn cần hàng thì lập phiếu mới.")
    return r


def _pending(c):
    r = _ist_live(c)
    c.access.need_manager()
    _either_side(c, r['lender_id'], r['borrower_id'])
    if r['status'] != 'PENDING':
        raise ApiError(409, 'Phiếu này đã được xử lý.')
    return r


def op_ist_approve(c):
    """Mỗi bên duyệt một lần. Đủ hai bên thì trừ kho cho mượn và cộng kho mượn trong cùng một giao dịch."""
    r = _pending(c)
    side = c.op.get('side') if c.access.chain else 'lender' if c.user['outlet'] == r['lender_id'] else 'borrower'
    if not isinstance(side, str) or side not in SIDES:
        raise ApiError(400, 'Cần chọn duyệt cho bên cho mượn hay bên mượn.')
    if r[SIDES[side][1]]:
        raise ApiError(409, 'Bên này đã duyệt, đang chờ bên kia.')
    it, day, lender, borrower = get_item(c.conn, r['item_sku']), r['plan_date'], r['lender_id'], r['borrower_id']
    for o in (lender, borrower):
        require_open(c.conn, o, day)
    done = bool(r[SIDES['borrower' if side == 'lender' else 'lender'][1]])
    if done or side == 'lender':  # kiểm lại lúc duyệt đủ, vì tồn có thể đã đổi từ lúc bên kia duyệt
        _require_can_lend(c, lender, it, day, r['qty'])
    _sign(c, r['ist_id'], side)
    if done:
        # Lấy lô cũ nhất còn hạn; bên mượn giữ nguyên ngày nhập gốc.
        taken = lot.take(lot.good(lot.current(c.conn, lender, it['item_sku'], day), lot.shelf_days(it, c.params), day), r['qty'])
        put_move(c.conn, day, lender, it['item_sku'], 'IST_XUAT', -r['qty'], r['ist_id'], c.who, taken)
        put_move(c.conn, day, borrower, it['item_sku'], 'IST_NHAN', r['qty'], r['ist_id'], c.who, taken)
        require_no_negative(c.conn, lender, it, day)
        c.conn.execute("UPDATE tbl_ist SET status = 'COMPLETED', closed_by = ?, closed_at = ? WHERE ist_id = ?", (c.who, now(), r['ist_id']))
    c.audit(day, r[SIDES[side][0]], it['item_sku'], old='PENDING', new='COMPLETED' if done else 'PENDING', reason=r['ist_id'])
    return {'completed': done}


def op_ist_reject(c):
    r = _pending(c)
    reason = clean_text(c.op.get('reason'), 'Lý do từ chối', minimum=5)
    c.conn.execute("UPDATE tbl_ist SET status = 'REJECTED', closed_by = ?, closed_at = ? WHERE ist_id = ?", (c.who, now(), r['ist_id']))
    c.audit(r['plan_date'], r['lender_id'], r['item_sku'], old='PENDING', new='REJECTED', reason=f"{r['ist_id']}: {reason}")
    return {}


def op_ist_cancel(c):
    """Rút phiếu chưa duyệt đủ. Phiếu đã duyệt đủ thì hàng đã đi, không hủy được."""
    r = _ist_live(c)
    _either_side(c, r['lender_id'], r['borrower_id'])
    reason = clean_text(c.op.get('reason'), 'Lý do hủy phiếu', minimum=5)
    if r['status'] == 'COMPLETED':
        raise ApiError(409, 'Hai bên đã duyệt nên hàng đã chuyển, không hủy được. Muốn trả hàng thì lập phiếu ngược lại.')
    if r['status'] != 'PENDING':
        raise ApiError(409, 'Phiếu đã hủy hoặc bị từ chối.')
    c.access.item(get_item(c.conn, r['item_sku']))
    c.conn.execute("UPDATE tbl_ist SET status = 'CANCELLED', closed_by = ?, closed_at = ? WHERE ist_id = ?", (c.who, now(), r['ist_id']))
    c.audit(r['plan_date'], r['lender_id'], r['item_sku'], old=r['status'], new='CANCELLED', reason=f"{r['ist_id']}: {reason}")
    return {}


# ---------- Hiệu chỉnh định mức (san bằng mũ) ----------
def calibration_proposals(conn, params):
    """Mỗi (ngày, chi nhánh, mã) đã khóa sổ chỉ được dùng làm mẫu một lần."""
    cfg = params['calibration']
    rows = conn.execute("""SELECT s.plan_date, s.outlet_id, s.item_sku, s.qty, f.actual_pax, COALESCE(f.group_afternoon, f.group_pax) group_pax
        FROM tbl_consumption s JOIN tbl_eod_locks USING (plan_date, outlet_id) JOIN tbl_daily_forecast f USING (plan_date, outlet_id)
        LEFT JOIN tbl_calibration_samples u USING (plan_date, outlet_id, item_sku)
        WHERE f.actual_pax > 0 AND u.item_sku IS NULL""").fetchall()
    groups = {}
    for r in rows:
        boost = 1.0
        if r['item_sku'] in params['alcohol']['skus']:
            boost = fc.alcohol_boost(fc.classify_day(r['plan_date'], params), r['group_pax'], params)
        g = groups.setdefault(r['item_sku'], {'qty': 0.0, 'pax': 0.0, 'samples': []})
        g['qty'] += r['qty']
        g['pax'] += r['actual_pax'] * boost
        g['samples'].append((r['plan_date'], r['outlet_id'], r['item_sku']))
    out = []
    for it in conn.execute('SELECT * FROM tbl_items WHERE is_key = 1 ORDER BY sort_order'):
        g = groups.get(it['item_sku'])
        n = len(g['samples']) if g else 0
        cur = it['rate_per_pax']
        observed = g['qty'] / g['pax'] if g else None
        new = None
        if n >= cfg['minSamples'] and cur > 0:
            step = max(-cfg['maxStep'], min(cfg['maxStep'], cfg['alpha'] * (observed - cur) / cur))
            new = round(cur * (1 + step), 5)
        out.append({'sku': it['item_sku'], 'name': it['item_name'], 'uom': it['uom'], 'baseRate': it['base_rate'], 'currentRate': cur,
                    'observedRate': observed, 'suggestedRate': new, 'samples': n, 'minSamples': cfg['minSamples'],
                    '_samples': g['samples'] if g else []})
    return out


def op_calibration_apply(c):
    c.access.need_chain_manager()
    it = get_item(c.conn, c.op.get('sku'), key_only=True)
    p = next(x for x in calibration_proposals(c.conn, c.params) if x['sku'] == it['item_sku'])
    if p['suggestedRate'] is None:
        raise ApiError(409, f"Mới có {p['samples']}/{p['minSamples']} mẫu tiêu thụ chưa dùng, chưa đủ để hiệu chỉnh.")
    cid = c.conn.execute('INSERT INTO tbl_calibrations (item_sku, old_rate, observed_rate, new_rate, sample_count, created_by, created_at) '
                         'VALUES (?, ?, ?, ?, ?, ?, ?)', (p['sku'], p['currentRate'], p['observedRate'], p['suggestedRate'], p['samples'], c.who, stamp())).lastrowid
    c.conn.executemany('INSERT INTO tbl_calibration_samples VALUES (?, ?, ?, ?)', [(*s, cid) for s in p['_samples']])
    c.conn.execute('UPDATE tbl_items SET rate_per_pax = ? WHERE item_sku = ?', (p['suggestedRate'], p['sku']))
    c.audit(sku=p['sku'], old=p['currentRate'], new=p['suggestedRate'], reason=f"{p['samples']} mẫu tiêu thụ")
    return {'rate': p['suggestedRate']}


def op_calibration_revert(c):
    c.access.need_chain_manager()
    it = get_item(c.conn, c.op.get('sku'), key_only=True)
    c.conn.execute('UPDATE tbl_items SET rate_per_pax = base_rate WHERE item_sku = ?', (it['item_sku'],))
    c.audit(sku=it['item_sku'], old=it['rate_per_pax'], new=it['base_rate'])
    return {'rate': it['base_rate']}


OPS = {'forecast.set': op_forecast_set, 'override.set': op_override_set, 'override.delete': op_override_delete,
       'override.reset': op_override_reset, 'order.line': op_order_line, 'order.send': op_order_send, 'order.reopen': op_order_reopen,
       'receipt.set': op_receipt_set, 'opening.set': op_opening_set, 'consumption.set': op_consumption_set, 'count.set': op_count_set,
       'eod.lock': op_eod_lock, 'eod.unlock': op_eod_unlock, 'ist.create': op_ist_create, 'ist.approve': op_ist_approve, 'ist.reject': op_ist_reject, 
       'ist.cancel': op_ist_cancel, 'ck.receive': op_central_receive, 'ck.fill': op_central_fill, 'ck.discard': op_central_discard,
       'calibration.apply': op_calibration_apply, 'calibration.revert': op_calibration_revert}


def run_op(conn, user, params, op):
    """Gửi lại cùng opId (do mất mạng giữa chừng) trả kết quả cũ, không ghi lần hai."""
    if not isinstance(op, dict) or op.get('type') not in OPS:
        raise ApiError(400, 'Thao tác không hợp lệ.')
    op_id = op.get('opId')
    if not isinstance(op_id, str) or not re.fullmatch(r'[A-Za-z0-9-]{8,64}', op_id):
        raise ApiError(400, 'Thiếu mã thao tác.')
    with transaction(conn):
        done = conn.execute('SELECT username, response FROM tbl_ops WHERE op_id = ?', (op_id,)).fetchone()
        if done:
            if done['username'] != user['username']:
                raise ApiError(409, 'Mã thao tác đã được dùng.')
            return json.loads(done['response'])
        res = {'ok': True, **OPS[op['type']](Context(conn, user, params, op))}
        conn.execute('DELETE FROM tbl_ops WHERE created_at < ?', (time.time() - 30 * 86400,))
        conn.execute('INSERT INTO tbl_ops VALUES (?, ?, ?, ?)', (op_id, user['username'], json.dumps(res, ensure_ascii=False), time.time()))
    if op['type'] == 'eod.lock' and DUMP_AFTER_LOCK:
        # Sổ đã khóa xong; sao lưu lỗi thì báo cho người dùng chứ không hoàn tác việc khóa.
        try:
            res['backup'] = dump(conn, f"{op['outletId']}_{op['date']}")
        except Exception:
            traceback.print_exc()
            res['backup'] = None
    return res


# ---------- Đọc ----------
def visible_params(params, user):
    """Giá vốn và lãi chỉ gửi cho quản lý."""
    return params if Access(user, params).manager else {k: v for k, v in params.items() if k not in ('costs', 'menu')}


def catalog(conn, with_cost=True):
    rows = [{'sku': r['item_sku'], 'name': r['item_name'], 'group': r['item_group'], 'type': r['item_type'], 'uom': r['uom'],
             'rate': r['rate_per_pax'], 'baseRate': r['base_rate'], 'substitute': r['substitute'] or '', 'note': r['note'] or '',
             'isInt': bool(r['is_int']), 'isKey': bool(r['is_key']), 'cost': r['cost'], 'pkg': r['pkg'], 'pkgSize': r['pkg_size'],
             'pkgUnit': r['pkg_unit'], 'costSrc': r['cost_src']} for r in conn.execute('SELECT * FROM tbl_items ORDER BY item_group, sort_order')]
    return rows if with_cost else [{k: v for k, v in r.items() if k not in ('cost', 'costSrc')} for r in rows]


def outlet_state(conn, outlet, day, params):
    key = (day, outlet)
    f = conn.execute('SELECT * FROM tbl_daily_forecast WHERE plan_date = ? AND outlet_id = ?', key).fetchone()
    order = conn.execute('SELECT * FROM tbl_ck_orders WHERE plan_date = ? AND outlet_id = ?', key).fetchone()
    lock = conn.execute('SELECT * FROM tbl_eod_locks WHERE plan_date = ? AND outlet_id = ?', key).fetchone()
    last_lock = conn.execute('SELECT MAX(plan_date) d FROM tbl_eod_locks WHERE outlet_id = ?', (outlet,)).fetchone()['d']
    stock = {r['item_sku']: {'opening': 0.0, 'hasOpening': False, 'carried': False, 'received': None, 'receivedVersion': 0,
                             'istIn': 0.0, 'istOut': 0.0, 'sold': None, 'soldVersion': 0, 'soldSource': None, 'count': None, 'countVersion': 0}
             for r in conn.execute('SELECT item_sku FROM tbl_items')}
    for r in conn.execute('SELECT item_sku, SUM(qty) q FROM tbl_stock_moves WHERE outlet_id = ? AND plan_date < ? GROUP BY item_sku', (outlet, day)):
        if r['item_sku'] in stock:
            stock[r['item_sku']].update(opening=round(r['q'], 3), hasOpening=True, carried=True)
    for r in conn.execute('SELECT item_sku, kind, SUM(qty) q FROM tbl_stock_moves WHERE outlet_id = ? AND plan_date = ? GROUP BY item_sku, kind', (outlet, day)):
        s = stock.get(r['item_sku'])
        if s is None:
            continue
        if r['kind'] == 'TON_DAU':
            s.update(opening=round(r['q'], 3), hasOpening=True)
        elif r['kind'] == 'IST_NHAN':
            s['istIn'] = round(r['q'], 3)
        elif r['kind'] == 'IST_XUAT':
            s['istOut'] = round(-r['q'], 3)
    # Lô hàng: expired là phần tồn đầu ngày đã quá hạn, không tính vào lượng dùng được; lots là các lô đang còn.
    opening, now_lots = lot.day_lots(conn, outlet, day)
    for it in conn.execute('SELECT item_sku, item_group FROM tbl_items'):
        sku, shelf = it['item_sku'], lot.shelf_days(it, params)
        stock[sku].update(expired=lot.expired_qty(opening.get(sku, {}), shelf, day), lots=lot.describe(now_lots.get(sku, {}), shelf, day, params))
    # Số khách đặt đã nhập cho 7 ngày tới, để đặt hàng tới lần giao sau.
    until = shift_day(day, 7)
    ahead = {r['plan_date']: booking_of(r)
             for r in conn.execute('SELECT * FROM tbl_daily_forecast WHERE outlet_id = ? AND plan_date > ? AND plan_date <= ?', (outlet, day, until))}
    lines = {}
    for r in conn.execute('SELECT * FROM tbl_ck_order_lines WHERE plan_date = ? AND outlet_id = ?', key):
        lines[r['item_sku']] = {'packages': r['packages'], 'custom': bool(r['is_custom']), 'by': r['updated_by'], 'version': r['version']}
        if r['item_sku'] in stock:
            stock[r['item_sku']].update(received=r['received_qty'], receivedVersion=r['received_version'])
    for r in conn.execute('SELECT * FROM tbl_receipts WHERE plan_date = ? AND outlet_id = ?', key):
        stock[r['item_sku']].update(received=r['qty'], receivedVersion=r['version'])
    for r in conn.execute('SELECT * FROM tbl_consumption WHERE plan_date = ? AND outlet_id = ?', key):
        stock[r['item_sku']].update(sold=r['qty'], soldVersion=r['version'], soldSource=r['source'])
    for r in conn.execute('SELECT * FROM tbl_eod_counts WHERE plan_date = ? AND outlet_id = ?', key):
        stock[r['item_sku']].update(count=r['actual_qty'], countVersion=r['version'])
    # Nhân viên không nhận giá vốn, nên máy chủ đánh giá chênh lệch để mọi người thấy cùng một kết quả.
    for r in conn.execute('SELECT item_sku, cost, is_int FROM tbl_items WHERE is_key = 1'):
        s = stock[r['item_sku']]
        if s['hasOpening'] and s['sold'] is not None and s['count'] is not None:
            diff = s['count'] - (s['opening'] + (s['received'] or 0) + s['istIn'] - s['istOut'] - s['sold'])
            s['varianceOk'] = not r['is_int'] and abs(fc.round_half_up(round(diff, 3) * r['cost'])) <= params['stockPolicy']['varianceOkVnd']
    return {
        'forecast': {**booking_of(f), 'actualPax': f and f['actual_pax'], 'version': f['version'] if f else 0},
        'overrides': {r['item_sku']: {'p1': r['phase1_qty'], 'p2': r['phase2_qty'], 'formulaTotal': r['system_qty'], 'by': r['adjusted_by'],
                                      'version': r['version']}
                      for r in conn.execute('SELECT * FROM tbl_forecast_details WHERE plan_date = ? AND outlet_id = ?', key)},
        'order': {'status': order['status'] if order else 'DRAFT', 'poCode': order and order['po_code'], 'sentAt': order and order['sent_at'],
                  'sentBy': order and order['sent_by'], 'lines': lines},
        'stock': stock, 'ahead': ahead,
        'eod': {'locked': bool(lock), 'lockedBy': lock and lock['locked_by'], 'lockedAt': lock and lock['locked_at'],
                'closed': bool(last_lock and last_lock >= day), 'previousOpen': previous_open(conn, outlet, day)}}


def revision(conn):
    """Mọi thao tác ghi đều có dòng nhật ký, nên số dòng cuối đổi nghĩa là có số liệu mới."""
    return conn.execute('SELECT COALESCE(MAX(log_id), 0) FROM tbl_audit_log').fetchone()[0]


def ist_waiting(conn, access):
    """Phiếu còn hiệu lực đang chờ người này duyệt."""
    if not access.manager:
        return []
    rows = conn.execute("SELECT ist_id, plan_date, lender_id, borrower_id, approved_by, borrower_approved_by FROM tbl_ist WHERE status = 'PENDING' AND plan_date >= ? ORDER BY ist_id", (today(),))
    return [{'id': r['ist_id'], 'date': r['plan_date']} for r in rows
            if access.chain or (r['lender_id'] == access.user['outlet'] and not r['approved_by'])
            or (r['borrower_id'] == access.user['outlet'] and not r['borrower_approved_by'])]


def get_state(conn, user, params, day):
    day = clean_date(day)
    access = Access(user, params)
    rev = revision(conn)  # đọc trước số liệu: có ghi chen giữa thì trình duyệt chỉ tải lại thêm một lần
    visible = [b for b in BRANCHES if access.can_read(b)]
    ist = [{'id': r['ist_id'], 'lender': r['lender_id'], 'borrower': r['borrower_id'], 'sku': r['item_sku'], 'item': r['item_name'],
            'qty': r['qty'], 'uom': r['uom'], 'urgency': r['urgency'], 'reason': r['reason'], 'status': 'EXPIRED' if ist_expired(r) else r['status'], 'by': r['created_by'],
            'at': r['created_at'], 'closedBy': r['closed_by'], 'closedAt': r['closed_at'],
            'approvedBy': r['approved_by'], 'approvedAt': r['approved_at'],
            'borrowerApprovedBy': r['borrower_approved_by'], 'borrowerApprovedAt': r['borrower_approved_at']}
           for r in conn.execute('SELECT t.*, i.item_name, i.uom FROM tbl_ist t JOIN tbl_items i USING (item_sku) WHERE plan_date = ? '
                                 'ORDER BY ist_id DESC', (day,)) if r['lender_id'] in visible or r['borrower_id'] in visible]
    return {'ok': True, 'date': day, 'rev': rev, 'istWaiting': ist_waiting(conn, access), 'today': today(), 'serverTime': clock().strftime('%H:%M:%S'),
            'outlets': {b: outlet_state(conn, b, day, params) for b in visible}, 'ist': ist,
            'ck': central_state(conn, day, params)}


AUDIT_LIMIT = 1000


def audit_rows(conn, user, params, day, outlet=None):
    """Thao tác ghi trong ngày `day` hoặc cho số liệu của ngày đó. Quản lý chi nhánh chỉ thấy chi nhánh mình và thay đổi chung."""
    day, access = clean_date(day), Access(user, params)
    access.need_manager()
    if not (access.chain or user['outlet'] == 'CK'):
        outlet = user['outlet']
    elif outlet is not None:
        clean_branch(outlet)

    def value(text):
        try:
            return json.loads(text)
        except (TypeError, ValueError):
            return text
    rows = [r for r in conn.execute('SELECT * FROM tbl_audit_log WHERE (plan_date = ? OR (at >= ? AND at < ?)) AND (outlet_id IS NULL OR ? OR outlet_id = ?) '
                                    'ORDER BY log_id DESC LIMIT ?', (day, day, shift_day(day, 1), outlet is None, outlet, AUDIT_LIMIT + 1))]
    return {'ok': True, 'more': len(rows) > AUDIT_LIMIT,
            'rows': [{'at': r['at'], 'user': r['username'], 'action': r['action'], 'date': r['plan_date'], 'outlet': r['outlet_id'], 'sku': r['item_sku'],
                      'old': value(r['old_value']), 'new': value(r['new_value']), 'reason': r['reason']} for r in rows[:AUDIT_LIMIT]]}
