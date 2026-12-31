// Công thức dự báo khách và rã đông. Bản Python tương ứng: server/forecast_core.py.
(function (root, factory) {
    const api = factory();
    if (typeof module === 'object' && module.exports) module.exports = api;
    else root.Forecast = api;
})(typeof self !== 'undefined' ? self : this, function () {
    'use strict';

    function round(x, digits = 0) {
        const m = 10 ** digits;
        return Math.floor(x * m + 0.5 + 1e-9) / m;
    }

    const isClosed = (dateStr, params) => params.closures.some(c => c.from <= dateStr && dateStr <= c.to);

    function classifyDay(dateStr, params) {
        if (isClosed(dateStr, params)) return 'closed';
        if (params.holidays[dateStr.slice(5)]) return 'holiday';
        const [y, m, d] = dateStr.split('-').map(Number);
        const dow = new Date(Date.UTC(y, m - 1, d)).getUTCDay();
        return dow === 0 || dow === 6 ? 'weekend' : 'weekday';
    }

    function capacity(dayClass, booked, group, params) {
        const c = params.capacity;
        const zoneC = dayClass !== 'weekday' || group >= c.openZoneC.minGroup || (booked || 0) >= c.openZoneC.minBooked;
        const area = zoneC ? c.full : c.base;
        const key = dayClass === 'weekday' && group >= c.largeGroupPax ? 'weekdayLargeGroup' : dayClass;
        const turn = c.turnRate[key];
        const maxTables = round(area.tables * turn);
        // Trần khách là trần nhỏ hơn trong hai trần ghế và bàn.
        const maxPax = Math.min(round(area.seats * turn), Math.floor(c.paxPerTable * maxTables + 1e-9));
        return { zoneC, tables: area.tables, seats: area.seats, turn, maxTables, maxPax };
    }

    // Khách vãng lai = a + b x khách đặt lẻ; dưới vùng đã học thì chuyển dần về mức trung bình.
    function expectedWalkIn(booked, cls) {
        const lo = cls.minBooked;
        if (booked >= lo) return cls.a + cls.b * booked;
        const t = booked / lo;
        return (1 - t) * cls.meanWalkIn + t * (cls.a + cls.b * lo);
    }

    // booked = null: chưa có số đặt lẻ, dùng trung bình cùng loại ngày.
    // stage: lúc ghi số đặt ('morning' | 'afternoon' | 'final').
    function forecastPax(dateStr, booked, group, params, stage = 'final') {
        const fc = params.forecast;
        const dayClass = classifyDay(dateStr, params);
        const hasBooking = booked !== null && booked !== undefined;
        if (dayClass === 'closed') return { pax: 0, rawPax: 0, dayClass, servedTables: 0, hasBooking, capped: false, zoneC: false, tables: 0, seats: 0, turn: 0, maxTables: 0, maxPax: 0 };
        // Ngày có hệ số riêng: cả khách đặt lẫn khách vãng lai bằng `times` lần ngày thường.
        const multiple = params.holidayMultiple[dateStr.slice(5)], times = multiple || 1;
        const cls = fc.classes[multiple ? 'weekday' : dayClass];
        group = group || 0;
        const finalBooked = hasBooking ? booked / fc.bookingProgress[stage] : null;
        const cap = capacity(dayClass, finalBooked, group, params);
        const retail = hasBooking
            ? finalBooked * (1 - cls.noShow) + times * expectedWalkIn(finalBooked / times, cls)
            : times * cls.meanRetailTotal;
        const rawPax = retail + group * fc.groupShowRate;
        const pax = Math.min(round(rawPax), cap.maxPax);
        const servedTables = Math.min(Math.ceil(pax / params.capacity.paxPerTable - 1e-9), cap.maxTables);
        return { pax, rawPax, dayClass, servedTables, hasBooking, capped: round(rawPax) > cap.maxPax, ...cap };
    }

    function alcoholBoost(dayClass, group, params) {
        const b = params.alcohol.boost;
        if (dayClass === 'holiday') return b.holiday;
        return (group || 0) >= b.largeGroupMin ? b.largeGroup : b[dayClass] ?? 1;
    }

    // Pha 1 chốt theo dự báo sáng; pha 2 = nhu cầu mới nhất - pha 1. Tổng luôn bằng hai pha cộng lại.
    function splitPhases(morningNeed, latestNeed, isInt, params) {
        const digits = isInt ? 0 : 1;
        const p1 = round(morningNeed * params.defrost.phase1Ratio, digits);
        const total = Math.max(p1, round(latestNeed, digits));
        return { p1, p2: round(total - p1, digits), total };
    }

    // Dự trù một mặt hàng. Thịt rã đông cộng thêm mức đệm; định mức không đổi.
    // groupMorning, groupLatest: khách đoàn biết lúc 9h (chốt pha 1) và mới nhất.
    function itemPlan(item, morning, latest, groupMorning, groupLatest, params) {
        const rateFor = group => (item.rate || 0) * (params.alcohol.skus.includes(item.sku) ? alcoholBoost(latest.dayClass, group, params) : 1);
        const rate = rateFor(groupLatest);
        const demand = round(latest.pax * rate, item.isInt ? 0 : 1);
        // Thịt gọi món giữ lạnh, chỉ lấy ra khi khách gọi: không có pha rã và không cộng đệm.
        if (params.defrost.chilledSkus.includes(item.sku)) return { demand, buffer: 1, chilled: true, p1: 0, p2: demand, total: demand };
        const buffer = params.defrost.meatGroups.includes(item.group) && !item.isInt ? 1 + params.defrost.buffer : 1;
        return { demand, buffer, chilled: false, ...splitPhases(morning.pax * rateFor(groupMorning) * buffer, latest.pax * rate * buffer, item.isInt, params) };
    }

    return { round, isClosed, classifyDay, capacity, expectedWalkIn, forecastPax, alcoholBoost, splitPhases, itemPlan };
});
