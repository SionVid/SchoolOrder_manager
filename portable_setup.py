from __future__ import annotations

import os
import socket
import subprocess
import time

from config import ensure_example_config, load_db_config
from launcher import init_database, launch_app

DEFAULT_WAIT_SECONDS = 3


def ensure_portable_defaults():
    ensure_example_config()
    os.environ.setdefault('EXPRESS_DB_HOST', '127.0.0.1')
    os.environ.setdefault('EXPRESS_DB_USER', 'root')
    os.environ.setdefault('EXPRESS_DB_PASSWORD', '')
    os.environ.setdefault('EXPRESS_DB_NAME', 'express_pickup')
    os.environ.setdefault('EXPRESS_DB_PORT', '3306')


def mysql_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def try_start_mysql_service() -> bool:
    for service in ('MySQL80', 'MySQL', 'MariaDB'):
        try:
            result = subprocess.run(['net', 'start', service], capture_output=True, text=True)
            if result.returncode == 0:
                print(f'已尝试启动数据库服务：{service}')
                return True
        except Exception:
            continue
    return False


def print_mysql_help(cfg):
    print('\n未检测到可用的 MySQL。请先完成以下步骤：')
    print('1. 安装或启动 MySQL（推荐 MySQL 8.0）。')
    print('2. 确认服务已启动，默认端口为 3306。')
    print('3. 如果你使用的是其他端口，请修改 db_config.json 中的 port。')
    print('4. 如果 root 密码不是空密码，请在 db_config.json 中填写正确密码。')
    print('5. 启动 MySQL 后重新运行 start_db_and_app.bat。')
    print(f'\n当前配置：{cfg["host"]}:{cfg["port"]} / {cfg["database"]} / {cfg["user"]}')


if __name__ == '__main__':
    ensure_portable_defaults()
    cfg = load_db_config()
    print(f'正在检查 MySQL：{cfg["host"]}:{cfg["port"]}...')
    if not mysql_reachable(cfg['host'], cfg['port']):
        try_start_mysql_service()
        time.sleep(DEFAULT_WAIT_SECONDS)
    if not mysql_reachable(cfg['host'], cfg['port']):
        print_mysql_help(cfg)
        raise SystemExit(1)

    if init_database() != 0:
        print('\n数据库初始化失败。请检查 MySQL 密码是否正确，或先在 db_config.json 中修改密码后再重试。')
        raise SystemExit(1)

    raise SystemExit(launch_app())
