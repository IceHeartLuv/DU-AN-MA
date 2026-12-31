const test = require('node:test');
const assert = require('node:assert');
const { Queue, overlay } = require('../frontend/sync.js');
const Inventory = require('../frontend/inventory.js');
const Forecast = require('../frontend/forecast.js');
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
    assert.deepEqual(Inventory.eodRow({ ...beef, isKey: true }, s), { book: null, diff: null, value: null, used: null, over: 0 });
    assert.deepEqual(Inventory.eodRow({ ...beef, isKey: true }, { ...s, received: 5, istOut: 2, sold: 6, count: 6.5 }), { book: 7, diff: -0.5, value: -500, used: 6, over: 0 });
});

const daily = { weekly: false, delivers: true, next: '2026-12-02', today: 6, peak: 6, lunch: 2, horizon: 8 };

test('chưa có tồn đầu thì không đề xuất đặt; có thì chỉ đặt phần thiếu, không cộng tồn an toàn', () => {
    assert.equal(Inventory.orderRow(beef, daily, { ...s, hasOpening: false }, null, false, params).packages, null);
    const o = Inventory.orderRow(beef, daily, { ...s, opening: 3 }, null, false, params);
    assert.deepEqual([o.reserve, o.needed, o.packages], [0, 5, 1]);
    assert.ok(Object.is(Inventory.orderRow(beef, daily, { ...s, opening: 50 }, null, false, params).packages, 0));
});

test('mở lại đơn: số máy đề xuất tính lại, số người dùng sửa giữ nguyên', () => {
    const row = (line, sent) => Inventory.orderRow(beef, { ...daily, horizon: 22 }, { ...s, opening: 0 }, line, sent, params);
    const auto = { packages: 2, custom: false, version: 1 }, manual = { packages: 2, custom: true, version: 1 };
    assert.deepEqual([row(auto, true).packages, row(auto, false).packages, row(manual, false).packages], [2, 5, 2]);
    assert.deepEqual([row(auto, false).custom, row(manual, false).custom], [false, true]);
});

test('hàng đã cho mượn được tính vào phần cần đặt', () => {
    assert.equal(Inventory.orderRow(beef, daily, { ...s, opening: 10, istOut: 4 }, null, false, params).needed, 2);
});

test('rau thịt về hàng ngày: đặt đủ hôm nay và ca trưa hôm sau', () => {
    const p = Inventory.supplyPlan(beef, '2027-01-05', 10, () => 20, params);
    const share = params.schedule.lunchShare;
    assert.deepEqual([p.weekly, p.delivers, p.next, p.lunch, p.horizon],
        [false, true, '2027-01-06', Math.round(100 * share) / 10, Math.round(10 * (10 + 20 * share)) / 10]);
});

const coal = { sku: 'NL-01', group: 'NHIÊN LIỆU & CHẤT ĐỐT', isInt: false, cost: 1, pkgSize: 10 };
const beer = { sku: 'DU-13', group: 'ĐỒ UỐNG LON & CHAI', isInt: true, cost: 1, pkgSize: 24 };
test('hàng khô về Thứ Hai: đặt đủ 7 ngày và ca trưa Thứ Hai sau; giữa tuần không đặt', () => {
    const mon = Inventory.supplyPlan(beer, '2027-01-04', 10, () => 10, params), wed = Inventory.supplyPlan(beer, '2027-01-06', 10, () => 10, params);
    const lunch = Math.round(10 * params.schedule.lunchShare);
    assert.deepEqual([mon.delivers, mon.next, mon.horizon], [true, '2027-01-11', 70 + lunch]);
    assert.deepEqual([wed.delivers, wed.next, wed.horizon], [false, '2027-01-11', 50 + lunch]);
    assert.equal(Inventory.orderRow(beer, mon, { ...s, opening: 0 }, null, false, params).packages, Math.ceil((70 + lunch) * 1.2 / 24));  // nhập thêm 20% vào Thứ Hai
    assert.equal(Inventory.orderRow(beer, wed, { ...s, opening: 0 }, null, false, params).packages, 0);
});

