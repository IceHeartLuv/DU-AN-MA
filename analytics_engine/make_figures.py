# -*- coding: utf-8 -*-
"""Vẽ lại toàn bộ hình trong docs/figures/ từ data/, config/ và docs/results/.

  python analytics_engine/make_figures.py

Chạy backtest_defrost.py trước nếu data/ hoặc tham số thay đổi. Mọi số vận hành là dữ liệu mô phỏng.
"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

import december_data as dd  # noqa: E402

fc = dd.fc
FIG_DIR = os.path.join(dd.BASE_DIR, 'docs', 'figures')
SEPT = os.path.join(dd.BASE_DIR, 'data', 'He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx')
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'

plt.rcParams.update({
    'font.family': ['Segoe UI', 'Arial', 'DejaVu Sans'], 'font.size': 10, 'axes.unicode_minus': False,
    'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.edgecolor': AXIS,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .8,
    'axes.axisbelow': True, 'axes.titlesize': 11.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
    'axes.titlecolor': INK, 'legend.frameon': False, 'legend.labelcolor': INK, 'lines.linewidth': 2,
})


def num(x, digits=1):
    return f'{x:,.{digits}f}'.replace(',', ' ').replace('.', ',')


def save(fig, name, note=None):
    if note:
        fig.text(.01, .005, note, fontsize=8.5, color=INK2)
    fig.savefig(os.path.join(FIG_DIR, name), dpi=200, facecolor='white')
    plt.close(fig)
    print(name)


def box(ax, x, y, w, h, title, lines, color=BLUE):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=.012', fc='#f9f9f9', ec=AXIS, lw=1))
    ax.add_patch(plt.Rectangle((x, y + .01), .006, h - .02, color=color, lw=0))
    ax.text(x + .018, y + h - .022, title, va='top', fontsize=9.5, weight='bold')
    ax.text(x + .018, y + h - .066, '\n'.join(lines), va='top', fontsize=8.3, color=INK2, linespacing=1.4)


def blank(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis('off')


def arrow(ax, a, b):
    ax.annotate('', b, a, arrowprops={'arrowstyle': '->', 'color': INK2, 'lw': 1.3})


def fig1(params):
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.9), width_ratios=[1.15, 1], layout='constrained')
    blank(ax)
    ax.set_title('A. Kiến trúc hệ thống')
    layers = [('Giao diện web 6 tab', 'forecast.js · inventory.js · sync.js (hàng đợi khi mất mạng) · ui.js'),
              ('Máy chủ HTTP (Python)', 'Đăng nhập, phân quyền theo trạm và chi nhánh, kiểm tra dữ liệu từng thao tác'),
              ('SQLite: sổ giao dịch kho', '19 bảng · tồn kho = tổng giao dịch · nhật ký thay đổi'),
              ('Phân tích (Python)', 'Học hệ số dự báo, backtest rã đông, vẽ hình từ data/')]
    for i, (t, d) in enumerate(layers):
        y = .77 - i * .25
        box(ax, .02, y, .95, .13, t, [d])
        if i:
            ends = [(.5, y + .245), (.5, y + .135)]
            arrow(ax, *(ends if i < 3 else ends[::-1]))  # phân tích ghi params.json cho các tầng trên
    ax.text(.53, .21, 'params.json: tham số dùng chung cho cả ba tầng trên', fontsize=8.3, color=INK2, va='center')
    c = params['capacity']
    cases = [('Ngày thường\nKhu C đóng', 'weekday', c['base']), ('Ngày thường\nKhu C mở', 'weekday', c['full']),
             ('Đoàn từ 30\nkhách', 'weekdayLargeGroup', c['full']), ('Cuối tuần', 'weekend', c['full']),
             ('Ngày lễ', 'holiday', c['full'])]
    x = np.arange(len(cases))
    seat = [fc.round_half_up(a['seats'] * c['turnRate'][k]) for _, k, a in cases]
    table = [int(c['paxPerTable'] * fc.round_half_up(a['tables'] * c['turnRate'][k]) + 1e-9) for _, k, a in cases]
    for off, v, color, label in ((-.19, seat, BLUE, 'Trần theo ghế'), (.19, table, ORANGE, 'Trần theo bàn (được dùng, vì thấp hơn)')):
        ax2.bar(x + off, v, .35, color=color, label=label)
        for i, n in enumerate(v):
            ax2.text(i + off, n + 4, n, ha='center', fontsize=9)
    ax2.set_xticks(x, [t for t, _, _ in cases], fontsize=8.8)
    ax2.set(title='B. Trần khách mỗi ngày của một chi nhánh', ylabel='Khách', ylim=(0, 400))
    ax2.grid(axis='x', visible=False)
    ax2.legend(loc='upper left')
    save(fig, 'fig1_architecture_zoning.png')


def fig2():
    fig, ax = plt.subplots(figsize=(12.5, 6.4), layout='constrained')
    blank(ax)
    ax.set_title('Cơ sở dữ liệu 19 bảng (server/database.py)')
    cols = [('Danh mục', [('tbl_outlets', ['4 chi nhánh và Bếp Trung Tâm']),
                               ('tbl_items', ['167 mã, định mức, giá vốn, quy cách']),
                               ('tbl_calibrations', ['định mức cũ → mới, số mẫu']),
                               ('tbl_calibration_samples', ['mỗi mẫu chỉ được dùng một lần'])]),
            ('Kế hoạch và đặt hàng', [('tbl_daily_forecast', ['khách đặt sáng, 15h, đoàn, thực tế']),
                                            ('tbl_forecast_details', ['số bếp trưởng sửa: pha 1, pha 2']),
                                            ('tbl_ck_orders', ['trạng thái đơn theo ngày, chi nhánh']),
                                            ('tbl_ck_order_lines', ['số kiện đặt; lượng nhận ghi riêng'])]),
            ('Kho', [('tbl_stock_moves · tbl_lot_marks', ['SỔ GIAO DỊCH: tồn = tổng qty; mốc lô']),
                             ('tbl_consumption · tbl_receipts', ['lượng dùng thật; nhận hàng ngoài 15 mã']),
                             ('tbl_ist', ['phiếu vay mượn, trạng thái']),
                             ('tbl_eod_counts · tbl_eod_locks', ['số đếm 22h30; khóa sổ từng chi nhánh'])]),
            ('Tài khoản và kiểm soát', [('tbl_users', ['mật khẩu băm PBKDF2, trạm, chi nhánh']),
                                                   ('tbl_sessions', ['phiên đăng nhập có hạn']),
                                                   ('tbl_ops', ['mã thao tác, chống gửi lặp']),
                                                   ('tbl_audit_log', ['ai, lúc nào, số cũ → số mới, lý do'])])]
    for c, (head, tables) in enumerate(cols):
        x = .01 + c * .25
        ax.text(x, .95, head, fontsize=11, weight='bold')
        for r, (t, lines) in enumerate(tables):
            box(ax, x, .77 - r * .2, .215, .14, t, lines)
    # Bốn bảng chứng từ cùng ghi vào sổ giao dịch.
    for y in (.64, .44, .24):
        ax.plot([.725, .738], [y, y], color=INK2, lw=1.3)
    ax.plot([.738, .738], [.24, .84], color=INK2, lw=1.3)
    arrow(ax, (.738, .84), (.7255, .84))
    ax.plot([.475, .49, .49], [.24, .24, .84], color=INK2, lw=1.3)
    arrow(ax, (.49, .84), (.508, .84))
    ax.text(.01, .06, 'Nhận hàng, lượng dùng, vay mượn và chênh lệch kiểm kê đều được ghi thành dòng trong tbl_stock_moves (mũi tên). '
                      'Tồn đầu ngày mai là số đếm đã khóa của hôm nay.', fontsize=9, color=INK2)
    save(fig, 'fig2_erd_database.png')


def fig3(res):
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.9), layout='constrained')
    fig.get_layout_engine().set(rect=(0, .04, 1, .96))
    names = ['Cố định mức cao\n(P95)', 'Cố định mức\ntrung bình', '1 pha, theo\ndự báo sáng', '2 pha 75/25\n(đang dùng)']
    rows = list(res['ngay_thuong_va_cuoi_tuan'].values())
    x = np.arange(4)
    for off, key, color, label in ((-.19, 'du_kg', BLUE, 'Dư (kg)'), (.19, 'thieu_kg', ORANGE, 'Thiếu (kg)')):
        ax.bar(x + off, [r[key] for r in rows], .35, color=color, label=label)
        for i, r in enumerate(rows):
            ax.text(i + off, r[key] + 14, num(r[key]), ha='center', fontsize=9)
    ax.set_xticks(x, names, fontsize=9)
    ax.set(title='A. Thịt dư và thiếu theo cách rã đông', ylabel='kg, cộng 48 ngày-chi nhánh', ylim=(0, 1150))
    ax.grid(axis='x', visible=False)
    ax.legend(loc='upper right')
    g = res['do_nhay_muc_dem']
    b = [r['buffer'] * 100 for r in g]
    for key, color, label in (('du_kg', BLUE, 'Dư (kg)'), ('thieu_kg', ORANGE, 'Thiếu (kg)')):
        ax2.plot(b, [r[key] for r in g], '-o', ms=6, color=color, label=label)
    for r in g:
        ax2.text(r['buffer'] * 100, r['du_kg'] + 14, f"{r['luot_thieu']}/48", ha='center', fontsize=8.8)
    ax2.axvline(res['muc_dem'] * 100, color=INK2, lw=1, ls='--')
    ax2.text(res['muc_dem'] * 100 + .2, 20, 'mức đang dùng', fontsize=8.8, color=INK2)
    ax2.set(title='B. Đổi mức đệm (nhãn: số lượt thiếu)', xlabel='Mức đệm trên dự báo (%)', ylabel='kg', ylim=(-8, 430))
    ax2.legend(loc='upper left')
    save(fig, 'fig3_defrost_backtest.png', 'Dữ liệu mô phỏng 17–31/12/2026, 4 chi nhánh, không tính ngày lễ. Dự báo mỗi ngày chỉ học từ các ngày trước.')


def calibration_demo(params):
    """Một lần hiệu chỉnh bằng cả tháng 12, đúng quy tắc của app."""
    eod = dd.csv('5_kiem_ke_cuoi_ca_eod')
    pax = dd.csv('1_khach_dat_va_vang_lai').set_index(dd.KEY).Actual_Total_Pax
    items = pd.read_excel(os.path.join(dd.BASE_DIR, 'data', 'Danh_Muc_NVL_Chuan_ERP.xlsx'), dtype={'sku': str}).set_index('sku')
    c, out = params['calibration'], []
    for sku, name in (('35001769', 'Rẻ sườn bò'), ('10001139', 'Má heo'), ('35001491', 'Lõi vai bò'), ('35001994', 'Ba chỉ heo')):
        g = eod[eod.SKU.astype(str) == sku]
        base = float(items.rate_per_pax[sku])
        seen = g.POS_Sold.sum() / sum(pax[(d, o)] for d, o in zip(g.Date, g.Outlet_ID))
        step = max(-c['maxStep'], min(c['maxStep'], c['alpha'] * (seen - base) / base))
        out.append((name, base * 1000, seen * 1000, base * (1 + step) * 1000))
    return out


def fig4(params):
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.1), layout='constrained')
    fig.get_layout_engine().set(rect=(0, .04, 1, .96))
    m = pd.read_excel(SEPT, sheet_name='Menu_Engineering')
    q, cm = m.Total_Qty_Sold, m.Profit_Per_Dish_VND / 1000
    ax.scatter(q, cm, s=55, color=BLUE, edgecolor='white', linewidth=1.5, zorder=3)
    ax.axvline(q.mean(), color=INK2, lw=1, ls='--')
    ax.axhline(cm.mean(), color=INK2, lw=1, ls='--')
    label = {'Lõi vai bò nướng tươi': 'Lõi vai bò', 'Sườn non bò Mỹ LA (có xương)': 'Sườn non bò LA', 'Dẻ sườn bò xốt Galbi': 'Dẻ sườn Galbi',
             'Tôm nướng GoGi bơ tỏi': 'Tôm bơ tỏi', 'Đùi gà ướp xốt GoGi': 'Đùi gà'}
    for n, x, y in zip(m.Dish_Name, q, cm):
        if n in label:
            left = x > 2000
            dy = -3 if n.startswith(('Dẻ', 'Tôm')) else 0
            ax.text(x + (-45 if left else 45), y + dy, label[n], ha='right' if left else 'left', va='center', fontsize=8.8)
    for x, y, t, ha in ((1130, 85, 'PUZZLE', 'left'), (3120, 85, 'STAR', 'right'), (1130, 13, 'DOG', 'left'), (3120, 13, 'PLOWHORSE', 'right')):
        ax.text(x, y, t, ha=ha, va='center', fontsize=9.5, weight='bold', color=INK2)
    ax.set(title='A. Ma trận thực đơn, 15 món', xlabel='Số đĩa bán trong 30 ngày', ylabel='Lãi gộp mỗi đĩa (nghìn đồng)',
           xlim=(1100, 3150), ylim=(8, 90))
    demo = calibration_demo(params)
    x = np.arange(len(demo))
    for off, k, color, lab in ((-.27, 1, BLUE, 'Đang dùng'), (0, 2, ORANGE, 'Quan sát'), (.27, 3, AQUA, 'Đề xuất')):
        ax2.bar(x + off, [d[k] for d in demo], .25, color=color, label=lab)
        for i, d in enumerate(demo):
            ax2.text(i + off, d[k] + .8, num(d[k]), ha='center', fontsize=8.5)
    ax2.set_xticks(x, [d[0] for d in demo])
    ax2.set(title='B. Hiệu chỉnh định mức (α = 0,30; tối đa ±10%)', ylabel='gam mỗi khách', ylim=(0, max(max(d[1:]) for d in demo) * 1.2))
    ax2.grid(axis='x', visible=False)
    ax2.legend(loc='upper right', ncols=3)
    save(fig, 'fig4_menu_calibration.png', 'Dữ liệu mô phỏng: A từ bộ 30 ngày tháng 9, B từ tháng 12/2026. Đường đứt là trung bình.')
    return demo


def z_value(p):
    from statistics import NormalDist
    return NormalDist().inv_cdf(p)


def fig5(params):
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.6), layout='constrained')
    fig.get_layout_engine().set(rect=(0, .025, 1, .975))
    (a, b), (c, d) = axes
    days = (('2026-12-15', 'Ngày thường', BLUE), ('2026-12-19', 'Cuối tuần', ORANGE), ('2026-12-24', 'Ngày lễ', AQUA))
    xs = list(range(0, 101))
    for day, name, color in days:
        ys = [fc.forecast_pax(day, x, 0, params)['pax'] for x in xs]
        a.plot(xs, ys, color=color, label=name)
    a.set(title='1. Khách dự báo theo khách đặt lẻ', xlabel='Khách đặt lẻ', ylabel='Khách cả ngày', ylim=(0, 260))
    a.legend(loc='lower right')
    gs = list(range(0, 101))
    r = [fc.forecast_pax('2026-12-15', 45, g, params) for g in gs]
    b.plot(gs, [v['maxPax'] for v in r], color=ORANGE, drawstyle='steps-post', label='Trần khách')
    b.plot(gs, [v['pax'] for v in r], color=BLUE, label='Khách dự báo (đặt lẻ 45)')
    b.set(title='2. Khách đoàn mở Khu C và nâng trần (ngày thường)', xlabel='Khách đoàn', ylabel='Khách', ylim=(0, 250))
    b.legend(loc='lower right')
    inv = pd.read_excel(SEPT, sheet_name='Inventory_ROP_EOQ').set_index('Item_ID').loc['NL-01']
    daily = pd.read_excel(SEPT, sheet_name='Daily_Sales_Fact').Total_Charcoal_kg
    levels = np.array([.85, .90, .95, .975, .99])
    for lead, color in ((1, BLUE), (2, ORANGE), (3, AQUA)):
        y = [daily.mean() * lead + z_value(p) * np.sqrt(lead) * daily.std() for p in levels]
        c.plot(levels * 100, y, '-o', ms=6, color=color, label=f'Giao trong {lead} ngày')
        c.text(99.25, y[-1], num(y[-1], 0), va='center', fontsize=9)
    c.set(title='3. Điểm đặt lại than theo mức phục vụ (tham khảo)', xlabel='Mức phục vụ (%)', ylabel='kg', ylim=(0, 185), xlim=(84.5, 100.2))
    c.legend(loc='upper left', ncols=3, fontsize=9)
    assert abs(daily.mean() - inv.Avg_Daily_Demand) < .2
    rng = np.random.default_rng(1)
    obs = 78.0 + rng.normal(0, 4, 12)
    for alpha, color in ((.1, BLUE), (.3, ORANGE), (.7, AQUA)):
        v = [63.2]
        for o in obs:
            v.append((1 - alpha) * v[-1] + alpha * o)
        d.plot(range(13), v, '-o', ms=5, color=color, label='α = ' + num(alpha))
    d.axhline(78, color=INK2, lw=1, ls='--')
    d.text(-.4, 78.3, 'mức mới', fontsize=8.8, color=INK2, va='bottom')
    d.set(title='4. Tốc độ bám mức mới theo α (ví dụ giả lập)', xlabel='Lần cập nhật', ylabel='gam mỗi khách', ylim=(60, 86))
    d.legend(loc='lower right')
    save(fig, 'fig5_sensitivity_analysis.png', 'Hình 1–2: tham số học từ dữ liệu mô phỏng tháng 12/2026. Hình 3: bộ mô phỏng tháng 9; app không dùng ROP. Hình 4: số giả lập, không có giới hạn ±10%.')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    params = fc.load_params()
    with open(os.path.join(dd.RESULT_DIR, 'backtest_defrost.json'), encoding='utf-8') as f:
        res = json.load(f)
    fig1(params)
    fig2()
    fig3(res)
    for row in fig4(params):
        print('  ', row[0], [round(v, 1) for v in row[1:]])
    fig5(params)


if __name__ == '__main__':
    main()
