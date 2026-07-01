from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULT_DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'express_pickup',
    'port': 3306,
    'charset': 'utf8mb4',
    'autocommit': True,
}

CONFIG_FILE = Path(__file__).resolve().parent / 'db_config.json'
STATUS_OPTIONS = ['待接单', '已接单', '取件中', '已送达', '已取消']
ROLE_OPTIONS = ['管理员', '学生', '代取员']


def _coerce_int(value, default):
    try:
        return int(value)
    except Exception:
        return default


def _fill_defaults(config):
    merged = DEFAULT_DB_CONFIG.copy()
    merged.update({k: v for k, v in config.items() if v not in (None, '')})
    merged['port'] = _coerce_int(merged.get('port'), DEFAULT_DB_CONFIG['port'])
    merged['charset'] = merged.get('charset') or DEFAULT_DB_CONFIG['charset']
    merged['autocommit'] = bool(merged.get('autocommit', True))
    return merged


def _seed_example_config_if_needed():
    if CONFIG_FILE.exists():
        return
    example = {
        'host': '127.0.0.1',
        'user': 'root',
        'password': '',
        'database': 'express_pickup',
        'port': 3306,
        'charset': 'utf8mb4',
        'autocommit': True,
    }
    try:
        CONFIG_FILE.write_text(json.dumps(example, ensure_ascii=False, indent=2), encoding='utf-8')
    except Exception:
        pass


def load_db_config():
    _seed_example_config_if_needed()
    config = DEFAULT_DB_CONFIG.copy()
    if CONFIG_FILE.exists():
        try:
            loaded = json.loads(CONFIG_FILE.read_text(encoding='utf-8'))
            if isinstance(loaded, dict):
                config.update({k: v for k, v in loaded.items() if v not in (None, '')})
        except Exception:
            pass
    env_map = {
        'host': os.environ.get('EXPRESS_DB_HOST'),
        'user': os.environ.get('EXPRESS_DB_USER'),
        'password': os.environ.get('EXPRESS_DB_PASSWORD'),
        'database': os.environ.get('EXPRESS_DB_NAME'),
        'port': os.environ.get('EXPRESS_DB_PORT'),
    }
    for key, value in env_map.items():
        if value not in (None, ''):
            config[key] = value
    return _fill_defaults(config)


DB_CONFIG = load_db_config()


def save_db_config(**kwargs):
    current = load_db_config()
    current.update({k: v for k, v in kwargs.items() if v not in (None, '')})
    current = _fill_defaults(current)
    CONFIG_FILE.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding='utf-8')
    return current


def ensure_example_config():
    _seed_example_config_if_needed()
    return CONFIG_FILE


def config_summary():
    cfg = load_db_config()
    hidden_pwd = '*' * len(str(cfg.get('password') or '')) if cfg.get('password') else '(空)'
    return {
        'host': cfg.get('host'),
        'user': cfg.get('user'),
        'password': hidden_pwd,
        'database': cfg.get('database'),
        'port': cfg.get('port'),
    }
