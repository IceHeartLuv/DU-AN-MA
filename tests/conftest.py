# -*- coding: utf-8 -*-
import os
import sys
import threading
from datetime import datetime

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'server'))
import auth  # noqa: E402
import chain_server  # noqa: E402
import database  # noqa: E402
import forecast_core  # noqa: E402
import service  # noqa: E402

USERS = {'chef': ('STATION_CHEF', 'ALL'), 'ql1': ('STATION_CHEF', 'CN1'), 'ql2': ('STATION_CHEF', 'CN2'), 'thit1': ('STATION_MEAT', 'CN1'),
         'thit2': ('STATION_MEAT', 'CN2'), 'bar1': ('STATION_BAR', 'CN1')}


@pytest.fixture
def db(tmp_path, monkeypatch):
    """CSDL tạm; không bao giờ dùng data/kbbq_erp.db."""
    path = str(tmp_path / 'test.db')
    monkeypatch.setattr(database, 'DB_PATH', path)
    monkeypatch.setattr(auth, 'ITERATIONS', 1000)
    monkeypatch.setattr(service, 'clock', lambda: datetime(2026, 12, 2, 22, 30))  # hôm nay là 02/12/2026
    auth._fails.clear()
    database.init_db()
    conn = database.connect()
    for name, (station, outlet) in USERS.items():
        auth.set_user(conn, name, 'test-' + name, name, station, outlet)
    yield conn
    conn.close()


@pytest.fixture
def params():
    return forecast_core.load_params()


@pytest.fixture
def server(db, params):
    chain_server.Handler.params = params
    s = chain_server.Server(('127.0.0.1', 0), chain_server.Handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield s.server_address[1]
    s.shutdown()
    s.server_close()
