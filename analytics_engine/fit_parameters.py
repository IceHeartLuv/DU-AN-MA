# -*- coding: utf-8 -*-
"""Tính tham số dự báo từ data/december_2026 rồi ghi vào config/params.json."""
import json
import os

import december_data as dd

fc = dd.fc


def main():
    path = os.path.join(fc.CONFIG_DIR, 'params.json')
    params = fc.load_params(path)
    d = dd.traffic(params)
    params['forecast'] = {'_nguon': 'data/december_2026 (mô phỏng), 01-31/12/2026. Lễ chỉ có 3 ngày: độ tin cậy thấp.',
                          **dd.fit_forecast(d),
                          'meatPerPax': round(float(d.meat_day.sum() / d.Actual_Total_Pax.sum()), 3)}
    eod = dd.csv('5_kiem_ke_cuoi_ca_eod')
    beer = eod[eod.SKU == 'DU-13'].merge(d[dd.KEY + ['cls', 'Group_Booked_Pax', 'Actual_Total_Pax']], on=dd.KEY)
    base = beer[(beer.cls == 'weekday') & (beer.Group_Booked_Pax < 40)]
    base_rate = base.POS_Sold.sum() / base.Actual_Total_Pax.sum()

    def boost(rows):
        return round(float(rows.POS_Sold.sum() / rows.Actual_Total_Pax.sum() / base_rate), 2)
    params['alcohol']['boost'] = {
        'weekday': 1.0, 'weekend': boost(beer[beer.cls == 'weekend']), 'holiday': boost(beer[beer.cls == 'holiday']),
        'largeGroup': boost(beer[(beer.cls == 'weekday') & (beer.Group_Booked_Pax >= 40)]), 'largeGroupMin': 40}
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(params, f, ensure_ascii=False, indent=2)
    print(json.dumps({'forecast': params['forecast'], 'alcohol': params['alcohol']}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
