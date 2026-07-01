from logger_config import get_logger
from validators import ValidationError, require_text

logger = get_logger(__name__)


class NoticeService:
    def __init__(self, db):
        self.db = db

    def list_notices(self):
        return self.db.query('''
            SELECT n.notice_id, n.title, n.content, u.name AS publisher, n.publish_time
            FROM system_notice n
            JOIN users u ON n.publisher_id=u.user_id
            ORDER BY n.notice_id DESC
        ''')

    def create_notice(self, title, content, publisher_id):
        title = require_text(title, '公告标题', 2, 100)
        content = require_text(content, '公告内容', 5, 2000)
        self.db.execute('INSERT INTO system_notice(title, content, publisher_id) VALUES(%s,%s,%s)', (title, content, publisher_id))
        logger.info('新增公告 title=%s publisher_id=%s', title, publisher_id)

    def update_notice(self, notice_id, title, content):
        title = require_text(title, '公告标题', 2, 100)
        content = require_text(content, '公告内容', 5, 2000)
        exists = self.db.query('SELECT notice_id FROM system_notice WHERE notice_id=%s', (notice_id,), one=True)
        if not exists:
            raise ValidationError('公告不存在或已被删除。')
        self.db.execute('UPDATE system_notice SET title=%s, content=%s WHERE notice_id=%s', (title, content, notice_id))
        logger.info('修改公告 notice_id=%s', notice_id)

    def delete_notice(self, notice_id):
        exists = self.db.query('SELECT notice_id FROM system_notice WHERE notice_id=%s', (notice_id,), one=True)
        if not exists:
            raise ValidationError('公告不存在')
        self.db.execute('DELETE FROM system_notice WHERE notice_id=%s', (notice_id,))
        logger.info('删除公告 notice_id=%s', notice_id)

    def get_notice(self, notice_id):
        row = self.db.query('SELECT notice_id, title, content FROM system_notice WHERE notice_id=%s', (notice_id,), one=True)
        if not row:
            raise ValidationError('公告不存在')
        return row