test('nhập sớm vài khách đặt cho ngày tới không làm dự báo ngày đó tụt xuống', () => {
    const pax = (b, a = null, g = 0) => Inventory.aheadForecast('2027-01-09', { bookedMorning: b, bookedAfternoon: a, groupPax: g }, params).latest.pax;
    assert.equal(pax(3), pax(null));
    assert.ok(pax(null, null, 30) > pax(null) && pax(3, null, 30) === pax(null, null, 30));
    assert.ok(pax(60) >= pax(30) && pax(60) > pax(null));
});

test('sửa than về 0 ở Tab 1 không làm giảm mức than phải đặt; sửa tăng thì tăng theo', () => {
    const fc = Inventory.outletForecast('2026-12-01', { bookedMorning: null, bookedAfternoon: null, groupPax: 0 }, params);
    const it = { ...coal, rate: 0.125 }, need = o => Inventory.orderDemand(it, Inventory.kitchenRow(it, fc, o, params), params);
    assert.equal(need({ p1: 0, p2: 0 }), need(null));
    assert.ok(need({ p1: 40, p2: 0 }) > need(null));
    const meat = { ...beef, rate: 0.06 };
    assert.equal(Inventory.orderDemand(meat, Inventory.kitchenRow(meat, fc, { p1: 0, p2: 0 }, params), params), 0);
});

test('than có dự trữ theo ngày đông nhất, giữa tuần thiếu thì đề xuất đặt khẩn', () => {
    const mon = Inventory.supplyPlan(coal, '2027-01-04', 10, d => (d === '2027-01-09' ? 30 : 10), params);
    const o = Inventory.orderRow(coal, mon, { ...s, opening: 0 }, null, false, params);
    assert.deepEqual([o.mustStock, o.reserve], [true, 30]);
    const wed = Inventory.supplyPlan(coal, '2027-01-06', 10, () => 10, params);
    assert.equal(Inventory.orderRow(coal, wed, { ...s, opening: 60 }, null, false, params).packages, 0);
    assert.equal(Inventory.orderRow(coal, wed, { ...s, opening: 40 }, null, false, params).packages, 2);
    assert.equal(Inventory.orderRow({ ...beer, sku: 'NL-02', group: coal.group }, mon, s, null, false, params).mustStock, true);
});

test('phân loại thiếu ca trưa, dễ hết, đủ bán, cần upsale', () => {
    const plan = { ...daily, lunch: 3, horizon: 10 };
    const kind = (item, stock, row) => { const x = Inventory.sellStatus(item, { qty: 0, reserve: 0, mustStock: false, ...row }, plan, { ...s, ...stock }, params); return x && x.kind; };
    assert.deepEqual([2, 9.9, 10, 20].map(opening => kind(beef, { opening })), ['LUNCH', 'LOW', 'OK', 'UPSELL']);
    assert.equal(kind(beef, { opening: 2, received: 50 }), 'LUNCH');
    assert.equal(kind({ ...beef, sku: '35002968' }, { opening: 50 }), 'OK');
    assert.equal(kind(beef, { hasOpening: false }), null);
    assert.equal(kind(beef, { opening: 11, received: 9 }), 'UPSELL');
    assert.deepEqual([13, 14].map(opening => kind(coal, { opening }, { reserve: 4, mustStock: true })), ['MUST_LOW', 'MUST_OK']);
});

test('pha 2 tính lại theo số đặt lúc 15h, pha 1 giữ nguyên', () => {
    const f = { bookedMorning: 16, bookedAfternoon: null, groupPax: 0 };
    const a = Inventory.kitchenRow(beef, Inventory.outletForecast('2026-12-01', f, params), null, params);
    const b = Inventory.kitchenRow(beef, Inventory.outletForecast('2026-12-01', { ...f, bookedAfternoon: 80 }, params), null, params);
    assert.equal(a.p1, b.p1);
    assert.ok(b.p2 > a.p2);
});

