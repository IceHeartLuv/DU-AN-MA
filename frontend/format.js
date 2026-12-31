// Hiển thị số và thoát ký tự đặc biệt trước khi đưa vào HTML/XML.
(function (root, factory) {
    const api = factory();
    if (typeof module === 'object' && module.exports) module.exports = api;
    else root.Format = api;
})(typeof self !== 'undefined' ? self : this, function () {
    'use strict';
    const MAP = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };

    const escapeHtml = v => (v === null || v === undefined ? '' : String(v)).replace(/[&<>"']/g, c => MAP[c]);
    // XML 1.0 không cho phép ký tự điều khiển.
    const escapeXml = v => escapeHtml(String(v === null || v === undefined ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, ''));

    function num(v, digits = 1) {
        return v === null || v === undefined || Number.isNaN(v) ? '—' : Number(v).toLocaleString('en-US', { maximumFractionDigits: digits }).replace(/^-0$/, '0');
    }
    const vnd = v => `${num(v, 0)} đ`;
    const signed = (v, digits = 1) => (v > 0 ? '+' : '') + num(v, digits);

    // '' -> null (xóa số); số âm hoặc không phải số -> undefined (không hợp lệ).
    function toQty(t, isInt) {
        if (t === '') return null;
        const v = Number(t);
        if (!Number.isFinite(v) || v < 0 || v > 100000 || (isInt && !Number.isInteger(v))) return undefined;
        return Math.round(v * 1000) / 1000;
    }

    // Ô nhập tay, kiểu quốc tế: 1.5 là một rưỡi, 2,000 là hai nghìn.
    // Số gõ kiểu khác hoặc không rõ nghĩa (1,5; 1,500 kg; 2.000 lon) thì từ chối thay vì đoán.
    function parseQty(text, isInt) {
        const t = String(text).trim();
        if (isInt && t.includes('.')) return undefined;
        if (!t.includes(',')) return toQty(t, isInt);
        const clear = isInt || t.includes('.') || t.indexOf(',') !== t.lastIndexOf(',');
        return clear && /^[1-9]\d{0,2}(,\d{3})+(\.\d+)?$/.test(t) ? toQty(t.replace(/,/g, ''), isInt) : undefined;
    }

    // Số trong CSV do máy xuất: dấu chấm hoặc phẩy đều là phần thập phân; 2.000 với hàng đếm chiếc thì từ chối.
    function parseCsvQty(text, isInt) {
        const t = String(text).trim();
        if (isInt && /^\d{1,3}[.,]\d{3}$/.test(t)) return undefined;
        return toQty(t.replace(',', '.'), isInt);
    }

    // CSV số bán: cần cột SKU và Qty (hoặc So_Luong). Chấp nhận dấu , hoặc ;
    function parseSalesCsv(text) {
        const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/).filter(l => l.trim());
        if (!lines.length) throw new Error('File rỗng.');
        const sep = lines[0].includes(';') ? ';' : ',';
        // Dấu phân cách nằm trong ngoặc kép là một phần của ô.
        const cells = l => (l + sep).match(sep === ';' ? /("[^"]*"|[^;"])*;/g : /("[^"]*"|[^,"])*,/g).map(c => c.slice(0, -1).trim().replace(/^"|"$/g, ''));
        const head = cells(lines[0]).map(h => h.toLowerCase());
        const iSku = head.indexOf('sku');
        const iQty = head.findIndex(h => h === 'qty' || h === 'so_luong');
        if (iSku < 0 || iQty < 0) throw new Error('File cần có cột SKU và Qty.');
        return lines.slice(1).map(l => ({ sku: cells(l)[iSku], text: cells(l)[iQty] || '' }));
    }

    return { escapeHtml, escapeXml, num, vnd, signed, parseQty, parseCsvQty, parseSalesCsv };
});
