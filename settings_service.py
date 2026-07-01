import json
from pathlib import Path

from logger_config import get_logger

logger = get_logger(__name__)

DEFAULT_SETTINGS = {
    'app_name': '校园快递代取管理系统',
    'theme': 'dark',
    'default_page_size': 200,
    'enable_mock_data': True,
    'enable_export': True,
    'enable_audit': True,
    'db_host': '127.0.0.1',
    'db_port': 3306,
    'last_login_account': 'admin',
}


class SettingsService:
    def __init__(self, path='app_settings.json'):
        self.path = Path(path)
        self.settings = DEFAULT_SETTINGS.copy()
        self.load()

    def load(self):
        if not self.path.exists():
            self.save()
            return self.settings
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(data, dict):
                self.settings.update(data)
            logger.info('系统设置加载完成')
        except Exception:
            logger.exception('系统设置加载失败，使用默认设置')
        return self.settings

    def save(self):
        self.path.write_text(json.dumps(self.settings, ensure_ascii=False, indent=2), encoding='utf-8')
        logger.info('系统设置保存完成')

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
        self.save()

    def reset(self):
        self.settings = DEFAULT_SETTINGS.copy()
        self.save()

    def as_lines(self):
        return [f'{key}：{value}' for key, value in self.settings.items()]


class RuntimeState:
    def __init__(self):
        self.current_page = '首页'
        self.last_error = ''
        self.operation_count = 0
        self.unsaved_changes = False

    def visit_page(self, page_name):
        self.current_page = page_name
        self.operation_count += 1

    def set_error(self, error):
        self.last_error = str(error)

    def clear_error(self):
        self.last_error = ''

    def mark_dirty(self):
        self.unsaved_changes = True

    def mark_clean(self):
        self.unsaved_changes = False

    def summary(self):
        return {
            '当前页面': self.current_page,
            '操作次数': self.operation_count,
            '最近错误': self.last_error or '无',
            '是否有未保存变更': '是' if self.unsaved_changes else '否',
        }


class StartupAdvisor:
    def __init__(self, settings: SettingsService):
        self.settings = settings

    def build_advice(self):
        lines = [
            '启动检查建议',
            '=' * 20,
            f'数据库地址：{self.settings.get("db_host")}:{self.settings.get("db_port")}',
            '如果登录失败，请先核对数据库配置是否与当前电脑上的 MySQL 一致。',
            '如果提示缺少数据库，请执行 start_db_and_app.bat 或 setup_db.py。',
            '如果界面字体异常，请确认 Windows 中文字体完整。',
        ]
        return '\n'.join(lines)