test('thịt gọi món giữ lạnh: không rã, không đệm, nhu cầu và đơn hàng như cũ', () => {
    const fc = Inventory.outletForecast('2026-12-02', { bookedMorning: 30, bookedAfternoon: 45, groupPax: 0, groupAfternoon: null }, params);
    const base = { group: params.defrost.meatGroups[0], rate: 0.05, isInt: false };
    const buffet = Inventory.kitchenRow({ ...base, sku: 'NVL-BO-01' }, fc, null, params);
    const chilled = Inventory.kitchenRow({ ...base, sku: '35001491' }, fc, null, params);
    assert.deepEqual([buffet.chilled, chilled.chilled], [false, true]);
    assert.ok(buffet.p1 > 0 && buffet.total > buffet.demand);
    assert.deepEqual([chilled.p1, chilled.total, chilled.demand], [0, buffet.demand, buffet.demand]);
    assert.equal(Inventory.kitchenRow({ ...base, sku: '35001491' }, fc, { p1: 0, p2: 9.5 }, params).demand, 9.5);
});

test('danh sách thịt giữ lạnh khớp danh mục: mọi mã ghi "thịt lạnh" hoặc "(ALC)"', () => {
    const items = require('../data/items_data.json').filter(i => params.defrost.meatGroups.includes(i.group));
    const named = items.filter(i => /thịt lạnh|\(ALC\)/i.test(i.name)).map(i => String(i.sku)).sort();
    assert.deepEqual([...params.defrost.chilledSkus].sort(), named);
});

test('khách đoàn báo thêm buổi chiều chỉ làm đổi pha 2', () => {
    const f = { bookedMorning: 16, bookedAfternoon: null, groupPax: 10, groupAfternoon: null };
    const row = (it, x) => Inventory.kitchenRow(it, Inventory.outletForecast('2026-12-01', { ...f, ...x }, params), null, params);
    const can = { ...beer, rate: 0.65 };
    for (const it of [{ ...beef, rate: 0.06, group: params.defrost.meatGroups[0] }, can]) {
        assert.equal(row(it, { groupAfternoon: 50 }).p1, row(it, {}).p1);
        assert.ok(row(it, { groupAfternoon: 50 }).demand > row(it, {}).demand);
        assert.ok(row(it, { groupAfternoon: 0 }).demand < row(it, {}).demand);
    }
});

test('gõ lại đúng số cũ ở Tab 1 không làm đổi nhu cầu; đệm rã đông không tính vào đơn', () => {
    const it = { ...beef, rate: 0.0632, group: params.defrost.meatGroups[0] };
    for (const f of [{ bookedMorning: 10, bookedAfternoon: null, groupPax: 0 }, { bookedMorning: 30, bookedAfternoon: 45, groupPax: 0 }]) {
        const fc = Inventory.outletForecast('2026-12-02', f, params), auto = Inventory.kitchenRow(it, fc, null, params);
        const need = add => Inventory.kitchenRow(it, fc, { p1: auto.p1, p2: Forecast.round(auto.p2 + add, 3) }, params).demand;
        assert.equal(need(0), auto.demand);
        assert.equal(need(2.2), Forecast.round(auto.demand + 2, 1));
        assert.ok(Inventory.kitchenRow(it, fc, { p1: 1.1, p2: 0 }, params).demand === 1);
        assert.equal(Inventory.kitchenRow(it, fc, { p1: 0, p2: 0 }, params).demand, 0);
    }
});

test('tồn hết sạch hiển thị 0, không phải -0', () => {
    assert.deepEqual([-0, -1e-9, -0.5, 0].map(v => Format.num(v)), ['0', '0', '-0.5', '0']);
});

