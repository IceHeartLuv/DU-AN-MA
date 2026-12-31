// Giao diện: vẽ màn hình từ trạng thái và biến thao tác của người dùng thành 'op' gửi máy chủ.
(function () {
    'use strict';
    const { escapeHtml: esc, escapeXml, num, vnd, signed, parseQty, parseCsvQty, parseSalesCsv } = Format;
    const $ = id => document.getElementById(id);
    const BRANCHES = ['CN1', 'CN2', 'CN3', 'CN4'];
    const PAX_FIELDS = ['bookedMorning', 'bookedAfternoon', 'groupPax', 'groupAfternoon', 'actualPax'];
    const NAME_KEY = 'kbbq_restaurant_name';

    let user = null, params = null, catalog = [], bySku = new Map(), keyItems = [];
    let queue = null, server = null, view = null, calibration = null;
    let group = 'ALL', quad = 'ALL', loadSeq = 0, deferred = false, connected = false;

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

    // Thông báo ở lại trên trang cho tới khi hết lỗi.
    function alertBar(text) {
        $('appAlert').textContent = text || '';
        $('appAlert').hidden = !text;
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
        // Trang luôn là bản mới trên đĩa; máy chủ khởi động trước khi cập nhật thì tính theo mã và tham số cũ.
        if (res.body.stale !== false) {
            badge('🔴 Máy chủ đang chạy bản cũ', 'off');
            alertBar('Phần mềm vừa được cập nhật nhưng máy chủ vẫn chạy bản cũ. Ở cửa sổ máy chủ, bấm Ctrl+C rồi chạy lại: python server/chain_server.py. Trang này sẽ tự mở lại.');
            document.querySelector('main').inert = true;
            return void setTimeout(start, 5000);
        }
        alertBar('');
        ({ user, params } = res.body);
        setCatalog(res.body.catalog);
        $('targetDate').value = res.body.today; // ngày làm việc của máy chủ: trước 4h sáng vẫn là hôm trước
        queue = new Sync.Queue(localStorage, user.username, op => request('/api/op', op));
        server = view = calibration = null;
        freeze();
        $('loginModal').classList.remove('active');
        setupUser();
        await sync();
    }

    function setCatalog(list) {
        catalog = list;
        bySku = new Map(list.map(i => [i.sku, i]));
        keyItems = list.filter(i => i.isKey);
    }

    // Khi số liệu của ngày đang chọn chưa tải xong thì không cho sửa, để không ghi số ngày này sang ngày khác.
    function freeze() {
        const wait = !server || server.date !== $('targetDate').value;
        const parts = [document.querySelector('main'), ...PAX_FIELDS.map(id => $(id).closest('.control-group'))];
        for (const el of parts) { el.inert = wait; el.classList.toggle('is-loading', wait); }
    }

    function changeDate(day) {
        $('targetDate').value = day;
        freeze();
        return sync();
    }

    // Gửi hết thao tác đang chờ rồi mới tải dữ liệu về.
    async function sync() {
        if (!user) return;
        const seq = ++loadSeq;
        badge('🔄 Đang đồng bộ…');
        const r = await queue.flush();
        for (const x of r.rejected) toast(describeRejected(x), true);
        const locked = r.done.find(x => x.op.type === 'eod.lock');
        if (locked) toast(locked.body.backup ? 'Đã khóa sổ và sao lưu số liệu.' : '⚠️ Đã khóa sổ nhưng CHƯA sao lưu được. Kiểm tra ổ đĩa của máy chủ.', !locked.body.backup);
        if (r.needLogin) return showLogin();
        if (r.done.some(d => d.op.type.startsWith('calibration.'))) {
            const b = await request('/api/bootstrap').catch(() => null);
            if (b && b.status === 200) setCatalog(b.body.catalog);
        }
        const date = $('targetDate').value, knew = server && new Set(server.istWaiting.map(w => w.id));
        let res = null, cal = null;
        try {
            if (r.online) [res, cal] = await Promise.all([request(`/api/state?date=${encodeURIComponent(date)}`), request('/api/calibration')]);
        } catch { /* mất mạng: giữ dữ liệu đang có */ }
        if (seq !== loadSeq) return;
        if (res && res.status === 401) return showLogin();
        if (res && res.status === 200) {
            server = res.body;
            calibration = cal.status === 200 ? cal.body.items : calibration;
            const fresh = knew ? server.istWaiting.filter(w => !knew.has(w.id)) : [];
            if (fresh.length) toast(`🔔 ${fresh.length} phiếu mượn mới chờ bạn duyệt (ngày ${fresh.map(w => dayMonth(w.date)).join(', ')}). Xem Tab 3.`);
        }
        if (server && server.date !== date) {
            $('targetDate').value = server.date;
            toast(`Chưa tải được ngày ${date}. Vẫn đang xem ngày ${server.date}.`, true);
        }
        freeze();
        const waiting = queue.ops().length;
        const ok = res && res.status === 200;
        connected = !!ok;
        badge(ok ? `🟢 Đã đồng bộ ${server.serverTime}${waiting ? ` · ${waiting} chờ gửi` : ''}`
            : `🔴 Mất kết nối · ${waiting} thao tác chờ gửi`, ok ? '' : 'off');
        if (res && !ok) toast(res.body.error, true);
        render();
    }

    // Hỏi máy chủ có số liệu mới không (rất nhẹ); có mới tải lại. Nhờ vậy phiếu mượn của chi nhánh khác hiện ra sau vài giây.
    async function checkNews() {
        if (!user || !server || document.hidden || queue.running) return;
        let res = null;
        try { res = await request('/api/version'); } catch { /* mất mạng */ }
        const ok = !!res && res.status === 200;
        if (res && res.status === 401) return showLogin();
        if (ok !== connected || (ok && res.body.rev !== server.rev)) await sync();
    }

    function describeRejected({ op, body }) {
        const item = bySku.get(op.sku);
        const value = 'qty' in op ? ` (${num(op.qty, 3)})` : 'packages' in op ? ` (${num(op.packages, 0)} kiện)` : '';
        return `Không lưu được${item ? ` ${item.name}` : ''}${value}: ${body.error}`;
    }

    function send(op) {
        if (!view) return toast('Chưa tải xong số liệu, hãy thử lại.', true);
        // Dùng ngày của số liệu đang hiển thị, không dùng ô chọn ngày.
        queue.add({ date: view.date, outletId: outlet(), ...op });
        render();
        return sync();
    }

    // ---------- Trạng thái đang xem ----------
    const outlet = () => $('outletSelect').value;
    const label = code => params.outlets.find(o => o.code === code).label;
    const station = () => params.stations[user.station];
    const isManager = () => !!station().manager;
    const canEditOutlet = o => user.outlet === 'ALL' || user.outlet === o;
    // Số liệu thật chỉ nhập cho hôm nay, kế hoạch thì từ hôm nay trở đi. Ngày cũ: quản lý toàn chuỗi nhập bù. Máy chủ kiểm tra lại.
    const canBackfill = () => isManager() && user.outlet === 'ALL';
    const canEnter = o => canEditOutlet(o) && (view.date === view.today || (view.date < view.today && canBackfill()));
    const canPlan = o => canEditOutlet(o) && (view.date >= view.today || canBackfill());
    const canItem = item => station().groups === 'ALL' || station().groups.includes(item.group);
    const allowedItems = () => catalog.filter(canItem);

    function branchData(code) {
        const state = view.outlets[code];
        const fc = Inventory.outletForecast(view.date, state.forecast, params);
        return { code, state, fc, row: item => Inventory.kitchenRow(item, fc, state.overrides[item.sku], params, state.stock[item.sku]) };
    }

    function setupUser() {
        const visible = BRANCHES.filter(b => user.outlet === 'ALL' || user.outlet === 'CK' || user.outlet === b);
        const codes = visible.length > 1 ? [...visible, 'CK'] : visible;
        const before = outlet();
        $('outletSelect').innerHTML = codes.map(c => `<option value="${c}">${esc(params.outlets.find(o => o.code === c).fullName)}</option>`).join('');
        const fromUrl = { '8000': 'CK', '8001': 'CN1', '8002': 'CN2', '8003': 'CN3', '8004': 'CN4' }[location.port]
            || { '/0': 'CK', '/1': 'CN1', '/2': 'CN2', '/3': 'CN3', '/4': 'CN4' }[location.pathname.replace(/\/$/, '')];
        const home = params.centralKitchen.users.includes(user.username) ? 'CK' : null;
        $('outletSelect').value = [before, fromUrl, home, codes[0]].find(c => codes.includes(c));
        if (!before && outlet() === 'CK') showTab('tab-ck-order'); // Bếp Trung Tâm làm việc ở Tab 2
        $('stationPill').textContent = station().title;
        $('stationPill').style.color = station().color;
        $('staffName').textContent = user.name;
        document.body.classList.toggle('no-cost', !isManager());
        document.querySelector('[data-tab="tab-audit"]').hidden = !isManager();
        if (!isManager() && $('tab-audit').classList.contains('active')) showTab('tab-kitchen');
        const branchOptions = BRANCHES.map(b => `<option value="${b}">${esc(label(b))}</option>`).join('');
        $('modalBorrower').innerHTML = $('modalLender').innerHTML = branchOptions;
        $('modalItem').innerHTML = keyItems.filter(canItem).map(i => `<option value="${esc(i.sku)}">${esc(i.name)} (${esc(i.uom)})</option>`).join('');
        group = 'ALL';
    }

    // ---------- Vẽ ----------
    function render() {
        try {
            draw();
            alertBar('');
        } catch (e) {
            console.error(e);
            badge('🔴 Lỗi hiển thị', 'off');
            alertBar(`Không hiển thị được số liệu (${e.message}). Số liệu đã lưu vẫn còn. Hãy tải lại trang; nếu vẫn lỗi thì khởi động lại máy chủ.`);
        }
    }

    function draw() {
        if (!user || !server) return;
        const a = document.activeElement;
        // Đang gõ dở thì chưa vẽ lại, để không mất chữ đang nhập.
        if (a && a.matches('.erp-cell-input') && a.value !== a.defaultValue) { deferred = true; return; }
        deferred = false;
        const focusKey = a && a.dataset ? a.dataset.key : null;
        view = Sync.overlay(server, queue.ops());
        const code = outlet();
        const data = code === 'CK' ? null : branchData(code);
        document.body.classList.toggle('at-ck', !data);
        renderDayNotice(data);
        renderHeader(data);
        renderKitchen(data);
        renderOrder(data);
        renderIst();
        renderEod(code);
        renderCalibration();
        renderMenu(data);
        loadAudit();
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

    // Đang xem ngày khác hôm nay thì nói rõ được làm gì; hôm nay mà ngày trước chưa khóa sổ thì nhắc.
    function renderDayNotice(d) {
        const go = (day, text) => ` <button class="btn-secondary" data-do="open-day" data-day="${day}">${text}</button>`;
        const back = go(view.today, `Về hôm nay (${dayMonth(view.today)})`), prev = d && d.state.eod.previousOpen;
        const html = view.date > view.today ? `📅 Ngày ${dayMonth(view.date)} chưa tới: chỉ nhập được khách đặt, dự trù và đơn hàng.${back}`
            : view.date < view.today ? `📅 Đang xem ngày cũ ${dayMonth(view.date)}. ${!d ? 'Kho Bếp Trung Tâm chỉ sửa được số liệu của hôm nay.' : !canBackfill() ? 'Chỉ xem, muốn sửa thì nhờ quản lý toàn chuỗi.'
                : !d.state.eod.closed ? 'Bạn nhập bù được, rồi khóa bù ở Tab 4 và ghi lý do.' : 'Ngày đã khóa sổ thì không sửa được.'}${back}`
            : prev ? `⚠️ Ngày ${dayMonth(prev)} chưa khóa sổ nên hôm nay chưa nhập số bán, chưa cho mượn và chưa gửi đơn được. ${canBackfill() ? 'Hãy nhập bù và khóa bù ngày đó.' : 'Nhờ quản lý toàn chuỗi khóa bù.'}${go(prev, `Mở ngày ${dayMonth(prev)}`)}` : '';
        $('dayNotice').hidden = !html;
        $('dayNotice').innerHTML = html;
    }

    function renderHeader(d) {
        const canForecast = !!d && (isManager() || user.station === 'STATION_FLOOR');
        const f = d ? d.state.forecast : {};
        // Ngày đã khóa sổ chỉ còn nhập khách thực tế.
        for (const k of PAX_FIELDS) setInput(k, f[k], canForecast && (k === 'actualPax' ? canEnter(d.code) : canPlan(d.code) && !d.state.eod.closed));
        const dayClass = Forecast.classifyDay(view.date, params);
        const holiday = params.holidays[view.date.slice(5)];
        $('holidayBadge').textContent = holiday && dayClass !== 'closed' ? `🎉 ${holiday}` : dayClass === 'closed' ? '🏮 Nhà hàng nghỉ' : dayClass === 'weekend' ? 'Cuối tuần' : 'Ngày thường';
        $('holidayBadge').className = `holiday-pill day-${dayClass}`;
        const ids = ['kpiPax', 'kpiTables', 'kpiMeatTotal', 'phase1Meat', 'phase2Meat', 'chilledMeat', 'kpiCharcoal', 'kpiBeer', 'activeSeats', 'activeTables', 'turnRate'];
        if (!d) {
            ids.forEach(id => { $(id).textContent = '—'; });
            ['kpiAlcohol', 'kpiGrillChanges', 'kpiSoju', 'kpiKimchi', 'kpiEggs', 'kpiMeatNote'].forEach(id => { $(id).textContent = ''; });
            $('kpiPaxNote').textContent = 'Chọn một chi nhánh để xem dự báo';
            $('paxProgress').style.width = '0';
            return;
        }
        const p = d.fc.latest;
        const pct = p.maxPax ? Math.round(p.pax / p.maxPax * 100) : 0;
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
            : f.bookedAfternoon === null ? 'Theo số đặt lúc 9h' : 'Theo số đặt lúc 15h';
        const multiple = params.holidayMultiple[view.date.slice(5)];
        $('kpiPaxNote').textContent = dayClass === 'closed' ? 'Nhà hàng nghỉ, không nhận khách và không giao hàng' : `${basis} · ${pct}% trần ${p.maxPax} khách${p.capped ? ' (đã chạm trần)' : ''}`
            + (multiple ? ` · Tính bằng ${num(multiple)} lần ngày thường` : dayClass === 'holiday' ? ' · Ngày lễ: hệ số chỉ học từ 3 ngày, độ tin cậy thấp' : '');
        // KPI là tổng của đúng các dòng trong bảng, không dùng định mức riêng.
        const row = sku => d.row(bySku.get(sku));
        const meatItems = catalog.filter(i => params.defrost.meatGroups.includes(i.group) && !i.isInt);
        const meat = meatItems.map(d.row), thaw = meat.filter(r => !r.chilled);
        const sum = k => thaw.reduce((x, r) => x + r[k], 0);
        $('kpiMeatTotal').textContent = num(sum('total'));
        $('phase1Meat').textContent = `${num(sum('p1'))} kg`;
        $('phase2Meat').textContent = `${num(sum('p2'))} kg`;
        $('chilledMeat').textContent = `${num(meat.filter(r => r.chilled).reduce((x, r) => x + r.total, 0))} kg`;
        const perPax = chilled => meatItems.filter(i => params.defrost.chilledSkus.includes(i.sku) === chilled).reduce((x, i) => x + i.rate, 0);
        $('kpiMeatNote').textContent = `Định mức: buffet ${num(perPax(false), 3)} kg/khách + đệm ${num(params.defrost.buffer * 100)}%; gọi món ${num(perPax(true), 3)} kg/khách, không đệm. `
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
        value="${value === null || value === undefined ? '' : num(value, 3)}" placeholder="—"
        aria-label="${esc(item.name)}" title="${esc(title)}" ${enabled ? '' : 'disabled'}>`;
    const empty = (cols, text) => `<tr><td colspan="${cols}" class="empty-row">${text}</td></tr>`;

    const dayMonth = day => `${day.slice(8)}/${day.slice(5, 7)}`;
    const lotTitle = lots => (lots || []).map(l => `Nhập ${dayMonth(l[0])}, hạn ${dayMonth(l[1])}: ${num(l[2], 2)}`).join('\n');
    // Nhắc dùng hàng cũ trước. Rê chuột để xem từng lô.
    function lotNote(lots) {
        const x = Inventory.expiry(lots);
        return `${x.expired ? `<div class="lot-note lot-expired" title="${esc(lotTitle(lots))}">⛔ ${num(x.expired, 2)} quá hạn, bỏ ra</div>` : ''}`
            + `${x.soon ? `<div class="lot-note" title="${esc(lotTitle(lots))}">⏳ Dùng trước ${num(x.soon, 2)} (hạn ${dayMonth(x.soonEnd)})</div>` : ''}`;
    }

    function renderKitchen(d) {
        const items = allowedItems();
        const groups = [...new Set(items.map(i => i.group))];
        $('categoryFilters').innerHTML = ['ALL', ...groups].map(g => `<button class="filter-pill ${g === group ? 'active' : ''}" data-cat="${esc(g)}">`
            + `${g === 'ALL' ? `Tất cả (${items.length})` : esc(g)}</button>`).join('');
        const body = $('kitchenTableBody');
        if (!d) {
            $('itemCountBadge').textContent = '';
            $('overrideToolbarStatus').hidden = true;
            $('expirySummary').textContent = '';
            body.innerHTML = empty(11, 'Chọn một chi nhánh để xem bảng dự trù.');
            return;
        }
        const can = canPlan(d.code) && !d.state.eod.closed;
        const q = $('searchInput').value.toLowerCase().trim();
        const shown = items.filter(i => (group === 'ALL' || i.group === group) && ($('chkExpiry').checked ? !!lotNote(d.state.stock[i.sku].lots) : !$('chkOnlyPrep').checked || i.type === 'Prep')
            && (!q || `${i.sku} ${i.name} ${i.note}`.toLowerCase().includes(q)));
        $('itemCountBadge').textContent = `${shown.length} mã`;
        const old = items.map(i => ({ key: i.isKey, ...Inventory.expiry(d.state.stock[i.sku].lots) })), gone = old.filter(x => x.expired), dead = gone.length, soon = old.filter(x => x.soon).length;
        const where = [gone.some(x => x.key) ? 'mã trọng yếu tính là thất thoát' : '', gone.some(x => !x.key) ? 'mã chỉ đếm nằm trong lượng đã dùng' : ''].filter(Boolean).join(', ');
        $('expirySummary').textContent = `${dead ? `⛔ ${dead} mã có hàng quá hạn: bỏ ra và không đếm vào cuối ca (${where}). ` : ''}${soon ? `⏳ ${soon} mã sắp hết hạn, dùng trước.` : dead ? '' : 'Không có hàng sắp hết hạn.'}`;
        const edited = Object.keys(d.state.overrides).length;
        $('overrideToolbarStatus').hidden = !edited;
        $('overrideCountBadge').textContent = `✏️ ${edited} món đã chỉnh tay`;
        $('btnResetAllOverrides').hidden = !(isManager() && can);
        let last = '', html = '';
        shown.forEach((it, i) => {
            if (it.group !== last) {
                last = it.group;
                html += `<tr class="erp-category-row"><td colspan="11"><strong>${esc(last)}</strong> <span class="erp-category-count">${shown.filter(x => x.group === last).length} mã</span></td></tr>`;
            }
            const r = d.row(it), ov = d.state.overrides[it.sku], st = d.state.stock[it.sku];
            const type = it.type === 'Prep' ? ['badge-prep', 'Prep'] : ['badge-ton', 'Tồn NVL'];
            const p1Note = r.moved ? `<div class="override-tag" title="Lúc 9h chỉ có ${num(r.limit)} ${esc(it.uom)}; phần còn lại rã sau giờ nhập hàng">${num(r.moved)} chuyển sang chiều</div>`
                : r.limit !== null && r.p1 > r.limit ? `<div class="override-tag">⚠️ Lúc 9h chỉ có ${num(r.limit)}</div>` : '';
            const td = (act, v) => `<td class="col-peach col-editable ${r.edited ? 'cell-edited' : ''}"><div class="edit-cell-wrap">${cell(act, d.code, it, v, can)}`;
            html += `<tr>
                <td class="text-center">${i + 1}</td><td class="item-sub-sku">${esc(it.sku)}</td>
                <td><div class="item-cell"><span class="item-name-text">${esc(it.name)}</span><div class="item-sub-sku">${esc(it.note)}</div></div></td>
                <td class="text-center"><span class="erp-badge ${type[0]}">${type[1]}</span></td><td class="unit-cell">${esc(it.uom)}</td>
                <td class="num-right">${st.hasOpening ? num(st.opening) : 'Chưa nhập'}${lotNote(st.lots)}</td>
                ${r.chilled ? '<td colspan="2" class="text-center"><span class="item-sub-sku" title="Giữ −2 đến 2°C, chỉ lấy ra khi khách gọi">❄️ Gọi món, giữ lạnh</span></td>' : `${td('p1', r.p1)}</div>${p1Note}</td>${td('p2', r.p2)}</div></td>`}
                ${td('total', r.total)}${r.edited && can ? `<button class="btn-revert-override" data-do="revert" data-sku="${esc(it.sku)}" title="Quay về số máy tính">↺</button>` : ''}</div>
                    ${r.edited ? `<div class="override-tag">Sửa bởi ${esc(ov.by)} · máy tính: ${num(r.formulaTotal)}</div>` : ''}</td>
                <td class="num-right">${it.rate > 0 ? num(it.rate, 4) : '—'}</td><td>${it.substitute ? `↳ Thay: ${esc(it.substitute)}` : '—'}</td></tr>`;
        });
        body.innerHTML = html || empty(11, 'Không có mặt hàng phù hợp với bộ lọc.');
    }

    const NO_BOOKING = { bookedMorning: null, bookedAfternoon: null, groupPax: 0, groupAfternoon: null };
    function orderRows(d) {
        const cache = {};
        const fcOn = day => cache[day] || (cache[day] = Inventory.aheadForecast(day, (d.state.ahead || {})[day] || NO_BOOKING, params));
        return keyItems.map(it => {
            const r = d.row(it), st = d.state.stock[it.sku];
            const plan = Inventory.supplyPlan(it, view.date, Inventory.orderDemand(it, r, params), day => Inventory.kitchenRow(it, fcOn(day), null, params).demand, params);
            const o = Inventory.orderRow(it, plan, st, d.state.order.lines[it.sku], d.state.order.status === 'SENT', params);
            return { it, st, plan, demand: plan.today, edited: r.edited, ...o, sell: Inventory.sellStatus(it, o, plan, st, params) };
        });
    }
    const SELL = { LUNCH: ['eod-val-loss', '⛔ Thiếu ca trưa'], LOW: ['eod-val-loss', '⚠️ Dễ hết'], UPSELL: ['eod-val-gain', '📣 Cần upsale'], OK: ['', 'Đủ bán'],
        MUST_OK: ['eod-val-ok', '🔒 Đủ tới lần giao sau'], MUST_LOW: ['eod-val-loss', '⛔ Dưới mức cần giữ'] };
    const sellText = r => (r.sell ? SELL[r.sell.kind][1] : '—');

    function renderOrder(d) {
        const body = $('ckOrderTableBody'), send = $('btnSendOrderCK'), status = $('ckOrderStatusBadge');
        renderCentral(!d);
        if (!d) {
            // Bếp Trung Tâm: cộng đơn đã gửi của các chi nhánh.
            const codes = Object.keys(view.outlets).filter(c => view.outlets[c].order.status === 'SENT');
            status.textContent = `Đã nhận đơn: ${codes.join(', ') || 'chưa có'}`;
            send.hidden = true;
            $('sellSummary').textContent = '';
            let total = 0;
            body.innerHTML = keyItems.map(it => {
                const per = codes.map(c => [c, (view.outlets[c].order.lines[it.sku] || { packages: 0 }).packages]).filter(x => x[1]);
                const n = per.reduce((a, x) => a + x[1], 0);
                total += n * it.pkgSize * it.cost;
                return `<tr><td class="item-sub-sku">${esc(it.sku)}</td><td><strong>${esc(it.name)}</strong></td><td colspan="3">${per.map(x => `${x[0]}: ${x[1]}`).join(' · ') || '—'}</td>
                    <td>${esc(it.pkg)}</td><td class="text-right"><strong>${n} ${esc(it.pkgUnit)}</strong> = ${num(n * it.pkgSize)} ${esc(it.uom)}</td>
                    <td class="text-right cost-col">${vnd(it.cost)}</td><td class="text-right cost-col">${vnd(n * it.pkgSize * it.cost)}</td><td colspan="2"></td></tr>`;
            }).join('');
            $('ckTotalOrderValue').textContent = vnd(total);
            $('orderCountBadge').textContent = `${codes.length} đơn`;
            return;
        }
        const o = d.state.order, sent = o.status === 'SENT', rows = orderRows(d), can = isManager() && canPlan(d.code) && !d.state.eod.closed;
        status.textContent = sent ? `✅ Đã gửi ${o.poCode} (${o.sentAt} - ${o.sentBy})` : '📝 Bản nháp';
        status.className = `erp-badge ${sent ? 'badge-sent' : 'badge-prep'}`;
        send.hidden = !can;
        send.textContent = sent ? '🔓 Mở Lại Đơn' : '🚀 Gửi Đơn Về Bếp TT';
        send.classList.toggle('btn-sent-locked', sent);
        $('ckTotalOrderValue').textContent = rows.every(r => r.value === null) ? '—' : vnd(rows.reduce((a, r) => a + (r.value || 0), 0));
        $('orderCountBadge').textContent = `${rows.filter(r => r.packages > 0).length} mặt hàng`;
        const names = kind => rows.filter(r => r.sell && r.sell.kind === kind).map(r => r.it.name).join(', ') || 'không có';
        const prev = d.state.eod.previousOpen;
        $('sellSummary').textContent = `${prev && !sent ? `⏳ Ngày ${dayMonth(prev)} chưa khóa sổ nên tồn đầu còn là tạm tính, chưa gửi đơn được. ` : ''}⛔ Thiếu ca trưa: ${names('LUNCH')}. ⚠️ Dễ hết: ${names('LOW')}. 📣 Cần upsale: ${names('UPSELL')}.`;
        body.innerHTML = rows.map(r => `<tr class="${r.custom ? 'cell-edited' : ''}">
            <td class="item-sub-sku">${esc(r.it.sku)}</td><td><strong>${esc(r.it.name)}</strong><div class="item-sub-sku">${r.plan.weekly ? 'Hàng khô, về hàng tuần' : 'Về hàng ngày'}</div>${r.edited ? '<div class="override-tag">Theo số bếp sửa ở Tab 1</div>' : ''}</td>
            <td class="text-right">${r.st.hasOpening ? num(r.st.opening) : 'Chưa nhập'}${r.st.carried && d.state.eod.previousOpen ? '<div class="override-tag">tạm tính</div>' : ''}${r.st.expired ? `<div class="lot-note lot-expired">⛔ trừ ${num(r.st.expired, 2)} quá hạn</div>` : ''}</td><td class="text-right"><strong>${num(r.plan.horizon)}</strong><div class="ck-unit-sub">hôm nay ${num(r.demand)} · tới trưa ${dayMonth(r.plan.next)}</div>${r.reserve ? `<div class="ck-unit-sub">+ ${r.mustStock ? 'dự trữ' : 'nhập thêm'} ${num(r.reserve)}</div>` : ''}</td>
            <td class="text-right"><strong>${num(r.needed)}</strong> ${esc(r.it.uom)}</td><td>${esc(r.it.pkg)}</td>
            <td class="col-peach col-editable"><div class="edit-cell-wrap">${cell('packages', d.code, r.it, r.packages, can && !sent, `Đề xuất: ${num(r.suggested, 0)} ${r.it.pkgUnit}`)}
                ${r.custom && can && !sent ? `<button class="btn-revert-override" data-do="revert-order" data-sku="${esc(r.it.sku)}" title="Quay về số đề xuất">↺</button>` : ''}</div>
                <div class="ck-unit-sub">${r.packages === null ? 'Cần tồn đầu' : `${esc(r.it.pkgUnit)} = ${num(r.qty)} ${esc(r.it.uom)}`}</div>${sent ? '' : centralNote(r)}</td>
            <td class="text-right cost-col">${vnd(r.it.cost)}</td><td class="text-right cost-col">${r.value === null ? '—' : vnd(r.value)}</td>
            <td>${r.sell ? `<span class="eod-val-tag ${SELL[r.sell.kind][0]}">${sellText(r)}</span><div class="ck-unit-sub">có ${num(r.sell.have)} ${esc(r.it.uom)}</div>` : '—'}</td>
            <td>${sent ? (r.st.received === null ? 'Chờ nhận' : `Đã nhận ${num(r.st.received)}`) : r.packages === 0 ? (r.plan.delivers ? 'Đủ tồn' : `Giao ${dayMonth(r.plan.next)}`) : r.plan.delivers ? 'Chưa gửi' : 'Đặt khẩn'}</td></tr>`).join('');
    }

    // Bếp Trung Tâm còn bao nhiêu kiện cho dòng này; mặt hàng chưa theo dõi thì không hiện.
    function centralNote(r) {
        const k = view.ck[r.it.sku];
        if (!k || !k.tracked) return '';
        const left = Math.floor(k.free / r.it.pkgSize + 1e-6), lack = r.packages > left;
        return `<div class="${lack ? 'lot-note lot-expired' : 'ck-unit-sub'}">${lack ? '⛔ ' : ''}Bếp TT còn ${num(left, 0)} ${esc(r.it.pkgUnit)}</div>`;
    }

    const canCentral = () => isManager() && ['ALL', 'CK'].includes(user.outlet) && view.date === view.today;
    function renderCentral(show) {
        $('ckStockBox').hidden = !show;
        if (!show) return;
        const can = canCentral(), items = allowedItems().filter(i => view.ck[i.sku]), rows = items.map(i => view.ck[i.sku]);
        const sum = (chilled, k) => num(rows.filter(r => r.chilled === chilled).reduce((a, r) => a + (r[k] || 0), 0), 0), cfg = params.centralKitchen;
        $('btnCkFill').hidden = !can;
        $('btnCkDiscard').hidden = !can || !rows.some(r => Inventory.expiry(r.lots).expired);
        $('ckStockNote').textContent = rows.some(r => r.tracked)
            ? `Thịt mát còn ${sum(true, 'stock')} (mức chuẩn ${sum(true, 'target')}), thịt đông và hải sản còn ${sum(false, 'stock')} (mức chuẩn ${sum(false, 'target')}). `
                + `Mức chuẩn = ${num(cfg.chilled.ratio * 100)}% nhu cầu ${cfg.chilled.days} ngày với thịt mát, ${num(cfg.frozen.ratio * 100)}% nhu cầu ${cfg.frozen.days} ngày với thịt đông, cộng 4 chi nhánh.`
            : 'Chưa nhập tồn cho Bếp Trung Tâm nên đơn của chi nhánh chưa bị giới hạn. Bấm "Nhập bù về mức chuẩn" để tạo tồn mẫu.';
        let last = '';
        $('ckStockBody').innerHTML = items.map(it => {
            const k = view.ck[it.sku], x = Inventory.expiry(k.lots), more = Math.max(0, k.target - k.stock);
            const [cls, text] = !k.tracked ? ['', 'Chưa có số'] : x.expired ? ['eod-val-loss', '⛔ Có hàng quá hạn'] : k.stock < k.reserved ? ['eod-val-loss', '⛔ Thiếu để giao']
                : more ? ['', `Nhập bù ${num(more)} là đủ mức chuẩn`] : ['eod-val-ok', '✅ Đủ mức chuẩn'];
            const head = it.group === last ? '' : `<tr class="erp-category-row"><td colspan="10"><strong>${esc(last = it.group)}</strong></td></tr>`;
            return `${head}<tr><td class="item-sub-sku">${esc(it.sku)}</td><td><strong>${esc(it.name)}</strong> <span class="item-sub-sku">${k.chilled ? '❄️ Thịt mát' : '🧊 Đông'} · ${esc(it.uom)}</span></td>
                <td class="text-right">${num(k.opening)}</td><td class="col-peach col-editable"><div class="edit-cell-wrap">${cell('ck-received', 'CK', it, k.received, can, 'Lượng Bếp Trung Tâm nhập trong ngày')}</div></td>
                <td class="text-right">${k.delivered ? `−${num(k.delivered)}` : '—'}</td><td class="text-right">${k.discarded ? `−${num(k.discarded)}` : '—'}</td><td class="text-right">${k.reserved ? num(k.reserved) : '—'}</td>
                <td class="text-right" title="${esc(lotTitle(k.lots))}"><strong>${k.tracked ? num(k.stock) : '—'}</strong>${lotNote(k.lots) || (x.next ? `<div class="ck-unit-sub">hạn gần nhất ${dayMonth(x.next)}</div>` : '')}</td>
                <td class="text-right">${num(k.target)}</td><td><span class="eod-val-tag ${cls}">${text}</span></td></tr>`;
        }).join('') || empty(10, 'Trạm của bạn không phụ trách mặt hàng nào ở kho này.');
    }

    const IST_STATUS = { PENDING: 'Chờ duyệt', REJECTED: 'Bị từ chối', COMPLETED: 'Đã chuyển kho', CANCELLED: 'Đã hủy', EXPIRED: 'Hết hiệu lực' };
    function renderIst() {
        $('btnCreateIST').disabled = user.outlet === 'CK' || !keyItems.some(canItem) || view.date !== view.today;
        $('btnCreateIST').title = view.date === view.today ? '' : 'Phiếu mượn chỉ lập được cho hôm nay';
        const code = outlet();
        const list = view.ist.filter(i => !$('chkFilterISTByOutlet').checked || code === 'CK' || i.lender === code || i.borrower === code);
        const SIDES = [['lender', 'approvedBy', 'approvedAt', 'Bên cho mượn'], ['borrower', 'borrowerApprovedBy', 'borrowerApprovedAt', 'Bên mượn']];
        const canDecide = i => i.status === 'PENDING' && isManager() && (canEditOutlet(i.lender) || canEditOutlet(i.borrower));
        const waiting = view.istWaiting.length, others = [...new Set(view.istWaiting.map(w => w.date).filter(d => d !== view.date))].sort();
        $('istOtherDays').hidden = !others.length;
        $('istOtherDays').innerHTML = `⏳ Ngày khác cũng có phiếu chờ bạn duyệt: ${others.map(d => `<button class="btn-secondary" data-do="open-day" data-day="${d}">${dayMonth(d)}</button>`).join(' ')}`;
        $('istCountBadge').textContent = `${view.ist.filter(i => !['CANCELLED', 'REJECTED', 'EXPIRED'].includes(i.status)).length} phiếu${waiting ? ` · ${waiting} chờ bạn duyệt` : ''}`;
        $('istCardsContainer').innerHTML = list.map(i => {
            const item = bySku.get(i.sku);
            const signs = SIDES.map(([, by, at, name]) => `${name}: ${i[by] ? `✅ ${esc(i[by])} ${esc(i[at])}` : i.status === 'PENDING' ? '⏳ chưa duyệt' : '—'}`).join(' · ');
            const approve = !canDecide(i) ? '' : SIDES.filter(([side, by]) => !i[by] && canEditOutlet(i[side]))
                .map(([side, , , name]) => `<button class="btn-ist-confirm" data-do="ist-approve" data-id="${esc(i.id)}" data-side="${side}">✅ Duyệt ${name.toLowerCase()}</button>`).join('');
            const cancel = i.status === 'PENDING' && (canEditOutlet(i.borrower) || canEditOutlet(i.lender)) && canItem(item);
            return `<div class="ist-card ist-${i.urgency === 'red' ? 'red' : 'yellow'}">
                <div class="ist-card-header"><span class="ist-code">${esc(i.id)}</span><span class="ist-status-badge ${i.status === 'COMPLETED' ? 'approved' : ''}">${IST_STATUS[i.status]}</span></div>
                <div class="ist-route"><strong>${esc(label(i.lender))}</strong> ➔ <strong>${esc(label(i.borrower))}</strong></div>
                <div>${esc(i.item)}: <strong>${num(i.qty)} ${esc(i.uom)}</strong> · ${i.urgency === 'red' ? '🔴 Khẩn cấp' : '🟡 Cảnh báo'}</div>
                <div class="item-sub-sku">${esc(i.reason || 'Không ghi lý do')}</div>
                <div class="item-sub-sku">Lập: ${esc(i.by)} ${esc(i.at)}${i.closedBy && i.status !== 'COMPLETED' ? ` · ${i.status === 'CANCELLED' ? 'Hủy' : 'Từ chối'}: ${esc(i.closedBy)} ${esc(i.closedAt)}` : ''}</div>
                <div class="item-sub-sku">${signs}</div>
                <div class="ist-action-bar">${approve}${canDecide(i) ? `<button class="btn-ist-delete" data-do="ist-reject" data-id="${esc(i.id)}">Từ chối</button>` : ''}
                    ${cancel ? `<button class="btn-ist-delete" data-do="ist-cancel" data-id="${esc(i.id)}">Hủy phiếu</button>` : ''}</div></div>`;
        }).join('') || '<div class="empty-row">Không có phiếu vay mượn nào trong ngày này.</div>';
    }

    const eodCodes = code => ($('eodOutletFilter').value === 'ALL' || code === 'CK' ? Object.keys(view.outlets) : [code]);
    function judge(r, item, s) {
        if (!item.isKey) return s.count === null ? ['', 'Chưa đếm'] : r.over ? ['eod-val-gain', `⚠️ Đếm nhiều hơn lượng có ${num(r.over, 2)}: kiểm tra số nhận`]
            : r.used === null ? ['', 'Lần đếm đầu, làm tồn đầu ngày sau'] : ['eod-val-ok', '✅ Đã đếm'];
        if (r.diff === null) return ['', 'Chưa đủ số liệu'];
        if (r.diff === 0) return ['eod-val-ok', '✅ Khớp'];
        const small = r.value === null ? s.varianceOk : !item.isInt && Math.abs(r.value) <= params.stockPolicy.varianceOkVnd;
        if (small === undefined) return ['', 'Chờ máy chủ đánh giá'];
        if (small) return ['eod-val-ok', '✅ Trong ngưỡng cắt thái'];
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
        const why = view.date > view.today && !(e && e.locked) ? 'Ngày này chưa tới nên chưa khóa sổ được'
            : view.date < view.today && !canBackfill() ? 'Chỉ khóa hoặc mở sổ được hôm nay. Ngày cũ: nhờ quản lý toàn chuỗi.' : '';
        $('btnLockEOD').disabled = !!why;
        $('btnLockEOD').title = why;
        $('btnNextDay').disabled = !(e && e.locked);
        $('fileSales').disabled = !e || e.closed || !!e.previousOpen || !canEnter(code);
        // Mã so số bán lên đầu, rồi tới các mã chỉ đếm theo nhóm.
        const items = allowedItems().sort((a, b) => b.isKey - a.isKey);
        let total = 0, known = 0, all = 0, html = '';
        for (const c of eodCodes(code)) {
            const o = view.outlets[c], open = !o.eod.closed && canEnter(c), prev = o.eod.previousOpen;
            let section = '';
            for (const it of items) {
                const s = o.stock[it.sku], r = Inventory.eodRow(it, s), [cls, text] = judge(r, it, s);
                all++;
                if (it.isKey ? r.diff !== null : s.count !== null) { total += r.value || 0; known++; }
                if ($('chkOnlyVarianceEOD').checked && !r.diff && !r.over) continue;
                if ($('chkUncountedEOD').checked && s.count !== null) continue;
                const title = it.isKey ? 'So số bán với số đếm' : `Chỉ cần đếm: ${it.group}`;
                if (title !== section) {
                    section = title;
                    html += `<tr class="erp-category-row"><td colspan="13"><strong>${esc(title)}</strong></td></tr>`;
                }
                const ordered = o.order.status === 'SENT' && o.order.lines[it.sku] ? o.order.lines[it.sku].packages * it.pkgSize : null;
                const edit = (act, v, on, title) => `<td class="col-peach col-editable"><div class="edit-cell-wrap">${cell(act, c, it, v, on, title)}</div>`;
                html += `<tr class="${cls === 'eod-val-loss' ? 'eod-row-loss' : cls === 'eod-val-gain' ? 'eod-row-surplus' : ''}">
                    <td><strong>${esc(label(c))}</strong></td><td class="item-sub-sku">${esc(it.sku)}</td><td><strong>${esc(it.name)}</strong></td><td class="text-center">${esc(it.uom)}</td>
                    ${s.carried ? `<td class="text-right">${num(s.opening)}${o.eod.previousOpen ? '<div class="override-tag" title="Ngày trước chưa khóa sổ">tạm tính</div>' : ''}</td>`
                        : `${edit('opening', s.hasOpening ? s.opening : null, open && isManager(), 'Lần đầu dùng: nhập tồn đầu')}</td>`}
                    ${edit('received', s.received, open && (ordered !== null || !it.isKey), it.isKey && ordered === null ? 'Chưa có đơn đã gửi' : 'Số thực nhận; không giao thì nhập 0, nhập nhầm thì xóa trống')}${ordered !== null ? `<div class="ck-unit-sub">đặt ${num(ordered)}${ordered && s.received === null ? ' · chưa nhập' : ''}</div>` : ''}</td>
                    <td class="text-right">${s.istIn ? `+${num(s.istIn)}` : '—'}</td><td class="text-right">${s.istOut ? `−${num(s.istOut)}` : '—'}</td>
                    ${!it.isKey ? `<td class="text-right" title="Máy suy ra: có trong ngày trừ số đếm">${r.used === null ? '—' : `${num(r.used, 2)}<div class="ck-unit-sub">đã dùng</div>`}</td>` : `${edit('sold', s.sold, open && !prev, prev ? `Ngày ${dayMonth(prev)} chưa khóa sổ nên chưa nhập số bán được` : 'Số bán/tiêu thụ thật trong ngày')}${s.sold === null ? '<div class="ck-unit-sub">Chưa có số bán</div>' : s.soldSource === 'mo_phong' ? '<div class="ck-unit-sub">mô phỏng</div>' : ''}</td>`}
                    <td class="text-right"><strong>${num(r.book)}</strong></td>
                    ${edit('count', s.count, open, 'Số đếm thực tế')}${s.count === null ? '<div class="ck-unit-sub">Chưa kiểm</div>' : ''}${lotNote(s.lots)}</td>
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

    // ---------- Nhật ký (chỉ quản lý) ----------
    const ACTIONS = { 'forecast.set': 'Nhập số khách', 'override.set': 'Sửa dự trù', 'override.delete': 'Bỏ số sửa dự trù', 'override.reset': 'Bỏ mọi số sửa dự trù',
        'order.line': 'Sửa số kiện đặt', 'order.send': 'Gửi đơn', 'order.reopen': 'Mở lại đơn', 'receipt.set': 'Nhập số nhận', 'opening.set': 'Nhập tồn đầu',
        'consumption.set': 'Nhập số bán', 'count.set': 'Nhập số đếm', 'eod.lock': 'Khóa sổ', 'eod.unlock': 'Mở khóa sổ', 'ist.create': 'Lập phiếu mượn',
        'ist.approve': 'Duyệt phiếu mượn', 'ist.reject': 'Từ chối phiếu mượn', 'ist.cancel': 'Hủy phiếu mượn',
        'ck.receive': 'Nhập kho Bếp TT', 'ck.fill': 'Nhập bù kho Bếp TT', 'ck.discard': 'Bỏ hàng quá hạn ở Bếp TT', 'calibration.apply': 'Đổi định mức', 'calibration.revert': 'Quay về định mức gốc' };
    const FIELDS = { booked_morning: 'Đặt lúc 9h', booked_afternoon: 'Đặt lúc 15h', group_pax: 'Đoàn lúc 9h', group_afternoon: 'Đoàn lúc 15h', actual_pax: 'Khách thực tế',
        ist: 'Phiếu', borrower: 'Bên mượn', qty: 'Số lượng' };
    const STATES = { LOCKED: 'Đã khóa', OPEN: 'Đang mở', SENT: 'Đã gửi', DRAFT: 'Bản nháp' };
    let auditSeq = 0;

    function auditValue(v) {
        if (v === null || v === undefined) return '—';
        if (typeof v === 'number') return num(v, 5);
        if (Array.isArray(v)) return v.map(auditValue).join(' + ');
        if (typeof v === 'object') return Object.entries(v).map(([k, x]) => `${FIELDS[k] || (bySku.get(k) || { name: k }).name}: ${auditValue(x)}`).join('; ') || '—';
        return STATES[v] || IST_STATUS[v] || v;
    }

    async function loadAudit() {
        if (!view || !isManager() || !$('tab-audit').classList.contains('active')) return;
        const seq = ++auditSeq, code = outlet(), day = view.date;
        let res = null;
        try { res = await request(`/api/audit?date=${encodeURIComponent(day)}${code === 'CK' ? '' : `&outlet=${code}`}`); } catch { /* mất mạng */ }
        if (seq !== auditSeq) return;
        const body = $('auditTableBody');
        if (!res || res.status !== 200) { body.innerHTML = empty(8, 'Chưa tải được nhật ký.'); return; }
        const rows = res.body.rows;
        $('auditNote').textContent = `Thao tác ghi trong ngày ${dayMonth(day)} hoặc cho số liệu ngày ${dayMonth(day)}, mới nhất ở trên.`
            + (res.body.more ? ` Chỉ hiện ${res.body.rows.length} dòng mới nhất.` : '');
        body.innerHTML = rows.map(r => `<tr><td>${esc(r.at || '')}</td><td>${esc(r.user)}</td><td>${esc(ACTIONS[r.action] || r.action)}</td><td>${esc(r.outlet || '—')}</td>
            <td>${r.date ? dayMonth(r.date) : '—'}</td><td>${esc(r.sku ? (bySku.get(r.sku) || { name: r.sku }).name : '—')}</td>
            <td>${esc(auditValue(r.old))} → <strong>${esc(auditValue(r.new))}</strong></td><td>${esc(r.reason || '')}</td></tr>`).join('') || empty(8, 'Không có thao tác nào.');
    }

    const menu = d => Inventory.menuRows(d.fc.latest.pax, catalog, params.menu, it => d.row(it).total);
    const buffet = d => Inventory.buffetRows(d.fc.latest.pax, catalog, params.menu, params);
    function renderMenu(d) {
        if (!isManager()) return;
        const rows = d ? menu(d) : [];
        const total = rows.reduce((a, m) => a + m.profit, 0);
        const tickets = d ? buffet(d) : [];
        const gross = total + tickets.reduce((a, t) => a + t.profit, 0), loss = d ? Inventory.shrinkage(catalog, d.state.stock) : null;
        $('menuTotalProfitValue').textContent = d ? vnd(gross) : '—';
        $('menuLossValue').textContent = !d ? '—' : loss.counted ? `−${vnd(loss.value)} (${loss.counted}/${loss.all} mã đã đếm)` : 'chưa có số đếm';
        $('menuNetProfitValue').textContent = d && loss.counted ? vnd(gross - loss.value) : '—';
        $('menuNote').textContent = `Khách buffet (${num(params.menu.tickets.reduce((a, t) => a + t.share, 0) * 100)}%) tính lãi theo giá vé; khách gọi món (${num(params.menu.alcShare * 100)}%) và đồ uống tính theo giá bán. `
            + `Giá vốn vé gồm thịt, xốt, món kèm, rau, cơm, tráng miệng, than và đồ dùng một lần. Tỷ lệ chọn gói, số món gọi và giá vốn của ${catalog.filter(i => i.costSrc === 'giả định').length} mã là giả định.`;
        $('buffetTableBody').innerHTML = tickets.map(t => `<tr><td><strong>${esc(t.name)}</strong></td><td class="text-right">${num(t.guests, 0)}</td><td class="text-right">${vnd(t.price)}</td>
            <td class="text-right">${vnd(t.cost)}</td><td class="text-right">${vnd(t.margin)}</td><td class="text-right"><strong>${vnd(t.profit)}</strong></td></tr>`).join('') || empty(6, 'Chọn một chi nhánh.');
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
        if (act === 'ck-received' && qty !== undefined) return send({ type: 'ck.receive', outletId: 'CK', sku, qty, baseVersion: view.ck[sku].receivedVersion });
        const s = o === 'CK' ? null : view.outlets[o].stock[sku], needsValue = act === 'opening';
        if (qty === undefined || (qty === null && needsValue)) {
            toast(`${item.name}: cần số ${item.isInt || act === 'packages' ? 'nguyên ' : ''}từ 0 trở lên. ${item.isInt || act === 'packages' ? 'Hàng nghìn viết 2000 hoặc 2,000.' : 'Phần lẻ dùng dấu chấm, ví dụ 1.5.'}`, true);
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
        else if (r.chilled) { p1 = 0; p2 = qty; }
        else { p1 = Math.min(qty, Forecast.round(qty * params.defrost.phase1Ratio, item.isInt ? 0 : 1), r.limit ?? Infinity); p2 = Forecast.round(qty - p1, 3); }
        return send({ ...base, type: 'override.set', p1, p2, formulaTotal: r.formulaTotal, baseVersion: ov ? ov.version : 0 });
    }

    function onForecast(e) {
        if (!view) return;
        const v = parseQty(e.target.value, true);
        if (v === undefined || v > 2000) {
            toast('Số khách phải là số nguyên từ 0 đến 2000.', true);
            return render();
        }
        const f = { ...view.outlets[outlet()].forecast, [e.target.id]: v };
        send({ type: 'forecast.set', bookedMorning: f.bookedMorning, bookedAfternoon: f.bookedAfternoon, groupPax: f.groupPax || 0, groupAfternoon: f.groupAfternoon ?? null, actualPax: f.actualPax, baseVersion: f.version });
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
        'ist-approve': b => send({ type: 'ist.approve', istId: b.dataset.id, side: b.dataset.side }),
        'ck-fill': () => { if (confirm(`Nhập bù kho Bếp Trung Tâm ngày ${view.date} về mức chuẩn? Đây là số mô phỏng, sửa lại được từng ô.`)) send({ type: 'ck.fill', outletId: 'CK' }); },
        'ck-discard': () => { if (confirm('Bỏ mọi hàng quá hạn khỏi kho Bếp Trung Tâm? Không hoàn tác được.')) send({ type: 'ck.discard', outletId: 'CK' }); },
        'open-day': b => changeDate(b.dataset.day),
        'ist-reject': b => { const reason = askReason('Lý do từ chối:'); if (reason) send({ type: 'ist.reject', istId: b.dataset.id, reason }); },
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
        const prev = d.state.eod.previousOpen;
        if (prev) return toast(`Chưa gửi được: ngày ${dayMonth(prev)} chưa khóa sổ nên tồn đầu còn là tạm tính. Hãy khóa ngày đó ở Tab 4 trước.`, true);
        const rows = orderRows(d), unknown = rows.filter(r => r.packages === null);
        if (unknown.length) return toast(`Chưa gửi được: ${unknown.length} mặt hàng chưa có tồn đầu. Nhập tồn đầu ở Tab 4 hoặc tự điền số kiện.`, true);
        const short = rows.find(r => r.mustStock && r.qty < r.needed);
        if (short) return toast(`Chưa gửi được: ${short.it.name} không được để hết. Cần đặt ít nhất ${num(short.suggested, 0)} ${short.it.pkgUnit}.`, true);
        const lack = rows.filter(r => { const k = view.ck[r.it.sku]; return k && k.tracked && r.qty > k.free + 1e-6; });
        if (lack.length) return toast(`Chưa gửi được: Bếp Trung Tâm không đủ ${lack.map(r => r.it.name).join(', ')}. Giảm số kiện hoặc chờ Bếp Trung Tâm nhập thêm.`, true);
        if (confirm(`Gửi đơn ngày ${view.date} của ${label(d.code)}?`)) send({ type: 'order.send', lines: rows.map(r => ({ sku: r.it.sku, packages: r.packages })) });
    }

    function toggleLock() {
        if (view.outlets[outlet()].eod.locked) {
            const reason = askReason('Lý do mở khóa sổ (được ghi vào nhật ký):');
            return reason && send({ type: 'eod.unlock', reason });
        }
        if (view.date < view.today) {
            const reason = askReason(`Khóa bù ngày ${view.date}. Lý do khóa bù (được ghi vào nhật ký):`);
            return reason && send({ type: 'eod.lock', reason });
        }
        if (confirm(`Khóa sổ ngày ${view.date} của ${label(outlet())}? Số đếm sẽ thành tồn đầu ngày sau.`)) send({ type: 'eod.lock' });
    }

    async function importSales(file) {
        try {
            const rows = parseSalesCsv(await file.text()), o = outlet(), bad = [], ok = [];
            for (const r of rows) {
                const it = bySku.get(r.sku), qty = it && it.isKey && canItem(it) ? parseCsvQty(r.text, it.isInt) : undefined;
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

    function showTab(id) {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === id));
        document.querySelectorAll('.tab-pane').forEach(p => p.classList.toggle('active', p.id === id));
        loadAudit();
    }

    // ---------- Xuất Excel ----------
    // Mỗi trang: tên, tiêu đề, dòng phụ, tên cột, các dòng.
    function centralSheets() {
        const items = allowedItems().filter(i => view.ck[i.sku]), sent = c => view.outlets[c].order.status === 'SENT', codes = BRANCHES.filter(c => view.outlets[c]);
        const where = `Bếp Trung Tâm | Ngày ${view.date}`, state = ['Còn hạn', 'Sắp hết hạn', 'Quá hạn'];
        return [
            ['1_Ton_Kho', 'TỒN KHO BẾP TRUNG TÂM (THỊT VÀ HẢI SẢN)', `${where} | Ô trống = chưa có số liệu`,
                ['Nhóm', 'SKU', 'Tên', 'Loại', 'ĐVT', 'Tồn đầu', 'Nhập', ...codes.map(c => `Giao ${c}`), 'Tổng giao', 'Đã bỏ', 'Còn lại', 'Chờ giao', 'Mức chuẩn', 'Cần nhập bù', 'Hạn gần nhất', 'Đơn giá', 'Giá trị tồn', 'Nguồn giá'],
                items.map(it => { const k = view.ck[it.sku], x = Inventory.expiry(k.lots);
                    return [it.group, it.sku, it.name, k.chilled ? 'Thịt mát' : 'Đông', it.uom, k.tracked ? k.opening : null, k.received, ...codes.map(c => k.deliveredTo[c] || null), k.delivered || null, k.discarded || null,
                        k.tracked ? k.stock : null, k.reserved || null, k.target, k.tracked ? Forecast.round(Math.max(0, k.target - k.stock), 3) : null, x.next, it.cost, k.tracked ? Math.round(k.stock * it.cost) : null, it.costSrc]; })],
            ['2_Don_Chi_Nhanh', 'TỔNG HỢP ĐƠN CỦA CÁC CHI NHÁNH', `${where} | Đã gửi: ${codes.filter(sent).join(', ') || 'chưa có'}`,
                ['SKU', 'Tên', 'Quy cách', ...codes.map(c => `${c} (kiện)`), 'Tổng kiện', 'Tổng lượng', 'ĐVT', 'Đơn giá', 'Thành tiền'],
                keyItems.filter(canItem).map(it => { const n = codes.map(c => (sent(c) && view.outlets[c].order.lines[it.sku] ? view.outlets[c].order.lines[it.sku].packages : null)), sum = n.reduce((a, x) => a + (x || 0), 0);
                    return [it.sku, it.name, it.pkg, ...n, sum, sum * it.pkgSize, it.uom, it.cost, sum * it.pkgSize * it.cost]; })],
            ['3_Lo_Han_Dung', 'CÁC LÔ ĐANG CÒN, LÔ CŨ TRƯỚC', where, ['SKU', 'Tên', 'ĐVT', 'Ngày nhập', 'Hạn dùng', 'Số lượng', 'Tình trạng', 'Giá trị tồn'],
                items.flatMap(it => (view.ck[it.sku].lots || []).map(l => [it.sku, it.name, it.uom, l[0], l[1], l[2], state[l[3]], Math.round(l[2] * it.cost)]))]
        ];
    }

    function branchSheets(d) {
        const where = `${label(d.code)} | Ngày ${view.date} | Dự báo ${d.fc.latest.pax} khách`;
        return [
            ['1_Du_Tru_Bep', 'BẢNG DỰ TRÙ BẾP', where, ['Nhóm', 'SKU', 'Tên', 'Loại', 'ĐVT', 'Tồn đầu', 'Quá hạn', 'Sắp hết hạn', 'Hạn gần nhất', 'Cách chuẩn bị', 'Đợt 1 (9h)', 'Đợt 2 (15h)', 'Tổng', 'Số máy tính', 'Người sửa'],
                allowedItems().map(it => { const r = d.row(it), st = d.state.stock[it.sku], ov = d.state.overrides[it.sku], x = Inventory.expiry(st.lots);
                    return [it.group, it.sku, it.name, it.type, it.uom, st && st.hasOpening ? st.opening : null, x.expired || null, x.soon || null, x.next, r.chilled ? 'Gọi món, giữ lạnh' : params.defrost.meatGroups.includes(it.group) ? 'Buffet, rã đông' : '',
                        r.chilled ? null : r.p1, r.chilled ? null : r.p2, r.total, r.formulaTotal, ov ? ov.by : '']; })],
            ['2_Dat_Hang_Bep_TT', 'ĐƠN ĐẶT BẾP TRUNG TÂM', `${where} | ${d.state.order.status === 'SENT' ? `Đã gửi ${d.state.order.poCode}` : 'Bản nháp'}`,
                ['SKU', 'Tên', 'ĐVT', 'Lịch giao', 'Tồn đầu', 'Nhu cầu hôm nay', 'Nhu cầu tới lần giao sau', 'Dự trữ', 'Cần bổ sung', 'Quy cách', 'Số kiện', 'Lượng đặt', 'Thành tiền', 'Đã nhận', 'Khả năng bán'],
                orderRows(d).map(r => [r.it.sku, r.it.name, r.it.uom, r.plan.weekly ? 'Hàng tuần' : 'Hàng ngày', r.st.hasOpening ? r.st.opening : null, r.demand, r.plan.horizon, r.reserve, r.needed, r.it.pkg, r.packages, r.qty, r.value, r.st.received, sellText(r)])],
            ['3_Vay_Muon', 'PHIẾU VAY MƯỢN NỘI BỘ', `Ngày ${view.date}`, ['Mã phiếu', 'Lập lúc', 'Cho mượn', 'Mượn', 'SKU', 'Tên', 'Số lượng', 'ĐVT', 'Lý do', 'Trạng thái', 'Người lập'],
                view.ist.map(i => [i.id, i.at, i.lender, i.borrower, i.sku, i.item, i.qty, i.uom, i.reason, IST_STATUS[i.status], i.by])],
            ['4_Kiem_Ke', 'KIỂM KÊ CUỐI NGÀY', `Ngày ${view.date} | Ô trống = chưa có số liệu`, ['Chi nhánh', 'SKU', 'Tên', 'ĐVT', 'Tồn đầu', 'Nhập CK', 'Mượn', 'Cho mượn', 'Đã bán', 'Đã dùng (suy ra)', 'Tồn sổ', 'Đếm thực tế', 'Chênh lệch', 'Giá trị lệch'],
                Object.keys(view.outlets).flatMap(c => allowedItems().sort((a, b) => b.isKey - a.isKey).map(it => { const s = view.outlets[c].stock[it.sku], r = Inventory.eodRow(it, s);
                    return [c, it.sku, it.name, it.uom, s.hasOpening ? s.opening : null, s.received, s.istIn, s.istOut, s.sold, it.isKey ? null : r.used, r.book, s.count, r.diff, r.value]; }))],
            ...(!isManager() ? [] : [['5_Ve_Buffet', 'LÃI GỘP VÉ BUFFET (ƯỚC TÍNH)', where, ['Vé', 'Khách', 'Giá vé', 'Giá vốn/khách', 'Lãi/khách', 'Tổng lãi'],
                [...buffet(d).map(t => [t.name, t.guests, t.price, t.cost, t.margin, t.profit]), ['Trừ thất thoát kiểm kê', null, null, null, null, -Inventory.shrinkage(catalog, d.state.stock).value]]],
            ['6_Thuc_Don', 'PHÂN TÍCH THỰC ĐƠN (ƯỚC TÍNH, KHÔNG PHẢI SỐ BÁN)', where, ['SKU', 'Món', 'Định lượng', 'Số đĩa ước tính', 'Giá vốn', 'Giá bán', 'Lãi/đĩa', 'Tổng lãi', 'Nhóm'],
                menu(d).map(m => [m.sku, m.name, m.unit, m.plates, m.cost, m.price, m.margin, m.profit, m.quadLabel])]])
        ];
    }

    function exportExcel() {
        const code = outlet(), sheets = code === 'CK' ? centralSheets() : branchSheets(branchData(code));
        // Nhân viên quầy không có cột tiền.
        if (!isManager()) for (const s of sheets) {
            const keep = s[3].map(h => !['Thành tiền', 'Giá trị lệch', 'Đơn giá', 'Giá trị tồn', 'Nguồn giá'].includes(h));
            s[3] = s[3].filter((_, i) => keep[i]);
            s[4] = s[4].map(r => r.filter((_, i) => keep[i]));
        }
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
        a.download = `Bao_Cao_KBBQ_${code}_${view.date}.xls`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 1500);
    }

    // Phần đầu phiếu in: chi nhánh, ngày, số khách dự báo, người in.
    function fillPrintHead() {
        if (!view) return;
        const code = outlet(), p = code === 'CK' ? null : branchData(code).fc.latest, tab = document.querySelector('.tab-btn.active span:nth-child(2)').textContent.replace(/^\d+\. /, '');
        const now = new Date(), two = n => String(n).padStart(2, '0');
        $('printHead').innerHTML = `<strong>${esc($('restaurantName').textContent.trim())} · ${esc(tab)}</strong>
            <div>Chi nhánh: <b>${esc(params.outlets.find(o => o.code === code).fullName)}</b> · Ngày: <b>${dayMonth(view.date)}/${view.date.slice(0, 4)}</b>${p ? ` · Dự báo: <b>${p.pax} khách</b> (${p.servedTables} lượt bàn)` : ''}</div>
            <div>Người in: ${esc(user.name)} (${esc(user.username)}) · In lúc ${two(now.getHours())}:${two(now.getMinutes())} ngày ${two(now.getDate())}/${two(now.getMonth() + 1)}/${now.getFullYear()}</div>`;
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
        $('targetDate').addEventListener('change', e => { if (e.target.value) changeDate(e.target.value); else if (server) e.target.value = server.date; });
        $('outletSelect').addEventListener('change', render);
        PAX_FIELDS.forEach(id => $(id).addEventListener('change', onForecast));
        document.querySelectorAll('.tab-btn').forEach(b => b.addEventListener('click', () => showTab(b.dataset.tab)));
        $('searchInput').addEventListener('input', render);
        ['chkOnlyPrep', 'chkExpiry', 'chkFilterISTByOutlet', 'eodOutletFilter', 'chkOnlyVarianceEOD', 'chkUncountedEOD'].forEach(id => $(id).addEventListener('change', render));
        $('categoryFilters').addEventListener('click', e => { if (e.target.dataset.cat) { group = e.target.dataset.cat; render(); } });
        $('menuQuadrantFilters').addEventListener('click', e => { if (e.target.dataset.quad) { quad = e.target.dataset.quad; render(); } });
        $('btnResetAllOverrides').addEventListener('click', () => { if (confirm('Bỏ mọi số sửa tay của chi nhánh trong ngày này?')) send({ type: 'override.reset' }); });
        $('btnSendOrderCK').addEventListener('click', sendOrder);
        $('btnLockEOD').addEventListener('click', toggleLock);
        $('btnNextDay').addEventListener('click', () => { showTab('tab-ck-order'); changeDate(Inventory.addDays(view.date, 1)); });
        $('fileSales').addEventListener('change', e => { const f = e.target.files[0]; e.target.value = ''; if (f) importSales(f); });
        $('btnPrintSheet').addEventListener('click', () => window.print());
        window.addEventListener('beforeprint', fillPrintHead);
        $('btnTogglePax').addEventListener('click', e => e.currentTarget.setAttribute('aria-expanded', document.body.classList.toggle('show-pax')));
        $('btnExportExcel').addEventListener('click', exportExcel);

        const main = document.querySelector('main');
        main.addEventListener('change', e => { if (e.target.matches('.erp-cell-input')) onCell(e.target); });
        main.addEventListener('keydown', e => { if (e.key !== 'Enter' || !e.target.matches('.erp-cell-input')) return;
            // Enter ở cột đếm, cột nhận: sang ô cùng cột ở dòng dưới, để nhập liền một mạch.
            const cells = ['count', 'received', 'ck-received'].includes(e.target.dataset.act) ? [...main.querySelectorAll(`[data-act="${e.target.dataset.act}"]:enabled`)] : [];
            const next = cells[cells.indexOf(e.target) + 1];
            if (next) next.focus(); else e.target.blur();
        });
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
            if (!qty) return toast(it.isInt ? 'Số lượng phải là số nguyên lớn hơn 0.' : 'Số lượng không hợp lệ. Phần lẻ dùng dấu chấm, ví dụ 1.5.', true);
            if ($('modalLender').value === $('modalBorrower').value) return toast('Hai chi nhánh phải khác nhau.', true);
            close();
            send({ type: 'ist.create', lender: $('modalLender').value, borrower: $('modalBorrower').value, sku: it.sku, qty, urgency: $('modalUrgency').value, reason: $('modalReason').value });
        });

        window.addEventListener('online', sync);
        document.addEventListener('visibilitychange', () => { if (!document.hidden) sync(); });
        start().then(function poll() {
            setTimeout(() => { Promise.resolve(sync()).finally(poll); }, (params ? params.syncIntervalMinutes : 1) * 60000);
        });
        (function watch() { setTimeout(() => Promise.resolve(checkNews()).finally(watch), params ? params.newsSeconds * 1000 : 5000); })();
        // Còn thao tác chờ gửi thì thử lại sớm hơn chu kỳ thường.
        setInterval(() => { if (user && queue.ops().length && !queue.running) sync(); }, 15000);
    }
    init();
})();
