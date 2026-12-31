# -*- coding: utf-8 -*-
"""Máy chủ web và API cho chuỗi K-BBQ."""
import ctypes
import glob
import hashlib
import json
import os
import re
import sqlite3
import socket
import sys
import threading
import traceback
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SERVER_DIR)
import auth  # noqa: E402
import database  # noqa: E402
import forecast_core  # noqa: E402
import service  # noqa: E402
from errors import ApiError  # noqa: E402

DOC_ROOT = os.path.join(database.ROOT_DIR, 'frontend')
MAX_BODY = 256 * 1024
COOKIE = 'kbbq_session'
PORTS = [8080, 8000, 8001, 8002, 8003, 8004]
CSP = ("default-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
       "img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")


def code_stamp():
    """Dấu vân tay của mã máy chủ và cấu hình. Hai thứ này chỉ được nạp lúc khởi động, còn frontend/ luôn đọc mới từ đĩa."""
    h = hashlib.sha256()
    for path in sorted(glob.glob(os.path.join(SERVER_DIR, '*.py')) + glob.glob(os.path.join(database.CONFIG_DIR, '*.json'))):
        with open(path, 'rb') as f:
            h.update(os.path.basename(path).encode() + f.read())
    return h.hexdigest()


STARTED_WITH = code_stamp()


def disable_windows_quickedit():
    """Tắt QuickEdit để việc bấm chuột vào cửa sổ CMD không làm máy chủ tạm dừng."""
    if os.name != 'nt':
        return
    try:
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-10)
        mode = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            k.SetConsoleMode(h, (mode.value & ~0x0040) | 0x0080)
    except Exception:
        pass


def _reject_constant(name):
    raise ValueError(f'{name} không hợp lệ')