test('số theo quy ước quốc tế: chấm là phần thập phân, phẩy là hàng nghìn, không rõ nghĩa thì từ chối', () => {
    assert.deepEqual(['2,000', '12,500', '2.000', '2000', '20,00'].map(t => Format.parseQty(t, true)), [2000, 12500, undefined, 2000, undefined]);
    assert.deepEqual(['1,500.5', '12.5', '0.125', '2,125', '1,5', '1.500,5'].map(t => Format.parseQty(t, false)), [1500.5, 12.5, 0.125, undefined, undefined, undefined]);
    assert.equal(Format.num(1500.5), '1,500.5');
});

test('CSV: số trong ngoặc kép giữ đủ phần lẻ, dấu chấm là phần thập phân', () => {
    assert.deepEqual(Format.parseSalesCsv('SKU,Qty\nA,"12,5"\nB,12.500'), [{ sku: 'A', text: '12,5' }, { sku: 'B', text: '12.500' }]);
    assert.deepEqual(['12,5', '12.500', '1.500,5'].map(t => Format.parseCsvQty(t, false)), [12.5, 12.5, undefined]);
    assert.deepEqual(['24', '2.000', '2,000', ''].map(t => Format.parseCsvQty(t, true)), [24, undefined, undefined, null]);
});

test('thoát ký tự và đọc số nhập', () => {
    assert.equal(Format.escapeHtml('<img onerror="x">'), '&lt;img onerror=&quot;x&quot;&gt;');
    assert.deepEqual(['', '1.5', '-3', 'abc', '1.5'].map((t, i) => Format.parseQty(t, i === 4)), [null, 1.5, undefined, undefined, undefined]);
    assert.deepEqual(Format.parseSalesCsv('\uFEFFSKU;Qty\nA;1,5\n'), [{ sku: 'A', text: '1,5' }]);
});

test('thực đơn: khách buffet tính theo giá vé, ngưỡng phổ biến 70% và lãi bình quân gia quyền', () => {
    const cost = Object.fromEntries(require('../config/key_items.json').keyItems.map(k => [k.sku, k.cost]));
    const extra = require('../config/item_costs.json').items;
    for (const [sku, v] of Object.entries(extra)) cost[sku] = v[0];
    const catalog = Object.entries(cost).map(([sku, c]) => ({ sku, cost: c, isKey: true, group: 'x', rate: sku === 'DU-13' ? 0.65 : 0.01, isInt: ['10001236', 'DU-13', 'DU-17'].includes(sku) }));
    const rows = Inventory.menuRows(400, catalog, params.menu, i => i.rate * 400), food = rows.filter(r => !r.drink);
    const galbi = rows.find(r => r.sku === '35001769');
    assert.deepEqual([galbi.plates, galbi.cost], [35, Math.round(150 / 1000 / 0.93 * 320000 + 2275)]);  // 100 khách gọi món x 0.35
    // Canh kim chi: 200 g kim chi + nửa hộp đậu hũ + 50 g thịt heo + 100 g cốt lẩu.
    assert.equal(rows.find(r => r.sku === '10009804').cost, Math.round(0.2 * cost['10009804'] + 0.5 * cost['10001246'] + 0.05 * cost['10001197'] + 0.1 * cost['35002372']));
    // Vé buffet trừ mọi mã khách dùng kèm; không trừ lại thịt, xốt ướp và đồ uống bán riêng.
    const side = [['RAU-CỦ-NẤM', 0.1, 20000], ['TINH BỘT & MÓN NÓNG', 0.5, 1000], ['ĐỒ UỐNG LON & CHAI', 1, 9999], ['SỐT TẨM ƯỚP THỊT', 1, 9999], [params.defrost.meatGroups[0], 1, 9999]]
        .map(([group, rate, c]) => ({ group, rate, cost: c }));
    assert.equal(Inventory.buffetRows(400, side, params.menu, params)[0].cost, Math.round(4.8 * params.menu.tickets[0].plateCost + 2500));
    assert.equal(rows.find(r => r.sku === 'DU-13').plates, 260);  // mọi khách
    const n = food.reduce((a, r) => a + r.plates, 0), avg = food.reduce((a, r) => a + r.profit, 0) / n;
    for (const r of food) assert.equal(r.quad, r.plates / n >= 0.7 / food.length ? (r.margin >= avg ? 'STAR' : 'PLOWHORSE') : (r.margin >= avg ? 'PUZZLE' : 'DOG'));
    const [std, vip] = Inventory.buffetRows(400, [], params.menu, params);
    assert.deepEqual([std.guests, std.price, vip.guests, vip.price], [180, 299000, 120, 399000]);
    assert.equal(vip.cost, Math.round(5.8 * params.menu.tickets[1].plateCost));
    assert.ok(Inventory.menuRows(0, catalog, params.menu, () => 0).every(r => r.profit === 0));
});

