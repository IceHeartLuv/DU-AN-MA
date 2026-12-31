// Tính toán đơn hàng, kiểm kê, thực đơn. Không đụng tới DOM hay mạng.
(function (root, factory) {
    const node = typeof module === 'object' && module.exports;
    const api = factory(node ? require('./forecast.js') : root.Forecast);
    if (node) module.exports = api;
    else root.Inventory = api;
})(typeof self !== 'undefined' ? self : this, function (Forecast) {
    'use strict';
    const r = (x, isInt) => Forecast.round(x, isInt ? 0 : 1);

    // Dự báo của một chi nhánh: 'morning' để chốt pha 1, 'latest' cho pha 2 và đặt hàng.
    function outletForecast(dateStr, f, params) {
        const morning = Forecast.forecastPax(dateStr, f.bookedMorning, f.groupPax, params, 'morning');
        const group = f.groupAfternoon ?? f.groupPax; // chưa có số đoàn lúc 15h thì dùng số lúc 9h
        const latest = f.bookedAfternoon === null ? Forecast.forecastPax(dateStr, f.bookedMorning, group, params, 'morning')
            : Forecast.forecastPax(dateStr, f.bookedAfternoon, group, params, 'afternoon');
        return { morning, latest, groupMorning: f.groupPax, groupPax: group };
    }

    // Ngày chưa tới: số đặt mới có một phần, nên không để dự báo thấp hơn trung bình cùng loại ngày.
    function aheadForecast(dateStr, f, params) {
        const usual = outletForecast(dateStr, { ...f, bookedMorning: null, bookedAfternoon: null }, params);
        const booked = outletForecast(dateStr, f, params);
        return booked.latest.pax > usual.latest.pax ? booked : usual;
    }

    // Tồn đầu ngày còn dùng được: trừ hàng quá hạn. Máy chủ tính expired theo từng lô nhập.
    const usable = s => Forecast.round(s.opening - (s.expired || 0), 3);

    // Lượng thịt đang có lúc 9h = tồn đầu ngày còn hạn; hàng giao chiều mới về. null: không giới hạn đợt 1.
    // Không cộng trừ vay mượn: phiếu lập sau 9h sẽ làm đổi đợt 1 đã rã xong.
    function thawLimit(item, stock, params) {
        const thaws = params.defrost.meatGroups.includes(item.group) && !item.isInt && !params.defrost.chilledSkus.includes(item.sku);
        if (!thaws || !stock || !stock.hasOpening) return null;
        return Math.max(0, Math.floor(usable(stock) * 10 + 1e-6) / 10);
    }

    // Số dùng cho bếp: số sửa tay nếu có, không thì số máy tính. Có stock thì đợt 1 không vượt lượng đang có,
    // phần thiếu (moved) chuyển sang đợt 2 sau giờ nhập hàng; tổng và nhu cầu không đổi.
    function kitchenRow(item, fc, override, params, stock) {
        const plan = Forecast.itemPlan(item, fc.morning, fc.latest, fc.groupMorning, fc.groupPax, params);
        const limit = thawLimit(item, stock, params);
        if (!override) {
            const p1 = limit === null ? plan.p1 : Math.min(plan.p1, limit), moved = r(plan.p1 - p1, item.isInt);
            return { ...plan, p1, p2: r(plan.p2 + moved, item.isInt), limit, moved, formulaTotal: plan.total, formulaDemand: plan.demand, edited: false };
        }
        const total = Forecast.round(override.p1 + override.p2, 3);
        // Số bếp sửa gồm cả đệm rã đông (và phần pha 1 đã rã dư); chỉ phần tăng giảm thật mới tính vào nhu cầu.
        const demand = r(total >= plan.total ? plan.demand + (total - plan.total) / plan.buffer : Math.min(plan.demand, total / plan.buffer), item.isInt);
        return { p1: override.p1, p2: override.p2, total, demand, chilled: plan.chilled, limit, moved: 0, formulaTotal: plan.total, formulaDemand: plan.demand, edited: true };
    }

    // Nhu cầu hôm nay dùng để đặt hàng. Than, cồn thạch: sửa giảm ở Tab 1 không làm giảm mức phải đặt.
    const orderDemand = (item, row, params) => (params.stockPolicy.mustStock[item.sku] ? Math.max(row.demand, row.formulaDemand) : row.demand);

    function addDays(day, n) {
        const d = new Date(`${day}T00:00:00Z`);
        d.setUTCDate(d.getUTCDate() + n);
        return d.toISOString().slice(0, 10);
    }

    // Hàng về giữa hai ca, nên hàng giao ngày D phải đủ cho ca tối D tới hết ca trưa của ngày giao kế tiếp.
    // demandOn(ngày) = nhu cầu cả ngày của mặt hàng; today = nhu cầu ngày D (có thể do bếp sửa).
    function supplyPlan(item, day, today, demandOn, params) {
        const sc = params.schedule, weekly = sc.weeklyGroups.includes(item.group);
        // Ngày nghỉ không giao. Hàng tuần trúng ngày nghỉ thì giao vào ngày mở cửa đầu tiên sau đó.
        const isDelivery = d => {
            if (Forecast.isClosed(d, params)) return false;
            while (weekly && new Date(`${d}T00:00:00Z`).getUTCDay() !== sc.weeklyWeekday) {
                d = addDays(d, -1);
                if (!Forecast.isClosed(d, params)) return false;
            }
            return true;
        };
        let next = addDays(day, 1), horizon = today, peak = today;
        while (!isDelivery(next)) {
            const q = demandOn(next);
            horizon += q;
            peak = Math.max(peak, q);
            next = addDays(next, 1);
        }
        return { weekly, delivers: isDelivery(day), next, today, peak,
            lunch: r(today * sc.lunchShare, item.isInt), horizon: r(horizon + demandOn(next) * sc.lunchShare, item.isInt) };
    }

    // Tồn = tồn đầu ngày còn hạn và vay mượn, chưa tính hàng giao trong ngày. Than, cồn thạch (mustStock) có dự trữ; bia, Soju (weeklyExtra) nhập thêm vào ngày giao hàng tuần.
    // Hàng tuần không đặt giữa kỳ; riêng hàng mustStock được đề xuất đặt khẩn nếu không đủ tới lần giao sau.
    // Đơn chưa gửi chỉ giữ số người dùng tự sửa; số máy đề xuất luôn tính lại, kể cả sau khi mở lại đơn.
    function orderRow(item, plan, stock, line, sent, params) {
        const ratio = params.stockPolicy.mustStock[item.sku] || 0;
        const reserve = plan.delivers ? r(ratio ? plan.peak * ratio : plan.horizon * (params.stockPolicy.weeklyExtra[item.sku] || 0), item.isInt) : 0;
        const known = stock.hasOpening;
        const target = plan.delivers || ratio > 0 ? plan.horizon + reserve : 0;
        const needed = known ? Math.max(0, r(target - (usable(stock) + stock.istIn - stock.istOut), item.isInt)) : null;
        const suggested = known ? Math.ceil(needed / item.pkgSize - 1e-9) + 0 : null;
        const packages = line && (sent || line.custom) ? line.packages : suggested;
        const qty = packages === null ? null : packages * item.pkgSize;
        return { reserve, mustStock: ratio > 0, needed, suggested, packages, qty, value: qty === null || item.cost === undefined ? null : qty * item.cost, custom: !!(line && line.custom) };
    }

    // LUNCH: không đủ ca trưa vì hàng chưa về; LOW: dễ hết; UPSELL: dư nhiều; MUST_LOW: thiếu hàng bắt buộc.
    function sellStatus(item, row, plan, stock, params) {
        const incoming = stock.received === null ? row.qty : stock.received;
        if (!stock.hasOpening || incoming === null) return null;
        const early = Forecast.round(usable(stock) + stock.istIn - stock.istOut, 3), have = Forecast.round(early + incoming, 3);
        if (early < plan.lunch) return { have, kind: 'LUNCH' };
        if (row.mustStock) return { have, kind: have < plan.horizon + row.reserve ? 'MUST_LOW' : 'MUST_OK' };
        const p = params.stockPolicy;
        if (plan.horizon > 0 && have < plan.horizon * p.lowCover) return { have, kind: 'LOW' };
        return { have, kind: have > 0 && have >= plan.horizon * p.upsellCover && DISH_SKUS.has(item.sku) ? 'UPSELL' : 'OK' };
    }

    // Thiếu dữ liệu thì để null, không thay bằng số ước tính.
    // Mã trọng yếu: so số đếm với tồn sổ. Mã chỉ đếm: lượng dùng = có trong ngày - số đếm; over = đếm nhiều hơn lượng có.
    function eodRow(item, s) {
        if (!item.isKey) {
            const left = !s.hasOpening || s.count === null ? null : Forecast.round(s.opening + (s.received || 0) + s.istIn - s.istOut - s.count, 3);
            return { book: null, diff: null, value: null, used: left === null ? null : Math.max(0, left), over: left !== null && left < 0 ? -left : 0 };
        }
        const book = !s.hasOpening || s.sold === null ? null
            : Forecast.round(s.opening + (s.received || 0) + s.istIn - s.istOut - s.sold, 3);
        const diff = book === null || s.count === null ? null : Forecast.round(s.count - book, 3);
        return { book, diff, value: diff === null || item.cost === undefined ? null : Math.round(diff * item.cost), used: s.sold, over: 0 };
    }

    // Lô theo máy chủ gửi: [ngày nhập, hạn dùng, lượng, 0 còn hạn | 1 sắp hết hạn | 2 quá hạn], lô cũ trước.
    function expiry(lots) {
        const of = k => (lots || []).filter(l => l[3] === k), sum = l => Forecast.round(l.reduce((a, x) => a + x[2], 0), 3);
        const soon = of(1);
        return { expired: sum(of(2)), soon: sum(soon), soonEnd: soon.length ? soon[0][1] : null, next: lots && lots.length ? lots[0][1] : null };
    }

    // Thất thoát trong ngày = phần đếm thiếu so với sổ (gồm hàng hỏng, hủy) x giá vốn. Phần dư không bù trừ.
    function shrinkage(items, stock) {
        const rows = items.filter(i => i.isKey).map(i => eodRow(i, stock[i.sku]).value);
        return { value: rows.reduce((a, v) => a + (v < 0 ? -v : 0), 0), counted: rows.filter(v => v !== null).length, all: rows.length };
    }

    // SKU, tên, định lượng, đơn vị, giá bán, số đĩa mỗi khách gọi món, hao hụt, tiền xốt.
    // Tên, định lượng, hao hụt, xốt món nướng theo Bang_BOM_Chi_Tiet_ALC_BF.xlsx; giá bia, Soju theo Danh_Muc_Do_Uong_Lon_Chai_Tuoi.xlsx.
    // Giá bán món ăn và số đĩa mỗi khách vẫn là giả định. Đồ uống lấy theo định mức trong danh mục.
    const DISHES = [
        ['35001769', 'Dẻ sườn bò xốt Galbi', 150, 'đĩa (150g)', 169000, 0.35, 0.07, 2275],
        ['NVL-BO-01', 'Ba chỉ bò bào xốt Bulgogi', 150, 'đĩa (150g)', 89000, 0.42, 0.03, 2100],
        ['35001491', 'Lõi vai bò nướng tươi', 150, 'đĩa (150g)', 149000, 0.22, 0.06, 600],
        ['35002978', 'Gù hoa bò mỏng xốt Shio Garlic', 150, 'đĩa (150g)', 129000, 0.25, 0.04, 2100],
        ['35001994', 'Ba chỉ heo tươi dày bản', 150, 'đĩa (150g)', 79000, 0.38, 0.03, 300],
        ['10001139', 'Má heo giòn nướng tươi', 150, 'đĩa (150g)', 115000, 0.16, 0.08, 1350],
        ['10007108', 'Bạch tuộc xốt cay', 150, 'đĩa (150g)', 69000, 0.12, 0.12, 2200],
        ['10011828', 'Khay Phô mai Mozzarella kéo sợi đút lò', 100, 'khay (100g)', 59000, 0.18, 0, 0],
        ['10009804', 'Thố Canh Kim Chi đậu phụ non thịt heo (Jjigae)', 200, 'thố (200g)', 45000, 0.34, 0, 0],
        ['10001236', 'Thố Trứng hấp phồng kiểu Hàn (Gyeran-jjim)', 2, 'thố (2 quả)', 39000, 0.15, 0, 0],
        ['DU-13', 'Bia Tiger Bạc (Tiger Crystal)', 1, 'lon (330ml)', 35000, null, 0, 0],
        ['DU-17', 'Rượu Soju HIM các vị trái cây', 1, 'chai (360ml)', 99000, null, 0, 0]];
    // Nguyên liệu kèm của món nấu (định lượng giả định): đậu hũ, thịt nạc dăm heo, cốt lẩu kim chi.
    const EXTRAS = { '10009804': [['10001246', 0.5], ['10001197', 0.05], ['35002372', 0.1]] };
    const DISH_SKUS = new Set(DISHES.map(d => d[0])); // Hàng bán cho khách; cồn, xốt, than thì không upsale.
    const QUADS = {
        STAR: ['⭐ STAR (Ngôi sao)', 'Phổ biến và lãi cao: không để đứt hàng.'],
        PLOWHORSE: ['🐎 PLOWHORSE (Ngựa thồ)', 'Phổ biến nhưng lãi mỏng: giảm giá vốn, bán kèm món lãi cao.'],
        PUZZLE: ['🧩 PUZZLE (Câu đố)', 'Lãi tốt nhưng ít gọi: đưa lên đầu thực đơn, nhân viên tư vấn thêm.'],
        DOG: ['🐕 DOG (Bán chậm)', 'Ít gọi và lãi thấp: chuẩn bị ít lại, xem lại giá bán hoặc định lượng.']
    };
    // Lời khuyên riêng theo loại món; nhóm khác dùng câu chung ở trên.
    const ADVICE = {
        PLOWHORSE: { drink: 'Phổ biến nhưng lãi mỏng: thương lượng giá nhập, bán theo xô hoặc combo.', grill: 'Phổ biến nhưng lãi mỏng: giảm hao hụt cắt thái, bán kèm đồ uống.', side: 'Phổ biến nhưng lãi mỏng: giữ đúng định lượng, bán kèm đồ uống.' },
        DOG: { drink: 'Ít gọi và lãi thấp: đặt ít lại, gợi ý khi khách gọi món.', grill: 'Ít gọi và lãi thấp: giảm lượng rã đông, xem lại định lượng.', side: 'Ít gọi và lãi thấp: chuẩn bị ít lại, xem lại giá bán.' }
    };

    // Số đĩa là ƯỚC TÍNH từ khách dự báo, không phải số bán. Khách buffet trả tiền vé nên chỉ khách gọi món mới tính theo đĩa;
    // đồ uống bán riêng cho mọi khách. Phân hạng theo Kasavana & Smith, riêng từng nhóm món ăn và đồ uống:
    // phổ biến khi tỷ trọng >= 70% x (1/số món); lãi cao khi lãi/đĩa >= lãi bình quân gia quyền.
    // drinkQty(mặt hàng) = dự trù của Tab 1, đã gồm hệ số cuối tuần, ngày lễ.
    function menuRows(pax, catalog, menu, drinkQty) {
        const bySku = new Map(catalog.map(i => [i.sku, i]));
        const rows = DISHES.map(([sku, name, portion, unit, price, orderRate, waste, sauce]) => {
            const it = bySku.get(sku), drink = orderRate === null;
            const plates = Math.round(drink ? drinkQty(it) : pax * menu.alcShare * orderRate);
            const extra = (EXTRAS[sku] || []).reduce((a, [s, q]) => a + q * bySku.get(s).cost, 0);
            const cost = Math.round((it.isInt ? portion : portion / 1000 / (1 - waste)) * it.cost + sauce + extra);
            return { sku, name, unit, drink, kind: drink ? 'drink' : waste ? 'grill' : 'side', plates, cost, price, margin: price - cost, profit: plates * (price - cost) };
        });
        return rows.map(x => {
            const peers = rows.filter(y => y.drink === x.drink), sum = peers.reduce((a, y) => a + y.plates, 0);
            const share = sum ? x.plates / sum : 0, avgMargin = sum ? peers.reduce((a, y) => a + y.profit, 0) / sum : 0;
            const popular = share >= 0.7 / peers.length, rich = x.margin >= avgMargin;
            const quad = popular ? (rich ? 'STAR' : 'PLOWHORSE') : (rich ? 'PUZZLE' : 'DOG');
            return { ...x, share: share * 100, quad, quadLabel: QUADS[quad][0], strategy: ADVICE[quad] ? ADVICE[quad][x.kind] : QUADS[quad][1] };
        }).sort((a, b) => b.profit - a.profit);
    }

    // Lãi vé buffet = giá vé - thịt theo gói - mọi thứ khách dùng kèm theo định mức (kim chi, rau, cơm, món nóng, tráng miệng, than, khăn giấy...).
    // Đồ uống lon chai bán riêng; xốt ướp đã nằm trong giá đĩa thịt.
    function buffetRows(pax, catalog, menu, params) {
        const skip = [...params.defrost.meatGroups, 'ĐỒ UỐNG LON & CHAI', 'SỐT TẨM ƯỚP THỊT'];
        const side = catalog.filter(i => !skip.includes(i.group)).reduce((a, i) => a + i.rate * i.cost, 0);
        return menu.tickets.map(t => {
            const guests = Math.round(pax * t.share), cost = Math.round(t.meatGram / 100 * t.plateCost + side);
            return { name: t.name, guests, price: t.price, cost, margin: t.price - cost, profit: guests * (t.price - cost) };
        });
    }

    return { outletForecast, aheadForecast, kitchenRow, orderDemand, addDays, supplyPlan, orderRow, sellStatus, eodRow, thawLimit, expiry, shrinkage, menuRows, buffetRows, QUADS };
});
