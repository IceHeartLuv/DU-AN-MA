# -*- coding: utf-8 -*-
"""Quản lý tài khoản. Mật khẩu được hỏi trực tiếp, không truyền qua tham số lệnh.

  python server/manage_users.py add beptruong --name "Chef Park" --station STATION_CHEF --outlet ALL
  python server/manage_users.py list
  python server/manage_users.py disable beptruong
"""
import argparse
import getpass
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auth  # noqa: E402
import database  # noqa: E402
import forecast_core  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    params = forecast_core.load_params()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('add', help='tạo tài khoản hoặc đặt lại mật khẩu')
    a.add_argument('username')
    a.add_argument('--name', required=True)
    a.add_argument('--station', required=True, choices=list(params['stations']))
    a.add_argument('--outlet', required=True, choices=['ALL'] + [o['code'] for o in params['outlets']])
    sub.add_parser('list')
    d = sub.add_parser('disable')
    d.add_argument('username')
    args = p.parse_args()

    database.init_db()
    conn = database.connect()
    if args.cmd == 'list':
        for r in conn.execute('SELECT username, display_name, station, outlet_id, active FROM tbl_users ORDER BY username'):
            print(f"{r['username']:<16}{r['station']:<18}{r['outlet_id']:<6}{'' if r['active'] else '[đã khóa] '}{r['display_name']}")
    elif args.cmd == 'disable':
        n = conn.execute('UPDATE tbl_users SET active = 0 WHERE username = ?', (args.username.lower(),)).rowcount
        conn.execute('DELETE FROM tbl_sessions WHERE username = ?', (args.username.lower(),))
        print('Đã khóa.' if n else 'Không có tài khoản này.')
    else:
        password = getpass.getpass('Mật khẩu mới: ')
        if password != getpass.getpass('Nhập lại: '):
            sys.exit('Hai lần nhập không giống nhau.')
        try:
            auth.set_user(conn, args.username.strip().lower(), password, args.name, args.station, args.outlet)
        except ValueError as e:
            sys.exit(str(e))
        print(f'Đã lưu tài khoản {args.username.lower()}.')


if __name__ == '__main__':
    main()
