# -*- coding: utf-8 -*-
"""Danh mục, giá vốn, quy cách, hạn dùng và thực đơn của app phải khớp các file Excel gốc trong data/."""
import json
import os
import re

import openpyxl
import pytest

import database

BOM = 'Bang_BOM_Chi_Tiet_ALC_BF.xlsx'
DRINK, SUPPLY = 'Danh_Muc_Do_Uong_Lon_Chai_Tuoi.xlsx', 'Danh_Muc_Vat_Tu_Phi_Thuc_Pham.xlsx'
MASTER, SYSTEM = 'Danh_Muc_NVL_Chuan_ERP.xlsx', 'He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx'
FAKE = 'giả định'


def sheet(name, tab=None, first=4):
    wb = openpyxl.load_workbook(os.path.join(database.DATA_DIR, name), data_only=True)
    return list((wb[tab] if tab else wb.worksheets[0]).iter_rows(min_row=first, values_only=True))


@pytest.fixture
def items(db):
    return {r['item_sku']: r for r in db.execute('SELECT * FROM tbl_items')}


def test_moi_ma_co_gia_von_quy_cach_va_nguon(items):
    assert len(items) == 167
    for sku, r in items.items():
        assert r['cost'] > 0 and r['pkg_size'] > 0 and r['pkg'] and r['pkg_unit'] and r['cost_src'], sku
        assert not r['is_int'] or r['pkg_size'] == int(r['pkg_size']), sku
    assert sum(r['is_key'] for r in items.values()) == 15


def test_danh_muc_khop_file_goc(items):
    rows = {str(r[2]): r for r in sheet(MASTER, first=2) if r[2]}
    assert set(rows) == set(items) - {'NVL-BO-01'}
    for sku, r in rows.items():
        it = items[sku]
        assert (it['item_name'], it['item_group'], it['uom'], it['base_rate']) == (r[3], r[1], r[5], r[6] or 0), sku


def test_gia_do_uong_va_vat_tu_khop_file_goc(items):
    drinks = {r[2]: r for r in sheet(DRINK) if r[2] in items}
    supplies = {r[2]: r for r in sheet(SUPPLY) if r[2] in items}
    assert set(drinks) | set(supplies) == {s for s in items if re.match(r'(DU|NL|HC|DC|BB|BT)-', s)}
    for sku, r in {**drinks, **supplies}.items():
        assert items[sku]['cost'] == (round(r[6] / 30) if sku == 'BB-04' else r[6]), sku  # BB-04: file ghi giá thùng 30 gói
        assert items[sku]['cost_src'] != FAKE, sku
        pack = re.match(r'(?:Thùng|Túi|Can)(?: carton| công nghiệp)? (\d+)', r[4])
        if pack:
            assert items[sku]['pkg_size'] == int(pack[1]), sku


def test_gia_thit_va_xot_khop_file_goc(items):
    bom = {r[0]: r for r in sheet(BOM) if isinstance(r[0], int)}
    seen = 0
    for sku, it in items.items():
        m = re.fullmatch(re.escape(BOM) + r', món (\d+)', it['cost_src'])
        if m:
            seen += 1
            assert it['cost'] == bom[int(m[1])][4], sku
    assert seen >= 20
    stock = {r[3]: r[7] for r in sheet(SYSTEM, 'Kiem_Ke_Cuoi_Ngay_EOD_4CN', 2)}
    assert items['35002968']['cost'] == stock['SOT-GALBI']
    assert items['35000042']['cost'] == items['35000051']['cost'] == stock['SOT-GOCHU']
    soup = [r for r in sheet(BOM, 'Cong_Thuc_Sot_Kho_Tong') if r[1] == 'Cốt canh Kimchi']
    assert items['35002372']['cost'] == pytest.approx(sum(r[3] * r[5] for r in soup))


def test_han_dung_xot_khop_file_goc(params):
    days = {r[1]: int(re.match(r'(\d+) ngày', r[7])[1]) for r in sheet(BOM, 'Cong_Thuc_Sot_Kho_Tong') if r[7] and re.match(r'\d+ ngày', r[7])}
    skus = params['shelfLife']['skus']
    assert skus['35002372'] == days['Cốt canh Kimchi'] == 14
    assert skus['35002968'] == days['Sốt nướng Galbi'] == 21
    assert skus['35000042'] == skus['35000051'] == days['Sốt cay Gochujang'] == 30


def test_mon_nuong_khop_bom():
    """Tên, định lượng, hao hụt, tiền xốt của món nướng ở Tab 5. Tiền xốt trong BOM là công thức nên đọc bản chưa tính."""
    ws = openpyxl.load_workbook(os.path.join(database.DATA_DIR, BOM)).worksheets[0]
    bom = {}
    for r in ws.iter_rows(min_row=4, values_only=True):
        if isinstance(r[0], int):
            bom[r[2]] = (r[6], r[5], round(r[9] / 1000 * int(re.search(r'\*(\d+),', r[10])[1])))
    with open(os.path.join(database.ROOT_DIR, 'frontend', 'inventory.js'), encoding='utf-8') as f:
        dishes = re.findall(r"\['([\w-]+)', '([^']+)', (\d+), 'đĩa \(150g\)', \d+, [\d.]+, ([\d.]+), (\d+)\]", f.read())
    assert len(dishes) == 7
    for _, name, gram, waste, sauce in dishes:
        assert (int(gram), float(waste), int(sauce)) == bom[name], name


def test_gia_moi_thay_gia_cu_khi_mo_lai_csdl(tmp_path):
    path = str(tmp_path / 'a.db')
    database.init_db(path)
    conn = database.connect(path)
    conn.execute("UPDATE tbl_items SET cost = NULL, pkg_size = NULL WHERE item_sku = 'DU-01'")
    conn.close()
    database.init_db(path)
    conn = database.connect(path)
    with open(os.path.join(database.CONFIG_DIR, 'item_costs.json'), encoding='utf-8') as f:
        want = json.load(f)['items']['DU-01']
    assert list(conn.execute("SELECT cost, pkg, pkg_size, pkg_unit, cost_src FROM tbl_items WHERE item_sku = 'DU-01'").fetchone()) == want
    conn.close()