class Handler(SimpleHTTPRequestHandler):
    server_version = 'KBBQ'
    sys_version = ''
    timeout = 30
    params = None
    # Khai báo cứng: registry Windows có thể gán .js là text/plain, khi đó trình duyệt không chạy.
    extensions_map = {'': 'application/octet-stream', '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
                      '.js': 'text/javascript; charset=utf-8'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DOC_ROOT, **kwargs)

    def log_message(self, fmt, *args):
        if args and str(args[1:2]) >= "('4":
            super().log_message(fmt, *args)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', CSP)
        self.send_header('Referrer-Policy', 'same-origin')
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404)

    def _json(self, data, status=200, cookie=None):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        if cookie is not None:
            age = auth.SESSION_SECONDS if cookie else 0
            self.send_header('Set-Cookie', f'{COOKIE}={cookie}; Path=/; HttpOnly; SameSite=Strict; Max-Age={age}')
        self.end_headers()
        self.wfile.write(body)

    def _token(self):
        try:
            c = SimpleCookie(self.headers.get('Cookie', ''))
        except Exception:
            return None
        return c[COOKIE].value if COOKIE in c else None

    def _body(self):
        if self.headers.get_content_type() != 'application/json':
            raise ApiError(415, 'Cần gửi JSON.')
        # Trình duyệt luôn gửi Origin với POST; trang khác nguồn không được dùng phiên đăng nhập này.
        origin = self.headers.get('Origin')
        if origin and urlparse(origin).netloc != self.headers.get('Host'):
            raise ApiError(403, 'Yêu cầu đến từ trang khác.')
        try:
            length = int(self.headers.get('Content-Length', ''))
        except ValueError:
            raise ApiError(411, 'Thiếu độ dài nội dung.')
        if not 0 < length <= MAX_BODY:
            self.close_connection = True
            raise ApiError(413, 'Nội dung quá lớn hoặc rỗng.')
        try:
            data = json.loads(self.rfile.read(length).decode('utf-8'), parse_constant=_reject_constant)
        except (ValueError, RecursionError):
            raise ApiError(400, 'JSON không hợp lệ.')
        if not isinstance(data, dict):
            raise ApiError(400, 'JSON phải là một đối tượng.')
        return data

    def _api(self, action):
        conn = None
        try:
            conn = database.connect()
            self._json(*action(conn))
        except ApiError as e:
            self._json(e.body, e.status)
        except sqlite3.OperationalError:
            traceback.print_exc()
            self._json({'ok': False, 'error': 'CSDL đang bận, vui lòng thử lại.'}, 503)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            traceback.print_exc()
            self._json({'ok': False, 'error': 'Lỗi máy chủ.'}, 500)
        finally:
            if conn:
                conn.close()

    def _user(self, conn):
        user = auth.user_from_token(conn, self._token())
        if not user:
            raise ApiError(401, 'Cần đăng nhập.')
        return user

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path.rstrip('/')
        if path == '/api/bootstrap':
            return self._api(self._bootstrap)
        if path == '/api/state':
            day = parse_qs(url.query).get('date', [None])[0]
            return self._api(lambda c: (service.get_state(c, self._user(c), self.params, day),))
        if path == '/api/version':
            return self._api(lambda c: ({'ok': bool(self._user(c)), 'rev': service.revision(c)},))
        if path == '/api/audit':
            q = parse_qs(url.query)
            day, outlet = q.get('date', [None])[0], q.get('outlet', [None])[0]
            return self._api(lambda c: (service.audit_rows(c, self._user(c), self.params, day, outlet),))
        if path == '/api/calibration':
            return self._api(self._calibration)
        if path.startswith('/api/'):
            return self._json({'ok': False, 'error': 'Không có API này.'}, 404)
        if path == '' or re.fullmatch(r'/[0-4]', path):
            self.path = '/index.html'
        return super().do_GET()

    def _bootstrap(self, conn):
        user = self._user(conn)
        params = service.visible_params(self.params, user)
        return ({'ok': True, 'user': user, 'params': params, 'catalog': service.catalog(conn, auth.Access(user, self.params).manager),
                 'today': service.today(), 'stale': code_stamp() != STARTED_WITH},)

    def _calibration(self, conn):
        self._user(conn)
        rows = service.calibration_proposals(conn, self.params)
        return ({'ok': True, 'items': [{k: v for k, v in r.items() if k != '_samples'} for r in rows]},)

    def do_POST(self):
        path = urlparse(self.path).path.rstrip('/')
        if path == '/api/login':
            return self._api(self._login)
        if path == '/api/logout':
            return self._api(self._logout)
        if path == '/api/op':
            return self._api(lambda c: (service.run_op(c, self._user(c), self.params, self._body()),))
        self.close_connection = True
        self._json({'ok': False, 'error': 'Không có API này.'}, 404)

    def _login(self, conn):
        b = self._body()
        if not isinstance(b.get('username'), str) or not isinstance(b.get('password'), str) or len(b['password']) > 200:
            raise ApiError(400, 'Thiếu tên tài khoản hoặc mật khẩu.')
        token, user = auth.login(conn, b['username'], b['password'], self.client_address[0])
        return {'ok': True, 'user': user}, 200, token

    def _logout(self, conn):
        self._body()
        auth.logout(conn, self._token())
        return {'ok': True}, 200, ''


class Server(ThreadingHTTPServer):
    allow_reuse_address = False
    daemon_threads = True


class ServerV6(Server):
    address_family = socket.AF_INET6


def serve(port):
    """Mở một cổng. Cổng bận thì báo, không đụng tới chương trình đang dùng nó."""
    try:
        server = Server(('0.0.0.0', port), Handler)
    except OSError as e:
        print(f'[CỔNG BẬN] {port}: {e.strerror}. Bỏ qua cổng này.')
        return None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        threading.Thread(target=ServerV6(('::1', port), Handler).serve_forever, daemon=True).start()
    except OSError:
        pass
    print(f'[ĐANG CHẠY] http://localhost:{port}/')
    return server


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8')
    disable_windows_quickedit()
    database.init_db()
    database.prune_dumps(database.DB_PATH)
    Handler.params = forecast_core.load_params()
    conn = database.connect()
    if not conn.execute('SELECT 1 FROM tbl_users WHERE active = 1').fetchone():
        print('\n[CHƯA CÓ TÀI KHOẢN] Tạo tài khoản quản lý trước khi đăng nhập:\n'
              '  python server/manage_users.py add beptruong --name "Bếp trưởng" --station STATION_CHEF --outlet ALL\n')
    conn.close()
    ports = [int(p) for p in os.environ.get('KBBQ_PORTS', '').split(',') if p] or PORTS
    if not [s for s in map(serve, ports) if s]:
        sys.exit('Không mở được cổng nào.')
    print('Nhấn Ctrl+C để dừng.')
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        print('Đã dừng.')


if __name__ == '__main__':
    main()
