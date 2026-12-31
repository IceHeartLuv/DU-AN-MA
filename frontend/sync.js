// Hàng đợi thao tác: ghi vào bộ nhớ trình duyệt trước, gửi máy chủ sau, mất mạng vẫn giữ.
(function (root, factory) {
    const api = factory();
    if (typeof module === 'object' && module.exports) module.exports = api;
    else root.Sync = api;
})(typeof self !== 'undefined' ? self : this, function () {
    'use strict';
    const RECORD = {
        'forecast.set': 'forecast', 'override.set': 'override', 'override.delete': 'override', 'order.line': 'order',
        'receipt.set': 'receipt', 'opening.set': 'opening', 'consumption.set': 'sold', 'count.set': 'count', 'ck.receive': 'ck'
    };
    const recordKey = op => (RECORD[op.type] ? [RECORD[op.type], op.date, op.outletId, op.sku || ''].join('|') : null);

    // Không dùng crypto.randomUUID: hàm đó không có khi mở web qua http://<IP mạng nội bộ>.
    function newId() {
        const b = crypto.getRandomValues(new Uint8Array(16));
        return Array.from(b, x => x.toString(16).padStart(2, '0')).join('');
    }

    class Queue {
        // send(op) trả {status, body}; ném lỗi khi mất mạng.
        constructor(storage, username, send) {
            Object.assign(this, { storage, send, prefix: `kbbq_op|${username}|`, sending: null, running: null });
        }

        list() {
            const out = [];
            for (let i = 0; i < this.storage.length; i++) {
                const k = this.storage.key(i);
                if (!k.startsWith(this.prefix)) continue;
                try { out.push({ key: k, op: JSON.parse(this.storage.getItem(k)) }); } catch { /* bản ghi hỏng: bỏ qua */ }
            }
            return out.sort((a, b) => (a.key < b.key ? -1 : 1));
        }

        ops() { return this.list().map(e => e.op); }

        add(op) {
            const rec = recordKey(op);
            const all = this.list();
            const last = all[all.length - 1];
            // Sửa liên tiếp cùng một ô: chỉ giữ lần cuối, vẫn so với phiên bản nhìn thấy lúc đầu.
            if (rec && last && recordKey(last.op) === rec && last.op.opId !== this.sending) {
                this.storage.setItem(last.key, JSON.stringify({ ...op, opId: newId(), baseVersion: last.op.baseVersion }));
                return;
            }
            if (!rec && all.some(e => JSON.stringify({ ...e.op, opId: 0 }) === JSON.stringify({ ...op, opId: 0 }))) return;
            const seq = last ? Number(last.key.slice(this.prefix.length)) + 1 : 1;
            this.storage.setItem(this.prefix + String(seq).padStart(9, '0'), JSON.stringify({ ...op, opId: newId() }));
        }

        // Gửi lần lượt theo thứ tự. Trả {online, needLogin, done, rejected}.
        flush() {
            if (!this.running) this.running = this._flush().finally(() => { this.running = null; });
            return this.running;
        }

        async _flush() {
            const out = { online: true, needLogin: false, done: [], rejected: [] };
            for (let e = this.list()[0]; e; e = this.list()[0]) {
                this.sending = e.op.opId;
                let res;
                try {
                    res = await this.send(e.op);
                } catch {
                    out.online = false;
                    break;
                } finally {
                    this.sending = null;
                }
                if (res.status === 401) { out.needLogin = true; break; }
                if (res.status >= 500 || res.status === 429) { out.online = false; break; }
                const ok = res.status === 200;
                const now = this.storage.getItem(e.key);
                if (now && JSON.parse(now).opId === e.op.opId) this.storage.removeItem(e.key);
                (ok ? out.done : out.rejected).push({ op: e.op, body: res.body });
                const rec = recordKey(e.op);
                if (ok && rec) {
                    for (const later of this.list()) {
                        if (recordKey(later.op) === rec) {
                            this.storage.setItem(later.key, JSON.stringify({ ...later.op, baseVersion: res.body.version || 0 }));
                        }
                    }
                }
            }
            return out;
        }
    }

    // Đắp các thao tác chưa gửi lên dữ liệu máy chủ để hiển thị ngay.
    function overlay(state, ops) {
        const s = structuredClone(state);
        for (const op of ops) {
            if (op.type === 'ck.receive' && op.date === s.date && s.ck && s.ck[op.sku]) s.ck[op.sku].received = op.qty;
            const o = op.date === s.date && s.outlets[op.outletId];
            if (!o) continue;
            const st = op.sku && o.stock[op.sku];
            if (op.type === 'forecast.set') {
                for (const k of ['bookedMorning', 'bookedAfternoon', 'groupPax', 'groupAfternoon', 'actualPax']) o.forecast[k] = op[k];
            } else if (op.type === 'override.set') {
                o.overrides[op.sku] = { version: 0, ...o.overrides[op.sku], p1: op.p1, p2: op.p2, formulaTotal: op.formulaTotal, by: 'chờ gửi' };
            } else if (op.type === 'override.delete') delete o.overrides[op.sku];
            else if (op.type === 'override.reset') o.overrides = {};
            else if (op.type === 'order.line') {
                if (op.packages === null) delete o.order.lines[op.sku];
                else o.order.lines[op.sku] = { version: 0, ...o.order.lines[op.sku], packages: op.packages, custom: true, by: 'chờ gửi' };
            } else if (['receipt.set', 'opening.set', 'consumption.set', 'count.set'].includes(op.type)) delete st.varianceOk; // máy chủ chưa đánh giá số mới
            if (op.type === 'receipt.set') st.received = op.qty;
            else if (op.type === 'opening.set') Object.assign(st, { opening: op.qty, hasOpening: true });
            else if (op.type === 'consumption.set') st.sold = op.qty;
            else if (op.type === 'count.set') st.count = op.qty;
        }
        return s;
    }

    return { Queue, overlay, recordKey };
});