test('nhân viên không có giá vốn thì cột tiền để trống, không ra NaN', () => {
    const { cost, ...noCost } = beef;
    assert.equal(Inventory.orderRow(noCost, daily, { ...s, opening: 3 }, null, false, params).value, null);
    assert.deepEqual(Inventory.eodRow({ ...noCost, isKey: true }, { ...s, received: 5, istOut: 2, sold: 6, count: 6.5 }), { book: 7, diff: -0.5, value: null, used: 6, over: 0 });
});

test('ngày lễ: số bia ở thực đơn bằng dự trù ở Tab 1', () => {
    const cost = Object.fromEntries(require('../config/key_items.json').keyItems.map(k => [k.sku, k.cost]));
    for (const [sku, v] of Object.entries(require('../config/item_costs.json').items)) cost[sku] = v[0];
    const catalog = Object.entries(cost).map(([sku, c]) => ({ sku, cost: c, rate: 0.65, isInt: sku.startsWith('DU'), group: 'x' }));
    const fc = Inventory.outletForecast('2026-12-31', { bookedMorning: 36, bookedAfternoon: null, groupPax: 0 }, params);
    const qty = it => Inventory.kitchenRow(it, fc, null, params).total;
    const beer = catalog.find(i => i.sku === 'DU-13');
    assert.equal(Inventory.menuRows(fc.latest.pax, catalog, params.menu, qty).find(r => r.sku === 'DU-13').plates, qty(beer));
    assert.ok(qty(beer) > fc.latest.pax * 0.65);
});

test('số chưa gửi thì bỏ đánh giá cũ của máy chủ', () => {
    const state = { date: '2026-12-01', outlets: { CN1: { stock: { A: { count: 1, varianceOk: true }, B: { varianceOk: true } } } } };
    const s = overlay(state, [count(5)]).outlets.CN1.stock;
    assert.deepEqual([s.A.count, s.A.varianceOk, s.B.varianceOk], [5, undefined, true]);
});

test('đợt 9h không vượt lượng đang có; tổng, nhu cầu và số sửa tay giữ nguyên', () => {
    const it = { sku: 'NVL-BO-01', group: params.defrost.meatGroups[0], rate: 0.07, isInt: false };
    const fc = Inventory.outletForecast('2026-12-02', { bookedMorning: 40, bookedAfternoon: null, groupPax: 0 }, params);
    const st = x => ({ hasOpening: true, opening: 0, istIn: 0, istOut: 0, ...x });
    const row = (stock, ov = null, item = it) => Inventory.kitchenRow(item, fc, ov, params, stock);
    const free = row(undefined);
    assert.ok(free.p1 > 3);
    for (const [stock, p1, moved] of [[st({ opening: 100 }), free.p1, 0], [st({ hasOpening: false }), free.p1, 0], [st({ opening: 2 }), 2, 1],
        [st({ opening: 2, istIn: 9, istOut: 10 }), 2, 1], [st({ opening: 1.999 }), 1.9, 1], [st({}), 0, 1]]) {
        const r = row(stock);
        assert.deepEqual([r.p1, r.total, r.demand, r.formulaTotal, r.edited, r.moved > 0], [p1, free.total, free.demand, free.formulaTotal, false, moved > 0]);
        assert.equal(Forecast.round(r.p1 + r.p2, 1), r.total);
        assert.equal(Forecast.round(r.p1 + r.moved, 1), free.p1);
    }
    const own = row(st({ opening: 2 }), { p1: 5, p2: 1 });
    assert.deepEqual([own.p1, own.p2, own.limit], [5, 1, 2]);
    const chilled = { ...it, sku: params.defrost.chilledSkus[0] };
    assert.deepEqual(row(st({}), null, chilled), { ...row(undefined, null, chilled), limit: null });
    assert.equal(row(st({}), null, { ...it, sku: 'NL-01', group: 'NHIÊN LIỆU & CHẤT ĐỐT' }).limit, null);
});

