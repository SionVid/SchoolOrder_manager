from __future__ import annotations

try:
    import pymysql
except Exception:  # pragma: no cover
    pymysql = None

from config import DB_CONFIG, config_summary, load_db_config, save_db_config
from logger_config import get_logger

logger = get_logger(__name__)


class Database:
    def __init__(self):
        self.conn = None

    @staticmethod
    def get_config():
        return load_db_config()

    @staticmethod
    def update_config(**kwargs):
        return save_db_config(**kwargs)

    def connect(self):
        if pymysql is None:
            raise RuntimeError('未安装 pymysql，请先安装后再运行。')
        cfg = load_db_config()
        try:
            self.conn = pymysql.connect(**cfg)
            logger.info('数据库连接成功 %s', config_summary())
            return self.conn
        except Exception:
            logger.exception('数据库连接失败')
            raise

    def query(self, sql, params=None, one=False):
        conn = self.conn or self.connect()
        with conn.cursor(pymysql.cursors.DictCursor) as cur:
            cur.execute(sql, params or ())
            return cur.fetchone() if one else cur.fetchall()

    def execute(self, sql, params=None):
        conn = self.conn or self.connect()
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.rowcount

    def ping(self):
        conn = self.conn or self.connect()
        conn.ping(reconnect=True)
        return True

    def seed_check(self):
        rows = self.query('SELECT COUNT(*) AS cnt FROM users', one=True)
        return rows['cnt'] if rows else 0
