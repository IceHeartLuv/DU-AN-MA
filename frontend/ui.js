// Giao diện: vẽ màn hình từ trạng thái và biến thao tác của người dùng thành 'op' gửi máy chủ.
(function () {
    'use strict';
    const { escapeHtml: esc, escapeXml, num, vnd, signed, parseQty, parseSalesCsv } = Format;
    const $ = id => document.getElementById(id);
    const BRANCHES = ['CN1', 'CN2', 'CN3', 'CN4'];
    const NAME_KEY = 'kbbq_restaurant_name';

    let user = null, params = null, catalog = [], bySku = new Map(), keyItems = [];
    let queue = null, server = null, view = null, calibration = null;
    let group = 'ALL', quad = 'ALL', loadSeq = 0, deferred = false;

    // ---------- Máy chủ ----------
    async function request(path, body) {
        const res = await fetch(path, body === undefined ? {} : {
            method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
        });
        let data;
        try { data = await res.json(); } catch { throw new Error('Phản hồi không hợp lệ'); }
        return { status: res.status, body: data };
    }

    function badge(text, kind = '') {
        $('syncBadge').textContent = text;
        $('syncBadge').className = `badge-role sync-badge ${kind}`;
    }

    let toastTimer;
    function toast(text, isError = false) {
        const t = $('toast');
        t.textContent = text;
        t.className = `toast ${isError ? 'toast-error' : ''}`;
        t.hidden = false;
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => { t.hidden = true; }, isError ? 9000 : 3500);
    }

    function showLogin() {
        user = null;
        $('loginModal').classList.add('active');
        $('loginUsername').focus();
        badge('Chưa đăng nhập', 'off');
    }

    async function start() {
        let res;
        try { res = await request('/api/bootstrap'); } catch {
            badge('🔴 Không nối được máy chủ', 'off');
            return void setTimeout(start, 5000);
        }
        if (res.status === 401) return showLogin();
        if (res.status !== 200) return toast(res.body.error, true);
        ({ user, params } = res.body);
        setCatalog(res.body.catalog);
        queue = new Sync.Queue(localStorage, user.username, op => request('/api/op', op));
        server = view = calibration = null;
        $('loginModal').classList.remove('active');
        setupUser();
        await sync();
    }

    function setCatalog(list) {
        catalog = list;
        bySku = new Map(list.map(i => [i.sku, i]));
        keyItems = list.filter(i => i.isKey);
    }

    // Gửi hết thao tác đang chờ rồi mới tải dữ liệu về.
    async function sync() {
        if (!user) return;
        const seq = ++loadSeq;
        badge('🔄 Đang đồng bộ…');
        const r = await queue.flush();
        for (const x of r.rejected) toast(describeRejected(x), true);
        if (r.needLogin) return showLogin();
        if (r.done.some(d => d.op.type.startsWith('calibration.'))) {
            const b = await request('/api/bootstrap').catch(() => null);
            if (b && b.status === 200) setCatalog(b.body.catalog);
        }
        const date = $('targetDate').value;
        let res = null, cal = null;
        try {
            if (r.online) [res, cal] = await Promise.all([request(`/api/state?date=${encodeURIComponent(date)}`), request('/api/calibration')]);
        } catch { /* mất mạng: giữ dữ liệu đang có */ }
        if (seq !== loadSeq) return;
        if (res && res.status === 401) return showLogin();
        if (res && res.status === 200) {
            server = res.body;
            calibration = cal.status === 200 ? cal.body.items : calibration;
        }
        const waiting = queue.ops().length;
        const ok = res && res.status === 200;
        badge(ok ? `🟢 Đã đồng bộ ${server.serverTime}${waiting ? ` · ${waiting} chờ gửi` : ''}`
            : `🔴 Mất kết nối · ${waiting} thao tác chờ gửi`, ok ? '' : 'off');
        if (res && !ok) toast(res.body.error, true);
        render();
    }

    function describeRejected({ op, body }) {
        const item = bySku.get(op.sku);
        const value = 'qty' in op ? ` (${num(op.qty, 3)})` : 'packages' in op ? ` (${num(op.packages, 0)} kiện)` : '';
        return `Không lưu được${item ? ` ${item.name}` : ''}${value}: ${body.error}`;
    }

    function send(op) {
        queue.add({ date: $('targetDate').value, outletId: outlet(), ...op });
        render();
        return sync();
    }

    // ---------- Trạng thái đang xem ----------
    const outlet = () => $('outletSelect').value;
    const label = code => params.outlets.find(o => o.code === code).label;
    const station = () => params.stations[user.station];
    const isManager = () => !!station().manager;
    const canEditOutlet = o => user.outlet === 'ALL' || user.outlet === o;
    const canItem = item => station().groups === 'ALL' || station().groups.includes(item.group);
    const allowedItems = () => catalog.filter(canItem);

    function branchData(code) {
        const state = view.outlets[code];
        const fc = Inventory.outletForecast(view.date, state.forecast, params);
        return { code, state, fc, row: item => Inventory.kitchenRow(item, fc, state.overrides[item.sku], params) };
    }

    function setupUser() {
        const visible = BRANCHES.filter(b => user.outlet === 'ALL' || user.outlet === 'CK' || user.outlet === b);
        const codes = visible.length > 1 ? [...visible, 'CK'] : visible;
        const before = outlet();
        $('outletSelect').innerHTML = codes.map(c => `<option value="${c}">${esc(params.outlets.find(o => o.code === c).fullName)}</option>`).join('');
        const fromUrl = { '8000': 'CK', '8001': 'CN1', '8002': 'CN2', '8003': 'CN3', '8004': 'CN4' }[location.port]
            || { '/0': 'CK', '/1': 'CN1', '/2': 'CN2', '/3': 'CN3', '/4': 'CN4' }[location.pathname.replace(/\/$/, '')];
        $('outletSelect').value = [before, fromUrl, codes[0]].find(c => codes.includes(c));
        $('stationPill').textContent = station().title;
        $('stationPill').style.color = station().color;
        $('staffName').textContent = user.name;
        const branchOptions = BRANCHES.map(b => `<option value="${b}">${esc(label(b))}</option>`).join('');
        $('modalBorrower').innerHTML = $('modalLender').innerHTML = branchOptions;
        $('modalItem').innerHTML = keyItems.filter(canItem).map(i => `<option value="${esc(i.sku)}">${esc(i.name)} (${esc(i.uom)})</option>`).join('');
        $('btnCreateIST').disabled = user.outlet === 'CK' || !keyItems.some(canItem);
        group = 'ALL';
    }

    // ---------- Vẽ ----------
    function render() {
        if (!user || !server) return;
        const a = document.activeElement;
        // Đang gõ dở thì chưa vẽ lại, để không mất chữ đang nhập.
        if (a && a.matches('.erp-cell-input') && a.value !== a.defaultValue) { deferred = true; return; }
        deferred = false;
        const focusKey = a && a.dataset ? a.dataset.key : null;
        view = Sync.overlay(server, queue.ops());
        const code = outlet();
        const data = code === 'CK' ? null : branchData(code);
        renderHeader(data);
        renderKitchen(data);
        renderOrder(data);
        renderIst();
        renderEod(code);
        renderCalibration();
        renderMenu(data);
        if (focusKey) {
            const el = document.querySelector(`[data-key="${CSS.escape(focusKey)}"]`);
            if (el && el !== document.activeElement) { el.focus(); if (el.select) el.select(); }
        }
    }

    function setInput(id, value, enabled) {
        const el = $(id);
        el.disabled = !enabled;
        if (document.activeElement !== el) el.value = value === null || value === undefined ? '' : value;
    }

    function renderHeader(d) {
        const canForecast = !!d && canEditOutlet(d.code) && (isManager() || user.station === 'STATION_FLOOR');
        const f = d ? d.state.forecast : {};
        for (const k of ['bookedMorning', 'bookedAfternoon', 'groupPax', 'actualPax']) setInput(k, f[k], canForecast);
        const dayClass = Forecast.classifyDay(view.date, params);
        const holiday = params.holidays[view.date.slice(5)];
        $('holidayBadge').textContent = holiday ? `🎉 ${holiday}` : dayClass === 'weekend' ? 'Cuối tuần' : 'Ngày thường';
        $('holidayBadge').className = `holiday-pill day-${dayClass}`;
        const ids = ['kpiPax', 'kpiTables', 'kpiMeatTotal', 'phase1Meat', 'phase2Meat', 'kpiCharcoal', 'kpiBeer', 'activeSeats', 'activeTables', 'turnRate'];
        if (!d) {
            ids.forEach(id => { $(id).textContent = '—'; });
            ['kpiAlcohol', 'kpiGrillChanges', 'kpiSoju', 'kpiKimchi', 'kpiEggs', 'kpiMeatNote'].forEach(id => { $(id).textContent = ''; });
            $('kpiPaxNote').textContent = 'Chọn một chi nhánh để xem dự báo';
            $('paxProgress').style.width = '0';
            return;
        }
        const p = d.fc.latest;
        const pct = Math.round(p.pax / p.maxPax * 100);
        $('activeSeats').textContent = p.seats;
        $('activeTables').textContent = p.tables;
        $('turnRate').textContent = num(p.turn);
        $('zoneC_dot').className = `status-dot ${p.zoneC ? 'green' : ''}`;
        $('zoneC_status').className = `zone-item ${p.zoneC ? 'active' : 'disabled'}`;
        $('zoneC_tag').textContent = p.zoneC ? 'Mở' : 'Tắt - Tiết kiệm điện';
        $('kpiPax').textContent = p.pax;
        $('kpiTables').textContent = p.servedTables;
        $('paxProgress').style.width = `${pct}%`;
        const basis = !p.hasBooking ? 'Chưa có số đặt, dùng trung bình cùng loại ngày'
            : f.bookedAfternoon === null ? 'Theo số đặt lúc 10h' : 'Theo số đặt lúc 15h';
        $('kpiPaxNote').textContent = `${basis} · ${pct}% trần ${p.maxPax} khách${p.capped ? ' (đã chạm trần)' : ''}`
            + (dayClass === 'holiday' ? ' · Ngày lễ: hệ số chỉ học từ 3 ngày, độ tin cậy thấp' : '');
        // KPI là tổng của đúng các dòng trong bảng, không dùng định mức riêng.
        const row = sku => d.row(bySku.get(sku));
        const meat = catalog.filter(i => params.defrost.meatGroups.includes(i.group) && !i.isInt).map(d.row);
        const sum = k => meat.reduce((x, r) => x + r[k], 0);
        $('kpiMeatTotal').textContent = num(sum('total'));
        $('phase1Meat').textContent = `${num(sum('p1'))} kg`;
        $('phase2Meat').textContent = `${num(sum('p2'))} kg`;
        const perPax = catalog.filter(i => params.defrost.meatGroups.includes(i.group) && !i.isInt).reduce((x, i) => x + i.rate, 0);
        $('kpiMeatNote').textContent = `Định mức cộng lại ${num(perPax, 3)} kg/khách + đệm ${num(params.defrost.buffer * 100)}%. `
            + `Dữ liệu mô phỏng tháng 12 dùng ${num(params.forecast.meatPerPax, 2)} kg/khách.`;
        $('kpiCharcoal').textContent = num(row('NL-01').total);
        $('kpiAlcohol').textContent = `${num(row('NL-02').total, 0)} cốc cồn`;
        $('kpiGrillChanges').textContent = `${num(p.servedTables * params.grillChangesPerTable, 0)} lượt vỉ`;
        $('kpiBeer').textContent = num(row('DU-13').total, 0);
        $('kpiSoju').textContent = `${num(row('DU-17').total, 0)} chai Soju`;
        $('kpiKimchi').textContent = `${num(row('10009804').total)} kg kim chi`;
        $('kpiEggs').textContent = `${num(row('10001236').total, 0)} quả trứng`;
    }

    const cell = (act, o, item, value, enabled, title = '') => `<input type="text" inputmode="decimal" class="erp-cell-input"
        data-act="${act}" data-outlet="${o}" data-sku="${esc(item.sku)}" data-key="${act}|${o}|${esc(item.sku)}"
        value="${value === null || value === undefined ? '' : String(value).replace('.', ',')}" placeholder="—"
        aria-label="${esc(item.name)}" title="${esc(title)}" ${enabled ? '' : 'disabled'}>`;
    const empty = (cols, text) => `<tr><td colspan="${cols}" class="empty-row">${text}</td></tr>`;

    function renderKitchen(d) {
        const items = allowedItems();
        const groups = [...new Set(items.map(i => i.group))];
        $('categoryFilters').innerHTML = ['ALL', ...groups].map(g => `<button class="filter-pill ${g === group ? 'active' : ''}" data-cat="${esc(g)}">`
            + `${g === 'ALL' ? `Tất cả (${items.length})` : esc(g)}</button>`).join('');
        const body = $('kitchenTableBody');
        if (!d) {
            $('itemCountBadge').textContent = '';
            $('overrideToolbarStatus').hidden = true;
            body.innerHTML = empty(11, 'Chọn một chi nhánh để xem bảng dự trù.');
            return;
        }
        const q = $('searchInput').value.toLowerCase().trim();
        const shown = items.filter(i => (group === 'ALL' || i.group === group) && (!$('chkOnlyPrep').checked || i.type === 'Prep')
            && (!q || `${i.sku} ${i.name} ${i.note}`.toLowerCase().includes(q)));
        $('itemCountBadge').textContent = `${shown.length} mã`;
        const edited = Object.keys(d.state.overrides).length;
        $('overrideToolbarStatus').hidden = !edited;
        $('overrideCountBadge').textContent = `✏️ ${edited} món đã chỉnh tay`;
        $('btnResetAllOverrides').hidden = !(isManager() && canEditOutlet(d.code));
        let last = '', html = '';
        shown.forEach((it, i) => {
            if (it.group !== last) {
                last = it.group;
                html += `<tr class="erp-category-row"><td colspan="11"><strong>${esc(last)}</strong> <span class="erp-category-count">${shown.filter(x => x.group === last).length} mã</span></td></tr>`;
            }
            const r = d.row(it), ov = d.state.overrides[it.sku], st = d.state.stock[it.sku];
            const type = it.type === 'Prep' ? ['badge-prep', 'Prep'] : ['badge-ton', 'Tồn NVL'];
            const td = (act, v) => `<td class="col-peach col-editable ${r.edited ? 'cell-edited' : ''}"><div class="edit-cell-wrap">${cell(act, d.code, it, v, canEditOutlet(d.code))}`;
            html += `<tr>
                <td class="text-center">${i + 1}</td><td class="item-sub-sku">${esc(it.sku)}</td>
                <td><div class="item-cell"><span class="item-name-text">${esc(it.name)}</span><div class="item-sub-sku">${esc(it.note)}</div></div></td>
                <td class="text-center"><span class="erp-badge ${type[0]}">${type[1]}</span></td><td class="unit-cell">${esc(it.uom)}</td>
                <td class="num-right">${!st ? '<span title="Chỉ 15 mặt hàng đặt Bếp Trung Tâm được theo dõi tồn">—</span>' : st.hasOpening ? num(st.opening) : 'Chưa nhập'}</td>
                ${td('p1', r.p1)}</div></td>${td('p2', r.p2)}</div></td>
                ${td('total', r.total)}${r.edited && canEditOutlet(d.code) ? `<button class="btn-revert-override" data-do="revert" data-sku="${esc(it.sku)}" title="Quay về số máy tính">↺</button>` : ''}</div>
                    ${r.edited ? `<div class="override-tag">Sửa bởi ${esc(ov.by)} · máy tính: ${num(r.formulaTotal)}</div>` : ''}</td>
                <td class="num-right">${it.rate > 0 ? num(it.rate, 4) : '—'}</td><td>${it.substitute ? `↳ Thay: ${esc(it.substitute)}` : '—'}</td></tr>`;
        });
        body.innerHTML = html || empty(11, 'Không có mặt hàng phù hợp với bộ lọc.');
    }

    const orderRows = d => keyItems.map(it => {
        const r = d.row(it);
        const st = d.state.stock[it.sku];
        return { it, st, demand: r.demand, edited: r.edited, ...Inventory.orderRow(it, r.demand, st, d.state.order.lines[it.sku], params) };
    });

    function renderOrder(d) {
        const body = $('ckOrderTableBody'), send = $('btnSendOrderCK'), status = $('ckOrderStatusBadge');
        if (!d) {
            // Bếp Trung Tâm: cộng đơn đã gửi của các chi nhánh.
            const codes = Object.keys(view.outlets).filter(c => view.outlets[c].order.status === 'SENT');
            status.textContent = `Đã nhận đơn: ${codes.join(', ') || 'chưa có'}`;
            send.hidden = true;
            let total = 0;
            body.innerHTML = keyItems.map(it => {
                const per = codes.map(c => [c, (view.outlets[c].order.lines[it.sku] || { packages: 0 }).packages]).filter(x => x[1]);
                const n = per.reduce((a, x) => a + x[1], 0);
                total += n * it.pkgSize * it.cost;
                return `<tr><td class="item-sub-sku">${esc(it.sku)}</td><td><strong>${esc(it.name)}</strong></td><td colspan="4">${per.map(x => `${x[0]}: ${x[1]}`).join(' · ') || '—'}</td>
                    <td>${esc(it.pkg)}</td><td class="text-right"><strong>${n} ${esc(it.pkgUnit)}</strong> = ${num(n * it.pkgSize)} ${esc(it.uom)}</td>
                    <td class="text-right">${vnd(it.cost)}</td><td class="text-right">${vnd(n * it.pkgSize * it.cost)}</td><td></td></tr>`;
            }).join('');
            $('ckTotalOrderValue').textContent = vnd(total);
            $('orderCountBadge').textContent = `${codes.length} đơn`;
            return;
        }
        const o = d.state.order, sent = o.status === 'SENT', rows = orderRows(d), can = isManager() && canEditOutlet(d.code);
        status.textContent = sent ? `✅ Đã gửi ${o.poCode} (${o.sentAt} - ${o.sentBy})` : '📝 Bản nháp';
        status.className = `erp-badge ${sent ? 'badge-sent' : 'badge-prep'}`;
        send.hidden = !can;
        send.textContent = sent ? '🔓 Mở Lại Đơn' : '🚀 Gửi Đơn Về Bếp TT';
        send.classList.toggle('btn-sent-locked', sent);
        $('ckTotalOrderValue').textContent = rows.every(r => r.value === null) ? '—' : vnd(rows.reduce((a, r) => a + (r.value || 0), 0));
        $('orderCountBadge').textContent = `${rows.filter(r => r.packages > 0).length} mặt hàng`;
        body.innerHTML = rows.map(r => `<tr class="${r.custom ? 'cell-edited' : ''}">
            <td class="item-sub-sku">${esc(r.it.sku)}</td><td><strong>${esc(r.it.name)}</strong>${r.edited ? '<div class="override-tag">Theo số bếp sửa ở Tab 1</div>' : ''}</td>
            <td class="text-right">${r.st.hasOpening ? num(r.st.opening) : 'Chưa nhập'}</td><td class="text-right">${num(r.safety)}</td><td class="text-right"><strong>${num(r.demand)}</strong></td>
            <td class="text-right"><strong>${num(r.needed)}</strong> ${esc(r.it.uom)}</td><td>${esc(r.it.pkg)}</td>
            <td class="col-peach col-editable"><div class="edit-cell-wrap">${cell('packages', d.code, r.it, r.packages, can && !sent, `Đề xuất: ${num(r.suggested, 0)} ${r.it.pkgUnit}`)}
                ${r.custom && can && !sent ? `<button class="btn-revert-override" data-do="revert-order" data-sku="${esc(r.it.sku)}" title="Quay về số đề xuất">↺</button>` : ''}</div>
                <div class="ck-unit-sub">${r.packages === null ? 'Cần tồn đầu' : `${esc(r.it.pkgUnit)} = ${num(r.qty)} ${esc(r.it.uom)}`}</div></td>
            <td class="text-right">${vnd(r.it.cost)}</td><td class="text-right">${r.value === null ? '—' : vnd(r.value)}</td>
            <td>${sent ? (r.st.received === null ? 'Chờ nhận' : `Đã nhận ${num(r.st.received)}`) : r.packages === 0 ? 'Đủ tồn' : 'Chưa gửi'}</td></tr>`).join('');
    }

    const IST_STATUS = { IN_TRANSIT: 'Đang vận chuyển', COMPLETED: 'Đã nhận hàng', CANCELLED: 'Đã hủy' };
    function renderIst() {
        const code = outlet();
        const list = view.ist.filter(i => !$('chkFilterISTByOutlet').checked || code === 'CK' || i.lender === code || i.borrower === code);
        $('istCountBadge').textContent = `${view.ist.filter(i => i.status !== 'CANCELLED').length} phiếu`;
        $('istCardsContainer').innerHTML = list.map(i => {
            const item = bySku.get(i.sku);
            const receive = i.status === 'IN_TRANSIT' && canEditOutlet(i.borrower) && canItem(item);
            const cancel = (i.status === 'IN_TRANSIT' || (i.status === 'COMPLETED' && isManager()))
                && (canEditOutlet(i.borrower) || canEditOutlet(i.lender)) && canItem(item);
            return `<div class="ist-card ist-${i.urgency === 'red' ? 'red' : 'yellow'}">
                <div class="ist-card-header"><span class="ist-code">${esc(i.id)}</span><span class="ist-status-badge ${i.status === 'COMPLETED' ? 'approved' : ''}">${IST_STATUS[i.status]}</span></div>
                <div class="ist-route"><strong>${esc(label(i.lender))}</strong> ➔ <strong>${esc(label(i.borrower))}</strong></div>
                <div>${esc(i.item)}: <strong>${num(i.qty)} ${esc(i.uom)}</strong> · ${i.urgency === 'red' ? '🔴 Khẩn cấp' : '🟡 Cảnh báo'}</div>
                <div class="item-sub-sku">${esc(i.reason || 'Không ghi lý do')}</div>
                <div class="item-sub-sku">Lập: ${esc(i.by)} ${esc(i.at)}${i.closedBy ? ` · ${i.status === 'CANCELLED' ? 'Hủy' : 'Nhận'}: ${esc(i.closedBy)} ${esc(i.closedAt)}` : ''}</div>
                <div class="ist-action-bar">${receive ? `<button class="btn-ist-confirm" data-do="ist-receive" data-id="${esc(i.id)}">✅ Đã nhận hàng</button>` : ''}
                    ${cancel ? `<button class="btn-ist-delete" data-do="ist-cancel" data-id="${esc(i.id)}">Hủy phiếu</button>` : ''}</div></div>`;
        }).join('') || '<div class="empty-row">Không có phiếu vay mượn nào trong ngày này.</div>';
    }

    const eodCodes = code => ($('eodOutletFilter').value === 'ALL' || code === 'CK' ? Object.keys(view.outlets) : [code]);
    function judge(r, item) {
        if (r.diff === null) return ['', 'Chưa đủ số liệu'];
        if (r.diff === 0) return ['eod-val-ok', '✅ Khớp'];
        if (Math.abs(r.value) <= 60000 && !item.isInt) return ['eod-val-ok', '✅ Trong ngưỡng cắt thái'];
        return r.diff < 0 ? ['eod-val-loss', '🚨 Thiếu so với sổ'] : ['eod-val-gain', '⚠️ Dư so với sổ'];
    }

    function renderEod(code) {
        const e = code === 'CK' ? null : view.outlets[code].eod;
        $('eodStatusBadge').textContent = !e ? 'Chọn chi nhánh để khóa sổ' : e.locked ? `🔒 Đã khóa (${e.lockedBy} - ${e.lockedAt})`
            : e.closed ? '🔒 Ngày sau đã khóa' : '📝 Đang mở kiểm kê';
        $('eodStatusBadge').className = `erp-badge ${e && e.locked ? 'badge-sent' : 'badge-prep'}`;
        const can = !!e && isManager() && canEditOutlet(code);
        $('btnLockEOD').hidden = !can || (e.closed && !e.locked);
        $('btnLockEOD').textContent = e && e.locked ? '🔓 Mở Khóa' : '✍️ Khóa Sổ';
        $('btnNextDay').disabled = !(e && e.locked);
        $('fileSales').disabled = !e || e.closed || !canEditOutlet(code);
        let total = 0, known = 0, all = 0, html = '';
        for (const c of eodCodes(code)) {
            const o = view.outlets[c], open = !o.eod.closed && canEditOutlet(c);
            for (const it of keyItems.filter(canItem)) {
                const s = o.stock[it.sku], r = Inventory.eodRow(it, s), [cls, text] = judge(r, it);
                all++;
                if (r.value !== null) { total += r.value; known++; }
                if ($('chkOnlyVarianceEOD').checked && !r.diff) continue;
                const ordered = o.order.status === 'SENT' && o.order.lines[it.sku] ? o.order.lines[it.sku].packages * it.pkgSize : null;
                const edit = (act, v, on, title) => `<td class="col-peach col-editable"><div class="edit-cell-wrap">${cell(act, c, it, v, on, title)}</div>`;
                html += `<tr class="${cls === 'eod-val-loss' ? 'eod-row-loss' : cls === 'eod-val-gain' ? 'eod-row-surplus' : ''}">
                    <td><strong>${esc(label(c))}</strong></td><td class="item-sub-sku">${esc(it.sku)}</td><td><strong>${esc(it.name)}</strong></td><td class="text-center">${esc(it.uom)}</td>
                    ${s.carried ? `<td class="text-right">${num(s.opening)}${o.eod.previousOpen ? '<div class="override-tag" title="Ngày trước chưa khóa sổ">tạm tính</div>' : ''}</td>`
                        : `${edit('opening', s.hasOpening ? s.opening : null, open && isManager(), 'Lần đầu dùng: nhập tồn đầu')}</td>`}
                    ${edit('received', s.received, open && ordered !== null, ordered === null ? 'Chưa có đơn đã gửi' : 'Số thực nhận')}${ordered !== null ? `<div class="ck-unit-sub">đặt ${num(ordered)}</div>` : ''}</td>
                    <td class="text-right">${s.istIn ? `+${num(s.istIn)}` : '—'}</td><td class="text-right">${s.istOut ? `−${num(s.istOut)}` : '—'}</td>
                    ${edit('sold', s.sold, open, 'Số bán/tiêu thụ thật trong ngày')}${s.sold === null ? '<div class="ck-unit-sub">Chưa có số bán</div>' : s.soldSource === 'mo_phong' ? '<div class="ck-unit-sub">mô phỏng</div>' : ''}</td>
                    <td class="text-right"><strong>${num(r.book)}</strong></td>
                    ${edit('count', s.count, open, 'Số đếm thực tế')}${s.count === null ? '<div class="ck-unit-sub">Chưa kiểm</div>' : ''}</td>
                    <td class="text-right"><strong>${r.diff === null ? '—' : signed(r.diff)}</strong></td>
                    <td>${text}${r.value === null ? '' : ` <span class="eod-val-tag ${cls}">${signed(r.value, 0)} đ</span>`}</td></tr>`;
            }
        }
        $('eodTableBody').innerHTML = html || empty(13, 'Không có dòng nào.');
        $('eodCountBadge').textContent = `${known}/${all} dòng đủ số`;
        $('eodTotalVarianceValue').textContent = known ? `${signed(total, 0)} đ (${known}/${all} dòng)` : '—';
    }

    function renderCalibration() {
        const c = params.calibration, chain = isManager() && user.outlet === 'ALL';
        $('calNote').textContent = `Định mức mới = định mức cũ + ${num(c.alpha, 2)} × (quan sát − cũ). Quan sát = lượng bán đã khóa sổ ÷ khách thực tế. `
            + `Cần ít nhất ${c.minSamples} mẫu, mỗi mẫu chỉ dùng một lần, mỗi lần đổi không quá ${num(c.maxStep * 100)}%.`;
        const rows = calibration || [];
        $('calCountBadge').textContent = `${rows.filter(r => r.suggestedRate !== null).length} đề xuất`;
        $('calTableBody').innerHTML = rows.map(r => `<tr><td class="item-sub-sku">${esc(r.sku)}</td><td><strong>${esc(r.name)}</strong> (${esc(r.uom)})</td><td>${r.samples}/${r.minSamples}</td>
            <td class="text-right">${num(r.baseRate, 5)}</td><td class="text-right">${num(r.currentRate, 5)}</td><td class="text-right">${num(r.observedRate, 5)}</td>
            <td class="text-right"><strong>${num(r.suggestedRate, 5)}</strong></td><td class="text-center">${!chain ? '' : `${r.suggestedRate === null ? 'Chưa đủ mẫu' : `<button class="btn-ai-apply" data-do="cal-apply" data-sku="${esc(r.sku)}">Áp dụng</button>`}
            ${r.currentRate !== r.baseRate ? `<button class="btn-revert-override" data-do="cal-revert" data-sku="${esc(r.sku)}" title="Quay về định mức gốc">↺</button>` : ''}`}</td></tr>`).join('') || empty(8, 'Chưa tải được dữ liệu.');
    }

    const menu = d => Inventory.menuRows(d.fc.latest.pax, catalog);
    function renderMenu(d) {
        const rows = d ? menu(d) : [];
        const total = rows.reduce((a, m) => a + m.profit, 0);
        $('menuTotalProfitValue').textContent = d ? vnd(total) : '—';
        document.querySelectorAll('.menu-q-pill').forEach(p => p.classList.toggle('active', p.dataset.quad === quad));
        $('menuMatrixCards').innerHTML = !d ? '' : Object.entries(Inventory.QUADS).map(([k, [title, desc]]) => {
            const list = rows.filter(m => m.quad === k), sum = list.reduce((a, m) => a + m.profit, 0);
            return `<div class="matrix-quad-card quad-${k.toLowerCase()}"><div class="quad-title-row"><span class="quad-title">${title}</span><span class="quad-count-pill">${list.length} món</span></div>
                <div class="quad-desc">${desc}</div><div class="quad-profit">Lãi gộp ước tính: ${vnd(sum)} (${total ? Math.round(sum / total * 100) : 0}%)</div></div>`;
        }).join('');
        $('menuEngineeringTableBody').innerHTML = rows.filter(m => quad === 'ALL' || m.quad === quad).map(m => `<tr><td class="item-sub-sku">${esc(m.sku)}</td><td><strong>${esc(m.name)}</strong></td>
            <td class="text-center">${m.unit}</td><td class="text-right">${m.plates}</td><td class="text-right">${num(m.share)}%</td><td class="text-right">${vnd(m.cost)}</td><td class="text-right">${vnd(m.price)}</td>
            <td class="text-right">${vnd(m.margin)}</td><td class="text-right"><strong>${vnd(m.profit)}</strong></td><td class="text-center"><span class="quad-badge ${m.quad.toLowerCase()}">${m.quadLabel}</span></td>
            <td>${m.strategy}</td></tr>`).join('') || empty(11, 'Chọn một chi nhánh.');
    }

    // ---------- Thao tác ----------
    function onCell(input) {
        const { act, sku, outlet: o } = input.dataset;
        const item = bySku.get(sku), qty = parseQty(input.value, act === 'packages' || item.isInt);
        const s = view.outlets[o].stock[sku], needsValue = ['opening', 'received'].includes(act);
        if (qty === undefined || (qty === null && needsValue)) {
            toast(`${item.name}: cần số ${item.isInt || act === 'packages' ? 'nguyên ' : ''}từ 0 trở lên.`, true);
            input.value = input.defaultValue;
            return;
        }
        input.defaultValue = input.value;
        const base = { outletId: o, sku };
        if (act === 'packages') {
            const line = view.outlets[o].order.lines[sku];
            return send({ ...base, type: 'order.line', packages: qty, baseVersion: line ? line.version : 0 });
        }
        if (act === 'opening') return send({ ...base, type: 'opening.set', qty });
        if (act === 'received') return send({ ...base, type: 'receipt.set', qty, baseVersion: s.receivedVersion });
        if (act === 'sold') return send({ ...base, type: 'consumption.set', qty, baseVersion: s.soldVersion });
        if (act === 'count') return send({ ...base, type: 'count.set', qty, baseVersion: s.countVersion });
        // Bảng bếp: sửa tổng thì chia lại theo tỷ lệ pha 1; sửa một pha thì pha kia giữ nguyên.
        const d = branchData(o), r = d.row(item), ov = d.state.overrides[sku];
        if (qty === null) return ov ? send({ ...base, type: 'override.delete', baseVersion: ov.version }) : render();
        let { p1, p2 } = r;
        if (act === 'p1') p1 = qty;
        else if (act === 'p2') p2 = qty;
        else { p1 = Math.min(qty, Forecast.round(qty * params.defrost.phase1Ratio, item.isInt ? 0 : 1)); p2 = Forecast.round(qty - p1, 3); }
        return send({ ...base, type: 'override.set', p1, p2, formulaTotal: r.formulaTotal, baseVersion: ov ? ov.version : 0 });
    }

    function onForecast(e) {
        const v = parseQty(e.target.value, true);
        if (v === undefined || v > 2000) {
            toast('Số khách phải là số nguyên từ 0 đến 2000.', true);
            return render();
        }
        const f = { ...view.outlets[outlet()].forecast, [e.target.id]: v };
        send({ type: 'forecast.set', bookedMorning: f.bookedMorning, bookedAfternoon: f.bookedAfternoon, groupPax: f.groupPax || 0, actualPax: f.actualPax, baseVersion: f.version });
    }

    function askReason(text) {
        const r = prompt(text);
        if (r === null) return null;
        if (r.trim().length < 5) { toast('Lý do cần ít nhất 5 ký tự.', true); return null; }
        return r.trim();
    }

    const actions = {
        revert: b => send({ type: 'override.delete', sku: b.dataset.sku, baseVersion: view.outlets[outlet()].overrides[b.dataset.sku].version }),
        'revert-order': b => send({ type: 'order.line', sku: b.dataset.sku, packages: null, baseVersion: view.outlets[outlet()].order.lines[b.dataset.sku].version }),
        'ist-receive': b => send({ type: 'ist.receive', istId: b.dataset.id }),
        'ist-cancel': b => { const reason = askReason('Lý do hủy phiếu:'); if (reason) send({ type: 'ist.cancel', istId: b.dataset.id, reason }); },
        'cal-apply': b => send({ type: 'calibration.apply', sku: b.dataset.sku }),
        'cal-revert': b => send({ type: 'calibration.revert', sku: b.dataset.sku })
    };

    function sendOrder() {
        const d = branchData(outlet());
        if (d.state.order.status === 'SENT') {
            const reason = askReason('Lý do mở lại đơn:');
            return reason && send({ type: 'order.reopen', reason });
        }
        const rows = orderRows(d), unknown = rows.filter(r => r.packages === null);
        if (unknown.length) return toast(`Chưa gửi được: ${unknown.length} mặt hàng chưa có tồn đầu. Nhập tồn đầu ở Tab 4 hoặc tự điền số kiện.`, true);
        if (confirm(`Gửi đơn ngày ${view.date} của ${label(d.code)}?`)) send({ type: 'order.send', lines: rows.map(r => ({ sku: r.it.sku, packages: r.packages })) });
    }

    function toggleLock() {
        if (view.outlets[outlet()].eod.locked) {
            const reason = askReason('Lý do mở khóa sổ (được ghi vào nhật ký):');
            return reason && send({ type: 'eod.unlock', reason });
        }
        if (confirm(`Khóa sổ ngày ${view.date} của ${label(outlet())}? Số đếm sẽ thành tồn đầu ngày sau.`)) send({ type: 'eod.lock' });
    }

    async function importSales(file) {
        try {
            const rows = parseSalesCsv(await file.text()), o = outlet(), bad = [], ok = [];
            for (const r of rows) {
                const it = bySku.get(r.sku), qty = it && it.isKey && canItem(it) ? parseQty(r.text, it.isInt) : undefined;
                if (qty === undefined || qty === null) bad.push(r.sku); else ok.push([it, qty]);
            }
            if (bad.length) return toast(`Chưa nhập dòng nào. Mã hoặc số không hợp lệ: ${bad.slice(0, 5).join(', ')}`, true);
            const names = new Set(ok.map(x => x[0].sku));
            if (names.size !== ok.length) return toast('Chưa nhập dòng nào. File có mã bị lặp.', true);
            for (const [it, qty] of ok) {
                queue.add({ type: 'consumption.set', date: view.date, outletId: o, sku: it.sku, qty, baseVersion: view.outlets[o].stock[it.sku].soldVersion });
            }
            render();
            await sync();
        } catch (e) { toast(e.message, true); }
    }

    function shiftDate(day, n) {
        const d = new Date(`${day}T00:00:00Z`);
        d.setUTCDate(d.getUTCDate() + n);
        return d.toISOString().slice(0, 10);
    }

    function showTab(id) {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === id));
        document.querySelectorAll('.tab-pane').forEach(p => p.classList.toggle('active', p.id === id));
    }

    // ---------- Xuất Excel ----------
    function exportExcel() {
        const d = outlet() === 'CK' ? null : branchData(outlet());
        if (!d) return toast('Chọn một chi nhánh trước khi xuất.', true);
        const where = `${label(d.code)} | Ngày ${view.date} | Dự báo ${d.fc.latest.pax} khách`;
        const sheets = [
            ['1_Du_Tru_Bep', 'BẢNG DỰ TRÙ BẾP', where, ['Nhóm', 'SKU', 'Tên', 'Loại', 'ĐVT', 'Tồn đầu', 'Pha 1', 'Pha 2', 'Tổng', 'Số máy tính', 'Người sửa'],
                allowedItems().map(it => { const r = d.row(it), st = d.state.stock[it.sku], ov = d.state.overrides[it.sku];
                    return [it.group, it.sku, it.name, it.type, it.uom, st && st.hasOpening ? st.opening : null, r.p1, r.p2, r.total, r.formulaTotal, ov ? ov.by : '']; })],
            ['2_Dat_Hang_Bep_TT', 'ĐƠN ĐẶT BẾP TRUNG TÂM', `${where} | ${d.state.order.status === 'SENT' ? `Đã gửi ${d.state.order.poCode}` : 'Bản nháp'}`,
                ['SKU', 'Tên', 'ĐVT', 'Tồn đầu', 'Tồn an toàn', 'Nhu cầu', 'Cần bổ sung', 'Quy cách', 'Số kiện', 'Lượng đặt', 'Thành tiền', 'Đã nhận'],
                orderRows(d).map(r => [r.it.sku, r.it.name, r.it.uom, r.st.hasOpening ? r.st.opening : null, r.safety, r.demand, r.needed, r.it.pkg, r.packages, r.qty, r.value, r.st.received])],
            ['3_Vay_Muon', 'PHIẾU VAY MƯỢN NỘI BỘ', `Ngày ${view.date}`, ['Mã phiếu', 'Lập lúc', 'Cho mượn', 'Mượn', 'SKU', 'Tên', 'Số lượng', 'ĐVT', 'Lý do', 'Trạng thái', 'Người lập'],
                view.ist.map(i => [i.id, i.at, i.lender, i.borrower, i.sku, i.item, i.qty, i.uom, i.reason, IST_STATUS[i.status], i.by])],
            ['4_Kiem_Ke', 'KIỂM KÊ CUỐI NGÀY', `Ngày ${view.date} | Ô trống = chưa có số liệu`, ['Chi nhánh', 'SKU', 'Tên', 'ĐVT', 'Tồn đầu', 'Nhập CK', 'Mượn', 'Cho mượn', 'Đã bán', 'Tồn sổ', 'Đếm thực tế', 'Chênh lệch', 'Giá trị lệch'],
                Object.keys(view.outlets).flatMap(c => keyItems.map(it => { const s = view.outlets[c].stock[it.sku], r = Inventory.eodRow(it, s);
                    return [c, it.sku, it.name, it.uom, s.hasOpening ? s.opening : null, s.received, s.istIn, s.istOut, s.sold, r.book, s.count, r.diff, r.value]; }))],
            ['5_Thuc_Don', 'PHÂN TÍCH THỰC ĐƠN (ƯỚC TÍNH, KHÔNG PHẢI SỐ BÁN)', where, ['SKU', 'Món', 'Định lượng', 'Số đĩa ước tính', 'Giá vốn', 'Giá bán', 'Lãi/đĩa', 'Tổng lãi', 'Nhóm'],
                menu(d).map(m => [m.sku, m.name, m.unit, m.plates, m.cost, m.price, m.margin, m.profit, m.quadLabel])]
        ];
        const c = (v, style) => (v === null || v === undefined ? `<Cell ss:StyleID="${style}"/>`
            : `<Cell ss:StyleID="${style}"><Data ss:Type="${typeof v === 'number' ? 'Number' : 'String'}">${escapeXml(v)}</Data></Cell>`);
        const row = (cells, style) => `<Row>${cells.map(v => c(v, style)).join('')}</Row>`;
        const border = '<Borders>' + ['Bottom', 'Left', 'Right', 'Top'].map(p => `<Border ss:Position="${p}" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>`).join('') + '</Borders>';
        const xml = `<?xml version="1.0" encoding="UTF-8"?><?mso-application progid="Excel.Sheet"?>
<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet" xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet"><Styles>
<Style ss:ID="t"><Font ss:Size="13" ss:Bold="1"/></Style><Style ss:ID="s"><Font ss:Italic="1"/></Style>
<Style ss:ID="h">${border}<Font ss:Bold="1"/><Interior ss:Color="#E2E8F0" ss:Pattern="Solid"/></Style><Style ss:ID="c">${border}</Style></Styles>
${sheets.map(([name, title, sub, head, rows]) => `<Worksheet ss:Name="${name}"><Table>${row([title], 't')}${row([sub], 's')}${row(head, 'h')}${rows.map(r => row(r, 'c')).join('')}</Table></Worksheet>`).join('')}</Workbook>`;
        const a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob(['\uFEFF', xml], { type: 'application/vnd.ms-excel' }));
        a.download = `Bao_Cao_KBBQ_${d.code}_${view.date}.xls`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 1500);
    }

    // ---------- Gắn sự kiện ----------
    function init() {
        const now = new Date();
        $('targetDate').value = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
        const name = $('restaurantName');
        name.textContent = localStorage.getItem(NAME_KEY) || name.textContent;
        name.addEventListener('blur', () => localStorage.setItem(NAME_KEY, name.textContent.trim().slice(0, 80)));

        $('loginForm').addEventListener('submit', async e => {
            e.preventDefault();
            const err = $('loginError');
            err.hidden = true;
            let res;
            try { res = await request('/api/login', { username: $('loginUsername').value, password: $('loginPassword').value }); } catch { res = { body: { error: 'Không nối được máy chủ.' } }; }
            $('loginPassword').value = '';
            if (res.status === 200) return start();
            err.textContent = res.body.error;
            err.hidden = false;
        });
        $('btnSwitchStation').addEventListener('click', async () => {
            if (queue && queue.ops().length && !confirm(`Còn ${queue.ops().length} thao tác chưa gửi. Chúng được giữ trên máy này và gửi khi bạn đăng nhập lại. Vẫn đăng xuất?`)) return;
            try { await request('/api/logout', {}); } catch { return toast('Không nối được máy chủ nên chưa đăng xuất được.', true); }
            location.reload();
        });
        $('syncBadge').addEventListener('click', () => (user ? sync() : start()));
        $('targetDate').addEventListener('change', e => { if (e.target.value) { server = null; sync(); } });
        $('outletSelect').addEventListener('change', render);
        ['bookedMorning', 'bookedAfternoon', 'groupPax', 'actualPax'].forEach(id => $(id).addEventListener('change', onForecast));
        document.querySelectorAll('.tab-btn').forEach(b => b.addEventListener('click', () => showTab(b.dataset.tab)));
        $('searchInput').addEventListener('input', render);
        ['chkOnlyPrep', 'chkFilterISTByOutlet', 'eodOutletFilter', 'chkOnlyVarianceEOD'].forEach(id => $(id).addEventListener('change', render));
        $('categoryFilters').addEventListener('click', e => { if (e.target.dataset.cat) { group = e.target.dataset.cat; render(); } });
        $('menuQuadrantFilters').addEventListener('click', e => { if (e.target.dataset.quad) { quad = e.target.dataset.quad; render(); } });
        $('btnResetAllOverrides').addEventListener('click', () => { if (confirm('Bỏ mọi số sửa tay của chi nhánh trong ngày này?')) send({ type: 'override.reset' }); });
        $('btnSendOrderCK').addEventListener('click', sendOrder);
        $('btnLockEOD').addEventListener('click', toggleLock);
        $('btnNextDay').addEventListener('click', () => { $('targetDate').value = shiftDate(view.date, 1); server = null; showTab('tab-ck-order'); sync(); });
        $('fileSales').addEventListener('change', e => { const f = e.target.files[0]; e.target.value = ''; if (f) importSales(f); });
        $('btnPrintSheet').addEventListener('click', () => window.print());
        $('btnExportExcel').addEventListener('click', exportExcel);

        const main = document.querySelector('main');
        main.addEventListener('change', e => { if (e.target.matches('.erp-cell-input')) onCell(e.target); });
        main.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.matches('.erp-cell-input')) e.target.blur(); });
        main.addEventListener('focusout', () => { if (deferred) setTimeout(render); });
        main.addEventListener('click', e => { const b = e.target.closest('[data-do]'); if (b) actions[b.dataset.do](b); });

        const modal = $('istModal'), close = () => modal.classList.remove('active');
        const uom = () => { const it = bySku.get($('modalItem').value); $('modalItemUomLabel').textContent = it ? it.uom : ''; };
        $('btnCreateIST').addEventListener('click', () => {
            $('istForm').reset();
            const o = outlet() === 'CK' ? 'CN1' : outlet();
            $('modalBorrower').value = o;
            $('modalLender').value = BRANCHES.find(b => b !== o);
            uom();
            modal.classList.add('active');
        });
        $('btnCloseModal').addEventListener('click', close);
        $('btnCancelModal').addEventListener('click', close);
        $('modalItem').addEventListener('change', uom);
        $('istForm').addEventListener('submit', e => {
            e.preventDefault();
            const it = bySku.get($('modalItem').value), qty = parseQty($('modalQty').value, it.isInt);
            if (!qty) return toast('Số lượng không hợp lệ.', true);
            if ($('modalLender').value === $('modalBorrower').value) return toast('Hai chi nhánh phải khác nhau.', true);
            close();
            send({ type: 'ist.create', lender: $('modalLender').value, borrower: $('modalBorrower').value, sku: it.sku, qty, urgency: $('modalUrgency').value, reason: $('modalReason').value });
        });

        window.addEventListener('online', sync);
        document.addEventListener('visibilitychange', () => { if (!document.hidden) sync(); });
        start().then(function poll() {
            setTimeout(() => { Promise.resolve(sync()).finally(poll); }, (params ? params.syncIntervalMinutes : 1) * 60000);
        });
        // Còn thao tác chờ gửi thì thử lại sớm hơn chu kỳ thường.
        setInterval(() => { if (user && queue.ops().length && !queue.running) sync(); }, 15000);
    }
    init();
})();