test('mã chỉ đếm: suy ra lượng dùng, báo khi đếm nhiều hơn lượng có', () => {
    const it = { sku: 'RAU', isKey: false }, st = x => ({ hasOpening: true, opening: 5, received: 4, istIn: 0, istOut: 0, sold: null, count: null, ...x });
    const f = x => { const r = Inventory.eodRow(it, st(x)); return [r.used, r.over, r.diff, r.value]; };
    assert.deepEqual(f({ count: 2.5 }), [6.5, 0, null, null]);
    assert.deepEqual(f({ count: 10 }), [0, 1, null, null]);
    assert.deepEqual(f({ count: 9 }), [0, 0, null, null]);
    assert.deepEqual(f({}), [null, 0, null, null]);
    assert.deepEqual(f({ count: 3, hasOpening: false }), [null, 0, null, null]);
});

test('thất thoát chỉ cộng phần thiếu, không bù bằng phần dư, bỏ qua mã chưa đếm', () => {
    const day = count => ({ hasOpening: true, opening: 10, received: null, istIn: 0, istOut: 0, sold: 4, count });
    const items = [['A', 100000, true], ['B', 50000, true], ['C', 20000, true], ['D', undefined, false]].map(([sku, cost, isKey]) => ({ sku, cost, isKey }));
    // A thiếu 0.5 = 50,000 đ; B dư 1; C chưa đếm; D chỉ đếm.
    assert.deepEqual(Inventory.shrinkage(items, { A: day(5.5), B: day(7), C: day(null), D: day(1) }), { value: 50000, counted: 2, all: 3 });
});

test('hàng quá hạn không tính vào lượng rã đông, đặt hàng và khả năng bán', () => {
    const st = x => ({ hasOpening: true, opening: 10, expired: 0, istIn: 0, istOut: 0, received: null, ...x });
    const it = { sku: 'X', group: params.defrost.meatGroups[0], isInt: false, pkgSize: 5, cost: 1 }, plan = { delivers: true, horizon: 12, peak: 9, lunch: 3 };
    assert.equal(Inventory.thawLimit(it, st({ expired: 4 }), params), 6);
    const row = e => Inventory.orderRow(it, plan, st({ expired: e }), null, false, params);
    assert.deepEqual([row(0).needed, row(0).packages, row(4).needed, row(4).packages], [2, 1, 6, 2]);
    const o = { ...row(4), qty: 0 };
    assert.equal(Inventory.sellStatus(it, o, plan, st({ expired: 8 }), params).kind, 'LUNCH');
});

test('gộp lô: quá hạn, sắp hết hạn, hạn gần nhất', () => {
    const lots = [['2026-12-01', '2026-12-08', 2, 2], ['2026-12-02', '2026-12-09', 1.5, 1], ['2026-12-03', '2026-12-10', 1, 1], ['2026-12-08', '2026-12-15', 5, 0]];
    assert.deepEqual(Inventory.expiry(lots), { expired: 2, soon: 2.5, soonEnd: '2026-12-09', next: '2026-12-08' });
    assert.deepEqual(Inventory.expiry([]), { expired: 0, soon: 0, soonEnd: null, next: null });
});
