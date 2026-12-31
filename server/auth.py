# -*- coding: utf-8 -*-
"""Tài khoản, phiên đăng nhập và phân quyền."""
import hashlib
import hmac
import os
import secrets
import threading
import time

from errors import ApiError

ITERATIONS = 600_000
SESSION_SECONDS = 12 * 3600
MAX_FAILS = 5
MAX_FAILS_PER_IP = 30
LOCK_SECONDS = 300
MIN_PASSWORD = 8

_fails = {}
_fails_lock = threading.Lock()


def _hash(password, salt, iterations):
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)


def set_user(conn, username, password, display_name, station, outlet_id):
    if len(password) < MIN_PASSWORD:
        raise ValueError(f'Mật khẩu phải có ít nhất {MIN_PASSWORD} ký tự')
    salt = os.urandom(16)
    conn.execute('INSERT INTO tbl_users VALUES (?, ?, ?, ?, ?, ?, ?, 1) ON CONFLICT (username) DO UPDATE SET '
                 'display_name = excluded.display_name, station = excluded.station, outlet_id = excluded.outlet_id, '
                 'pw_salt = excluded.pw_salt, pw_hash = excluded.pw_hash, pw_iterations = excluded.pw_iterations, active = 1',
                 (username, display_name, station, outlet_id, salt, _hash(password, salt, ITERATIONS), ITERATIONS))
    conn.execute('DELETE FROM tbl_sessions WHERE username = ?', (username,))


def _blocked(key, limit):
    count, until = _fails.get(key, (0, 0))
    if until and until < time.time():
        _fails.pop(key, None)
        return False
    return count >= limit


def login(conn, username, password, ip):
    username = username.strip().lower()
    keys = ((('u', username, ip), MAX_FAILS), (('ip', ip), MAX_FAILS_PER_IP))
    with _fails_lock:
        if any(_blocked(k, n) for k, n in keys):
            raise ApiError(429, 'Đăng nhập sai quá nhiều lần. Vui lòng thử lại sau 5 phút.')
    row = conn.execute('SELECT * FROM tbl_users WHERE username = ? AND active = 1', (username,)).fetchone()
    # Vẫn băm khi không có tài khoản để thời gian trả lời không lộ tên nào tồn tại.
    salt, iterations = (row['pw_salt'], row['pw_iterations']) if row else (b'0' * 16, ITERATIONS)
    ok = hmac.compare_digest(_hash(password, salt, iterations), row['pw_hash'] if row else b'\0' * 32)
    with _fails_lock:
        for k, _ in keys:
            if ok and row:
                _fails.pop(k, None)
            else:
                _fails[k] = (_fails.get(k, (0, 0))[0] + 1, time.time() + LOCK_SECONDS)
    if not (ok and row):
        raise ApiError(401, 'Sai tên tài khoản hoặc mật khẩu.')
    token = secrets.token_urlsafe(32)
    conn.execute('DELETE FROM tbl_sessions WHERE expires_at < ?', (time.time(),))
    conn.execute('INSERT INTO tbl_sessions VALUES (?, ?, ?)', (_token_hash(token), username, time.time() + SESSION_SECONDS))
    return token, public_user(row)


def _token_hash(token):
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def logout(conn, token):
    if token:
        conn.execute('DELETE FROM tbl_sessions WHERE token_hash = ?', (_token_hash(token),))


def public_user(row):
    return {'username': row['username'], 'name': row['display_name'], 'station': row['station'], 'outlet': row['outlet_id']}


def user_from_token(conn, token):
    if not token:
        return None
    row = conn.execute('SELECT u.* FROM tbl_sessions s JOIN tbl_users u USING (username) '
                       'WHERE s.token_hash = ? AND s.expires_at > ? AND u.active = 1',
                       (_token_hash(token), time.time())).fetchone()
    return public_user(row) if row else None


class Access:
    """Quyền của một người dùng, dựa trên trạm bếp và chi nhánh."""

    def __init__(self, user, params):
        self.user = user
        self.station = params['stations'][user['station']]
        self.manager = bool(self.station.get('manager'))
        self.chain = user['outlet'] == 'ALL'

    def can_read(self, outlet):
        return self.chain or self.user['outlet'] in (outlet, 'CK')

    def outlet(self, outlet):
        if not (self.chain or self.user['outlet'] == outlet):
            raise ApiError(403, f'Tài khoản không được sửa dữ liệu của {outlet}.')

    def item(self, item):
        groups = self.station['groups']
        if groups != 'ALL' and item['item_group'] not in groups:
            raise ApiError(403, f"Trạm của bạn không phụ trách nhóm {item['item_group']}.")

    def need_manager(self):
        if not self.manager:
            raise ApiError(403, 'Chỉ quản lý được thực hiện thao tác này.')

    def need_chain_manager(self):
        self.need_manager()
        if not self.chain:
            raise ApiError(403, 'Chỉ quản lý toàn chuỗi được đổi định mức chung.')
