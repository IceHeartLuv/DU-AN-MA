const test = require('node:test');
const assert = require('node:assert');
const { Queue, overlay } = require('../frontend/sync.js');
const Inventory = require('../frontend/inventory.js');
const Format = require('../frontend/format.js');
const params = require('../config/params.json');

class Store {
    constructor() { this.m = new Map(); }
    get length() { return this.m.size; }
    key(i) { return [...this.m.keys()][i]; }
    getItem(k) { return this.m.has(k) ? this.m.get(k) : null; }
    setItem(k, v) { this.m.set(k, String(v)); }
    removeItem(k) { this.m.delete(k); }
}
const count = (qty, sku = 'A', baseVersion = 0) => ({ type: 'count.set', date: '2026-12-01', outletId: 'CN1', sku, qty, baseVersion });

test('mất mạng: bản sửa còn nguyên và được gửi khi có mạng, kể cả sau khi tải lại trang', async () => {
    const store = new Store();
    const q = new Queue(store, 'a', async () => { throw new Error('offline'); });
    q.add(count(5)); q.add(count(6)); q.add(count(1, 'B'));
    assert.equal((await q.flush()).online, false);
    assert.deepEqual(q.ops().map(o => o.qty), [6, 1]);
    const sent = [];
    const q2 = new Queue(store, 'a', async op => { sent.push(op.qty); return { status: 200, body: { version: 1 } }; });
    assert.equal((await q2.flush()).done.length, 2);
    assert.deepEqual([sent, q2.ops()], [[6, 1], []]);
});

test('sửa tiếp khi lần trước đang gửi: không mất, không tự xung đột', async () => {
    const store = new Store(), seen = [];
    const q = new Queue(store, 'a', async op => {
        seen.push([op.qty, op.baseVersion]);
        if (seen.length === 1) q.add(count(9));
        return { status: 200, body: { version: seen.length } };
    });
    q.add(count(5));
    await q.flush();
    assert.deepEqual(seen, [[5, 0], [9, 1]]);
});

test('bị từ chối thì báo và gửi tiếp; hết phiên thì giữ lại', async () => {
    const q = new Queue(new Store(), 'a', async op => (op.sku === 'A' ? { status: 409, body: { error: 'x' } } : { status: 401, body: {} }));
    q.add(count(5)); q.add(count(1, 'B'));
    const r = await q.flush();
    assert.equal(r.rejected.length, 1);
    assert.ok(r.needLogin);
    assert.equal(q.ops().length, 1);
});

test('hàng đợi của người này không gửi bằng tài khoản người khác', () => {
    const store = new Store();
    new Queue(store, 'a').add(count(5));
    assert.equal(new Queue(store, 'b').ops().length, 0);
});

test('gửi lại dùng đúng mã cũ', async () => {
    const ids = [];
    const q = new Queue(new Store(), 'a', async op => { ids.push(op.opId); if (ids.length === 1) throw new Error(); return { status: 200, body: {} }; });
    q.add({ type: 'ist.create', date: 'x', qty: 1 }); q.add({ type: 'ist.create', date: 'x', qty: 1 });
    await q.flush(); await q.flush();
    assert.equal(ids.length, 2);
    assert.equal(ids[0], ids[1]);
});

test('đắp thao tác chờ gửi không sửa dữ liệu gốc', () => {
    const base = { date: '2026-12-01', outlets: { CN1: { stock: { A: { count: null } } } } };
    assert.equal(overlay(base, [count(4)]).outlets.CN1.stock.A.count, 4);
    assert.equal(base.outlets.CN1.stock.A.count, null);
});

const beef = { sku: 'NVL-BO-01', group: 'THỊT BÒ SƠ CHẾ', rate: 0.05, isInt: false, cost: 1000, pkgSize: 5 };
const s = { opening: 10, hasOpening: true, received: null, istIn: 0, istOut: 0, sold: null, count: null };

test('thiếu số bán hoặc số đếm thì không có chênh lệch', () => {
    assert.deepEqual(Inventory.eodRow(beef, s), { book: null, diff: null, value: null });
    assert.deepEqual(Inventory.eodRow(beef, { ...s, received: 5, istOut: 2, sold: 6, count: 6.5 }), { book: 7, diff: -0.5, value: -500 });
});

test('chưa có tồn đầu thì không đề xuất đặt; có thì làm tròn lên kiện', () => {
    assert.equal(Inventory.orderRow(beef, 8, { ...s, hasOpening: false }, null, params).packages, null);
    const o = Inventory.orderRow(beef, 8, { ...s, opening: 3 }, null, params);
    assert.equal(o.packages, Math.ceil((8 + o.safety - 3) / 5));
    assert.ok(Object.is(Inventory.orderRow(beef, 8, { ...s, opening: 50 }, null, params).packages, 0));
});

test('pha 2 tính lại theo số đặt lúc 15h, pha 1 giữ nguyên', () => {
    const f = { bookedMorning: 16, bookedAfternoon: null, groupPax: 0 };
    const a = Inventory.kitchenRow(beef, Inventory.outletForecast('2026-12-01', f, params), null, params);
    const b = Inventory.kitchenRow(beef, Inventory.outletForecast('2026-12-01', { ...f, bookedAfternoon: 80 }, params), null, params);
    assert.equal(a.p1, b.p1);
    assert.ok(b.p2 > a.p2);
});

test('thoát ký tự và đọc số nhập', () => {
    assert.equal(Format.escapeHtml('<img onerror="x">'), '&lt;img onerror=&quot;x&quot;&gt;');
    assert.deepEqual(['', '1,5', '-3', 'abc', '1.5'].map((t, i) => Format.parseQty(t, i === 4)), [null, 1.5, undefined, undefined, undefined]);
    assert.deepEqual(Format.parseSalesCsv('\uFEFFSKU;Qty\nA;1,5\n'), [{ sku: 'A', text: '1,5' }]);
});
