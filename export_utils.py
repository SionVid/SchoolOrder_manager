import csv
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

from logger_config import get_logger

logger = get_logger(__name__)


class CsvExporter:
    def __init__(self, db):
        self.db = db

    def choose_path(self, default_name):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'{default_name}_{timestamp}.csv'
        return filedialog.asksaveasfilename(
            title='选择导出位置',
            defaultextension='.csv',
            initialfile=filename,
            filetypes=[('CSV 文件', '*.csv'), ('所有文件', '*.*')],
        )

    def export_rows(self, rows, headers, default_name):
        if not rows:
            messagebox.showwarning('提示', '当前没有可导出的数据。请先切换到有数据的页面后再导出。')
            return False
        path = self.choose_path(default_name)
        if not path:
            return False
        try:
            with open(path, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                for row in rows:
                    writer.writerow([row.get(h, '') for h in headers])
            logger.info('CSV 导出成功 path=%s rows=%s', path, len(rows))
            messagebox.showinfo('导出成功', f'数据已导出到：\n{path}\n\n如需在另一台电脑查看，请复制该文件。')
            return True
        except Exception as exc:
            logger.exception('CSV 导出失败')
            messagebox.showerror('导出失败', f'{exc}\n\n请检查保存路径是否可写，或重新选择导出位置。')
            return False

    def export_orders(self):
        rows = self.db.query('''
            SELECT o.order_id, o.order_no, s.name AS student, COALESCE(c.name, '') AS courier,
                   o.pickup_address, o.delivery_address, o.express_company, o.tracking_no,
                   o.package_desc, o.reward, o.status, o.publish_time, o.accept_time, o.finish_time, o.remark
            FROM express_order o
            JOIN users s ON o.student_id=s.user_id
            LEFT JOIN users c ON o.courier_id=c.user_id
            ORDER BY o.order_id DESC
        ''')
        headers = [
            'order_id', 'order_no', 'student', 'courier', 'pickup_address', 'delivery_address',
            'express_company', 'tracking_no', 'package_desc', 'reward', 'status',
            'publish_time', 'accept_time', 'finish_time', 'remark'
        ]
        return self.export_rows(rows, headers, '订单数据')

    def export_users(self):
        rows = self.db.query('''
            SELECT user_id, account, name, role, sex, age, tel, stu_no, qq, weixin, address, status, create_time, update_time
            FROM users ORDER BY user_id ASC
        ''')
        headers = [
            'user_id', 'account', 'name', 'role', 'sex', 'age', 'tel', 'stu_no',
            'qq', 'weixin', 'address', 'status', 'create_time', 'update_time'
        ]
        return self.export_rows(rows, headers, '用户数据')

    def export_logs(self):
        rows = self.db.query('''
            SELECT l.log_id, l.order_id, o.order_no, l.action, u.name AS operator_name,
                   l.action_time, l.note
            FROM order_log l
            JOIN express_order o ON l.order_id=o.order_id
            JOIN users u ON l.operator_id=u.user_id
            ORDER BY l.log_id DESC
        ''')
        headers = ['log_id', 'order_id', 'order_no', 'action', 'operator_name', 'action_time', 'note']
        return self.export_rows(rows, headers, '订单日志')


class TextFormatter:
    @staticmethod
    def money(value):
        try:
            return f'{float(value):.2f}'
        except Exception:
            return '0.00'

    @staticmethod
    def datetime_text(value):
        if value is None:
            return ''
        return str(value)

    @staticmethod
    def status_badge(status):
        mapping = {
            '待接单': '等待代取员接单',
            '已接单': '代取员已接单',
            '取件中': '代取员正在取件',
            '已送达': '订单已完成',
            '已取消': '订单已取消',
        }
        return mapping.get(status, status or '')
