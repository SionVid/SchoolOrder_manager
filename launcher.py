from __future__ import annotations

import subprocess
import sys
import time
from getpass import getpass
from pathlib import Path

try:
    import pymysql
except Exception as exc:  # pragma: no cover
    pymysql = None
    _PYMYSQL_ERROR = exc
else:
    _PYMYSQL_ERROR = None

from config import ensure_example_config, load_db_config, save_db_config

ROOT = Path(__file__).resolve().parent


def run_python(*args: str, cwd: Path = ROOT) -> int:
    cmd = [sys.executable, *args]
    return subprocess.call(cmd, cwd=str(cwd))


def start_mysql_service() -> None:
    for service in ('MySQL80', 'MySQL', 'MariaDB'):
        try:
            result = subprocess.run(['net', 'start', service], capture_output=True, text=True)
            if result.returncode == 0:
                print(f'Windows service started: {service}')
                return
        except Exception:
            continue


def wait_port(host: str, port: int, retries: int = 20) -> bool:
    import socket
    for _ in range(retries):
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(1)
    return False


def load_schema(path: Path) -> list[str]:
    text = path.read_text(encoding='utf-8-sig')
    statements: list[str] = []
    buffer: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith('--') or line.startswith('#'):
            continue
        buffer.append(raw_line)
        if line.endswith(';'):
            stmt = '\n'.join(buffer).strip()
            if stmt.endswith(';'):
                stmt = stmt[:-1]
            if stmt:
                statements.append(stmt)
            buffer = []
    tail = '\n'.join(buffer).strip()
    if tail:
        statements.append(tail)
    return statements


def ensure_pymysql():
    if pymysql is None:
        raise SystemExit(f'Missing pymysql: {_PYMYSQL_ERROR}')


def _parse_mysql_error(exc: Exception) -> str:
    text = str(exc)
    if 'Access denied' in text:
        return 'Access denied: MySQL username or password is incorrect.'
    if 'Unknown database' in text:
        return 'Unknown database: the database name does not exist yet.'
    return text


def _prompt_mysql_password() -> str | None:
    try:
        value = getpass('Enter MySQL password for root (leave blank to keep current config): ')
    except Exception:
        return None
    return value.strip() or None


def init_database() -> int:
    ensure_example_config()
    ensure_pymysql()
    cfg = load_db_config()
    schema = ROOT / 'schema.sql'
    print(f'Initializing database at {cfg["host"]}:{cfg["port"]} / {cfg["database"]}')
    start_mysql_service()
    if not wait_port(cfg['host'], cfg['port']):
        print('MySQL port is not open. Please start MySQL and try again.')
        return 1

    try:
        conn = pymysql.connect(
            host=cfg['host'],
            port=cfg['port'],
            user=cfg['user'],
            password=cfg['password'],
            charset=cfg['charset'],
            autocommit=True,
        )
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{cfg['database']}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        conn.select_db(cfg['database'])
        if schema.exists():
            for stmt in load_schema(schema):
                with conn.cursor() as cur:
                    cur.execute(stmt)
        conn.close()
        print('Database initialized successfully.')
        return 0
    except Exception as exc:
        print(f'Database initialization failed: {_parse_mysql_error(exc)}')
        pwd = _prompt_mysql_password()
        if pwd is not None:
            save_db_config(password=pwd)
            print('Saved new MySQL password to db_config.json. Please run initialization again.')
        return 1


def launch_app() -> int:
    ensure_example_config()
    cfg = load_db_config()
    print(f'Launching app with database {cfg["host"]}:{cfg["port"]}/{cfg["database"]}')
    return run_python(str(ROOT / 'app.py'))


def build_exe() -> int:
    ensure_example_config()
    return run_python('-m', 'PyInstaller',
                      '--clean', '--noconfirm', '--onefile', '--windowed',
                      '--icon', str(ROOT / 'app_icon.ico'),
                      '--name', '校园快递代取管理系统',
                      '--add-data', f'{ROOT / "app_icon.ico"};.',
                      '--add-data', f'{ROOT / "db_config.json"};.',
                      '--add-data', f'{ROOT / "schema.sql"};.',
                      '--hidden-import', 'tkinter',
                      '--hidden-import', 'pymysql',
                      '--collect-data', 'pymysql',
                      '--hidden-import', 'ui_login',
                      '--hidden-import', 'ui_dashboard',
                      '--hidden-import', 'config',
                      '--hidden-import', 'database',
                      '--hidden-import', 'models',
                      '--hidden-import', 'services',
                      '--hidden-import', 'validators',
                      '--hidden-import', 'theme',
                      '--hidden-import', 'logger_config',
                      '--hidden-import', 'analytics',
                      '--hidden-import', 'notice_service',
                      '--hidden-import', 'export_utils',
                      '--hidden-import', 'mock_data',
                      '--hidden-import', 'permissions',
                      '--hidden-import', 'query_service',
                      '--hidden-import', 'audit_service',
                      '--hidden-import', 'report_service',
                      '--hidden-import', 'settings_service',
                      '--hidden-import', 'ui_helpers',
                      '--hidden-import', 'settings_dialog',
                      str(ROOT / 'app.py'))


if __name__ == '__main__':
    action = sys.argv[1] if len(sys.argv) > 1 else 'run'
    if action == 'init-db':
        raise SystemExit(init_database())
    if action == 'build':
        raise SystemExit(build_exe())
    raise SystemExit(launch_app())
