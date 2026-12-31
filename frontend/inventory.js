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
        const latest = f.bookedAfternoon === null ? morning
            : Forecast.forecastPax(dateStr, f.bookedAfternoon, f.groupPax, params, 'afternoon');
        return { morning, latest, groupPax: f.groupPax };
    }

    // Số dùng cho bếp: số sửa tay nếu có, không thì số máy tính.
    function kitchenRow(item, fc, override, params) {
        const plan = Forecast.itemPlan(item, fc.morning, fc.latest, fc.groupPax, params);
        if (!override) return { ...plan, formulaTotal: plan.total, edited: false };
        const total = Forecast.round(override.p1 + override.p2, 3);
        return { p1: override.p1, p2: override.p2, total, demand: total, formulaTotal: plan.total, edited: true };
    }

    // Đơn cho ngày D giao sáng ngày D. Tồn = tồn đầu ngày D, chưa tính hàng CK giao.
    function orderRow(item, demand, stock, line, params) {
        const ratio = params.safetyStockRatio;
        const safety = r(demand * (item.group in ratio ? ratio[item.group] : ratio.default), item.isInt);
        const known = stock.hasOpening;
        const needed = known ? Math.max(0, r(demand + safety - stock.opening, item.isInt)) : null;
        const suggested = known ? Math.ceil(needed / item.pkgSize - 1e-9) + 0 : null;
        const packages = line ? line.packages : suggested;
        const qty = packages === null ? null : packages * item.pkgSize;
        return { safety, needed, suggested, packages, qty, value: qty === null ? null : qty * item.cost, custom: !!(line && line.custom) };
    }

    // Thiếu dữ liệu thì để null, không thay bằng số ước tính.
    function eodRow(item, s) {
        const book = !s.hasOpening || s.sold === null ? null
            : Forecast.round(s.opening + (s.received || 0) + s.istIn - s.istOut - s.sold, 3);
        const diff = book === null || s.count === null ? null : Forecast.round(s.count - book, 3);
        return { book, diff, value: diff === null ? null : Math.round(diff * item.cost) };
    }

    const DISHES = [
        ['35001769', 'Dẻ sườn bò Mỹ nướng sốt Galbi Hoàng Gia', 180, 'đĩa (180g)', 169000, 0.35],
        ['NVL-BO-01', 'Ba chỉ bò Mỹ cuộn nấm kim châm nướng', 160, 'đĩa (160g)', 89000, 0.42],
        ['35001491', 'Lõi vai bò Mỹ thượng hạng (Chuck Eye Roll)', 150, 'đĩa (150g)', 149000, 0.22],
        ['35002978', 'Gù bò Mỹ hoa tuyết nướng bơ tỏi', 150, 'đĩa (150g)', 129000, 0.25],
        ['35001994', 'Ba chỉ heo tươi nướng tảng Samgyeopsal', 180, 'đĩa (180g)', 79000, 0.38],
        ['10001139', 'Má heo Iberico nướng muối ớt Hàn Quốc', 150, 'đĩa (150g)', 115000, 0.16],
        ['10007108', 'Bạch tuộc đại dương nướng sốt cay Gochujang', 150, 'đĩa (150g)', 69000, 0.12],
        ['10011828', 'Khay Phô mai Mozzarella kéo sợi đút lò', 100, 'khay (100g)', 59000, 0.18],
        ['10009804', 'Thố Canh Kim Chi đậu phụ non thịt heo (Jjigae)', 200, 'thố (200g)', 45000, 0.34],
        ['10001236', 'Thố Trứng hấp phồng kiểu Hàn (Gyeran-jjim)', 2, 'thố (2 quả)', 39000, 0.15],
        ['DU-13', 'Bia Tiger Bạc ướp lạnh (Crystal Cold)', 1, 'lon (330ml)', 39000, 0.65],
        ['DU-17', 'Rượu Soju HIM vị Đào / Nho xanh', 1, 'chai (360ml)', 119000, 0.19]];
    const QUADS = {
        STAR: ['⭐ STAR (Ngôi sao)', 'Phổ biến và lãi cao: không để đứt hàng.'],
        PLOWHORSE: ['🐎 PLOWHORSE (Ngựa thồ)', 'Phổ biến nhưng lãi mỏng: giảm hao hụt cắt thái, bán kèm đồ uống.'],
        PUZZLE: ['🧩 PUZZLE (Câu đố)', 'Lãi tốt nhưng ít gọi: đưa lên đầu thực đơn, nhân viên tư vấn thêm.'],
        DOG: ['🐕 DOG (Bán chậm)', 'Ít gọi và lãi thấp: giảm lượng rã đông, xem lại định lượng.']
    };

    // Số đĩa là ƯỚC TÍNH từ khách dự báo và tỷ lệ gọi món giả định, không phải số bán.
    function menuRows(pax, catalog) {
        const bySku = new Map(catalog.map(i => [i.sku, i]));
        const rows = DISHES.map(([sku, name, portion, unit, price, orderRate]) => {
            const it = bySku.get(sku);
            const plates = Math.round(pax * orderRate);
            const cost = Math.round(it.isInt ? portion * it.cost : portion / 1000 * it.cost * 1.08);
            return { sku, name, unit, plates, cost, price, margin: price - cost, profit: plates * (price - cost) };
        });
        const sum = rows.reduce((a, x) => a + x.plates, 0);
        const avgPlates = sum / rows.length;
        const avgMargin = rows.reduce((a, x) => a + x.margin, 0) / rows.length;
        return rows.map(x => {
            const quad = x.plates >= avgPlates ? (x.margin >= avgMargin ? 'STAR' : 'PLOWHORSE') : (x.margin >= avgMargin ? 'PUZZLE' : 'DOG');
            return { ...x, share: sum ? x.plates / sum * 100 : 0, quad, quadLabel: QUADS[quad][0], strategy: QUADS[quad][1] };
        }).sort((a, b) => b.profit - a.profit);
    }

    return { outletForecast, kitchenRow, orderRow, eodRow, menuRows, QUADS };
});
