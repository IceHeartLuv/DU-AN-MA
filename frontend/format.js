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
        return v === null || v === undefined || Number.isNaN(v) ? '—' : Number(v).toLocaleString('vi-VN', { maximumFractionDigits: digits });
    }
    const vnd = v => `${num(v, 0)} đ`;
    const signed = (v, digits = 1) => (v > 0 ? '+' : '') + num(v, digits);

    // '' -> null (xóa số); số âm hoặc không phải số -> undefined (không hợp lệ).
    function parseQty(text, isInt) {
        const t = String(text).trim().replace(',', '.');
        if (t === '') return null;
        const v = Number(t);
        if (!Number.isFinite(v) || v < 0 || v > 100000 || (isInt && !Number.isInteger(v))) return undefined;
        return Math.round(v * 1000) / 1000;
    }

    // CSV số bán: cần cột SKU và Qty (hoặc So_Luong). Chấp nhận dấu , hoặc ;
    function parseSalesCsv(text) {
        const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/).filter(l => l.trim());
        if (!lines.length) throw new Error('File rỗng.');
        const sep = lines[0].includes(';') ? ';' : ',';
        const cells = l => l.split(sep).map(c => c.trim().replace(/^"|"$/g, ''));
        const head = cells(lines[0]).map(h => h.toLowerCase());
        const iSku = head.indexOf('sku');
        const iQty = head.findIndex(h => h === 'qty' || h === 'so_luong');
        if (iSku < 0 || iQty < 0) throw new Error('File cần có cột SKU và Qty.');
        return lines.slice(1).map(l => ({ sku: cells(l)[iSku], text: cells(l)[iQty] || '' }));
    }

    return { escapeHtml, escapeXml, num, vnd, signed, parseQty, parseSalesCsv };
});
