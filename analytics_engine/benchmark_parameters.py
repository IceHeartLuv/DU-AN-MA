# -*- coding: utf-8 -*-
"""Đối chiếu tham số bản cũ và config/params.json với hai bộ dữ liệu mô phỏng trong data/.

  python analytics_engine/benchmark_parameters.py

Tỷ lệ rã đông và mức đệm: xem backtest_defrost.py.
"""
import sys

import numpy as np
import pandas as pd

import make_figures as mf

ALPHAS = np.array([.05, .10, .15, .20, .25, .30, .35, .40, .50, .60, .70, .80])


def compare(params):
    s = pd.read_excel(mf.SEPT, sheet_name='Daily_Sales_Fact')
    pax_table = s.Total_Pax.sum() / s.Total_Tables.sum()
    meat = s.Total_Meat_Raw_kg.sum() / s.Total_Pax.sum()
    coal = s.Total_Charcoal_kg.sum() / s.Total_Pax.sum()
    return [('Khách mỗi lượt bàn', 4.2, params['capacity']['paxPerTable'], pax_table),
            ('Thịt mỗi khách (kg)', .56, params['forecast']['meatPerPax'], meat),
            ('Than mỗi khách (kg)', .18, .125, coal)]


def alpha_rmse(runs=2000):
    """Mức tiêu hao nhảy 63,2 -> 75 g ở lần 10, nhiễu 4 g; trung bình nhiều lần giả lập."""
    truth = np.array([63.2] * 10 + [75.0] * 20)
    obs = truth + np.random.default_rng(1).normal(0, 4, (runs, 30))
    out = []
    for a in ALPHAS:
        pred, err = np.full(runs, 63.2), []
        for t in range(30):
            err.append(pred - truth[t])
            pred = (1 - a) * pred + a * obs[:, t]
        out.append(float(np.sqrt(np.mean(np.square(err)))))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rows, rmse = compare(mf.fc.load_params()), alpha_rmse()
    for name, old, new, data in rows:
        print(f'{name}: cũ {old} ({old / data - 1:+.1%}), đang dùng {new} ({new / data - 1:+.1%}), dữ liệu {data:.4f}')
    print('RMSE theo α:', {float(a): round(e, 2) for a, e in zip(ALPHAS, rmse)})
    fig, (ax, ax2) = mf.plt.subplots(1, 2, figsize=(12.5, 4.6), layout='constrained')
    fig.get_layout_engine().set(rect=(0, .04, 1, .96))
    x = np.arange(len(rows))
    for off, k, color, label in ((-.19, 1, mf.BLUE, 'Bản cũ'), (.19, 2, mf.ORANGE, 'Đang dùng')):
        v = [(r[k] / r[3] - 1) * 100 for r in rows]
        ax.bar(x + off, v, .35, color=color, label=label)
        for i, n in enumerate(v):
            ax.text(i + off, max(n, 0) + 1, ('+' if n >= 0 else '−') + mf.num(abs(n)) + '%', ha='center', fontsize=9)
    ax.axhline(0, color=mf.AXIS, lw=1)
    ax.set_xticks(x, [r[0] for r in rows])
    ax.set(title='A. Tham số lệch bao nhiêu so với dữ liệu tháng 9', ylabel='% lệch', ylim=(-4, 52))
    ax.grid(axis='x', visible=False)
    ax.legend(loc='upper left')
    ax2.plot(ALPHAS, rmse, '-o', ms=6, color=mf.BLUE)
    i = int(np.where(ALPHAS == .30)[0][0])
    ax2.annotate(f'α = 0,30: {mf.num(rmse[i], 2)} g', (.30, rmse[i]), (.33, rmse[i] + 1.1), fontsize=9.5,
                 arrowprops={'arrowstyle': '-', 'color': mf.INK2})
    ax2.set(title='B. Sai số khi định mức thật thay đổi (ví dụ giả lập)', xlabel='Hệ số san bằng α', ylabel='RMSE (gam mỗi khách)',
            ylim=(0, max(rmse) * 1.1))
    mf.save(fig, 'fig6_parameter_benchmark.png', 'A: bộ mô phỏng 30 ngày tháng 9. B: trung bình 2 000 lần giả lập, mức tiêu hao nhảy từ 63,2 lên 75 g.')


if __name__ == '__main__':
    main()
