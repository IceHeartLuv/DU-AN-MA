# -*- coding: utf-8 -*-
import os
import sys
import re
import json
import socket
import ctypes
import threading
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler


def disable_windows_quickedit():
    """Tắt chế độ QuickEdit của cửa sổ CMD trên Windows để khi người dùng click chuột vào màn hình đen copy link thì Server KHÔNG bị treo (Pause)."""
    if os.name == 'nt':
        try:
            kernel32 = ctypes.windll.kernel32
            stdin_handle = kernel32.GetStdHandle(-10)  # STD_INPUT_HANDLE
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(stdin_handle, ctypes.byref(mode)):
                ENABLE_QUICK_EDIT_MODE = 0x0040
                ENABLE_EXTENDED_FLAGS = 0x0080
                new_mode = (mode.value & ~ENABLE_QUICK_EDIT_MODE) | ENABLE_EXTENDED_FLAGS
                kernel32.SetConsoleMode(stdin_handle, new_mode)
        except Exception:
            pass

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
if SERVER_DIR not in sys.path:
    sys.path.insert(0, SERVER_DIR)

import database

DOC_ROOT = os.path.abspath(os.path.join(SERVER_DIR, '..', 'frontend'))


class ChainRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, default_branch=None, **kwargs):
        self.default_branch = default_branch
        super().__init__(*args, directory=DOC_ROOT, **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        clean_path = parsed.path.rstrip('/')

        # 1. REST API: GET /api/state?date=YYYY-MM-DD
        if clean_path == '/api/state':
            qs = parse_qs(parsed.query)
            plan_date = qs.get('date', ['2026-10-29'])[0]
            try:
                res = database.get_full_state(plan_date)
                self._send_json(res, 200)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 500)
            return

        # 2. Định tuyến đường dẫn chi nhánh: /0, /1, /2, /3, /4 hoặc /
        match = re.match(r'^/([0-4])$', clean_path)
        if match or clean_path == '' or clean_path == '/':
            index_file = os.path.join(DOC_ROOT, 'index.html')
            if os.path.exists(index_file):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                with open(index_file, 'rb') as f:
                    content = f.read()
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        clean_path = parsed.path.rstrip('/')

        content_length = int(self.headers.get('Content-Length', 0))
        raw_body = self.rfile.read(content_length).decode('utf-8') if content_length > 0 else '{}'
        try:
            payload = json.loads(raw_body)
        except Exception:
            payload = {}

        try:
            if clean_path == '/api/override':
                res = database.save_override_action(payload)
                self._send_json(res, 200)
            elif clean_path == '/api/ck-order':
                res = database.save_ck_order_action(payload)
                self._send_json(res, 200)
            elif clean_path == '/api/ist':
                res = database.save_ist_action(payload)
                self._send_json(res, 200)
            elif clean_path == '/api/eod':
                res = database.save_eod_action(payload)
                self._send_json(res, 200)
            elif clean_path == '/api/calibrate-bom':
                res = database.save_bom_calibration_action(payload)
                self._send_json(res, 200)
            else:
                self._send_json({"ok": False, "error": "Unknown API endpoint"}, 404)
        except Exception as e:
            self._send_json({"ok": False, "error": str(e)}, 500)


def make_handler(branch_num):
    def handler(*args, **kwargs):
        return ChainRequestHandler(*args, default_branch=branch_num, **kwargs)
    return handler


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = False
    daemon_threads = True


class ReusableThreadingHTTPServerV6(ThreadingHTTPServer):
    address_family = socket.AF_INET6
    allow_reuse_address = False
    daemon_threads = True


def start_server(port, branch_num=None):
    try:
        handler_cls = make_handler(branch_num)
        server = ReusableThreadingHTTPServer(('0.0.0.0', port), handler_cls)
        # Mở đồng thời kênh IPv6 (::1) để trình duyệt Edge/Chrome gọi localhost không bị trễ
        try:
            server_v6 = ReusableThreadingHTTPServerV6(('::1', port), handler_cls)
            t_v6 = threading.Thread(target=server_v6.serve_forever, daemon=True)
            t_v6.start()
        except Exception:
            pass
        print(f"[ONLINE] Server listening on http://localhost:{port}/ and http://127.0.0.1:{port}/ (Branch: {branch_num if branch_num is not None else 'Dynamic /n'})")
        server.serve_forever()
    except Exception as e:
        print(f"[WARNING] Could not bind port {port}: {e}")


if __name__ == '__main__':
    disable_windows_quickedit()
    print("[INIT] Initializing SQLite Enterprise Database (data/kbbq_erp.db)...")
    database.init_db()
    print("[INIT] SQLite Database initialized & Master Catalog seeded successfully!")

    ports_to_run = [
        (80, None),      # Standard HTTP: http://PRJ1restaurant/0, /1, /2, /3, /4
        (8080, None),    # Dev port: http://PRJ1restaurant:8080/0, /1, /2, /3, /4
        (8000, 0),       # Bep Trung Tam: http://PRJ1restaurant:8000/
        (8001, 1),       # Nha Hang 1: http://PRJ1restaurant:8001/
        (8002, 2),       # Nha Hang 2: http://PRJ1restaurant:8002/
        (8003, 3),       # Nha Hang 3: http://PRJ1restaurant:8003/
        (8004, 4),       # Nha Hang 4: http://PRJ1restaurant:8004/
        (2, 2),          # Port 2 directly
        (3, 3),          # Port 3 directly
        (4, 4),          # Port 4 directly
    ]

    threads = []
    for port, branch in ports_to_run:
        t = threading.Thread(target=start_server, args=(port, branch), daemon=True)
        t.start()
        threads.append(t)

    print("\n=======================================================")
    print(" K-BBQ PRIME CHAIN SERVER + SQLITE API RUNNING!")
    print(" Database: data/kbbq_erp.db (9 Tables Active)")
    print(" Truy cap ngay bằng LOCALHOST (Khong can cau hinh hosts):")
    print("  - Toan chuoi (Port 8080): http://localhost:8080/")
    print("  - Bep Trung Tam (Port 8000): http://localhost:8000/ (hoac http://localhost:8080/0)")
    print("  - Nha Hang 1 (Port 8001):    http://localhost:8001/ (hoac http://localhost:8080/1)")
    print("  - Nha Hang 2 (Port 8002):    http://localhost:8002/ (hoac http://localhost:8080/2)")
    print("  - Nha Hang 3 (Port 8003):    http://localhost:8003/ (hoac http://localhost:8080/3)")
    print("  - Nha Hang 4 (Port 8004):    http://localhost:8004/ (hoac http://localhost:8080/4)")
    print("=======================================================\n")

    try:
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        print("Server shutting down.")
