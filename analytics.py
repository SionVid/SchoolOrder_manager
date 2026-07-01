from collections import Counter
from decimal import Decimal


class AnalyticsService:
    def __init__(self, db):
        self.db = db

    def dashboard_metrics(self):
        return {
            '订单总数': self.scalar('SELECT COUNT(*) FROM express_order'),
            '学生数': self.scalar("SELECT COUNT(*) FROM users WHERE role='学生'"),
            '代取员数': self.scalar("SELECT COUNT(*) FROM users WHERE role='代取员'"),
            '待接单': self.scalar("SELECT COUNT(*) FROM express_order WHERE status='待接单'"),
            '已完成': self.scalar("SELECT COUNT(*) FROM express_order WHERE status='已送达'"),
            '总悬赏': self.money('SELECT COALESCE(SUM(reward),0) FROM express_order'),
        }

    def scalar(self, sql):
        row = self.db.query(sql, one=True)
        if not row:
            return 0
        return list(row.values())[0]

    def money(self, sql):
        value = self.scalar(sql)
        try:
            return f'{Decimal(str(value)):.2f}'
        except Exception:
            return '0.00'

    def status_distribution(self):
        rows = self.db.query('SELECT status, COUNT(*) AS cnt FROM express_order GROUP BY status ORDER BY cnt DESC')
        return [(r['status'], r['cnt']) for r in rows]

    def company_distribution(self):
        rows = self.db.query('SELECT express_company, COUNT(*) AS cnt FROM express_order GROUP BY express_company ORDER BY cnt DESC LIMIT 8')
        return [(r['express_company'], r['cnt']) for r in rows]

    def top_couriers(self):
        return self.db.query('''
            SELECT u.name, COUNT(o.order_id) AS total, COALESCE(SUM(o.reward), 0) AS reward_sum
            FROM users u
            LEFT JOIN express_order o ON u.user_id=o.courier_id AND o.status='已送达'
            WHERE u.role='代取员'
            GROUP BY u.user_id, u.name
            ORDER BY total DESC, reward_sum DESC
            LIMIT 10
        ''')

    def recent_activity(self):
        return self.db.query('''
            SELECT l.log_id, o.order_no, l.action, u.name AS operator_name, l.action_time, l.note
            FROM order_log l
            JOIN express_order o ON l.order_id=o.order_id
            JOIN users u ON l.operator_id=u.user_id
            ORDER BY l.log_id DESC
            LIMIT 20
        ''')

    def health_report(self):
        metrics = self.dashboard_metrics()
        total = int(metrics.get('订单总数') or 0)
        finished = int(metrics.get('已完成') or 0)
        pending = int(metrics.get('待接单') or 0)
        finish_rate = f'{finished / total * 100:.1f}%' if total else '0.0%'
        pending_rate = f'{pending / total * 100:.1f}%' if total else '0.0%'
        return [
            ('订单完成率', finish_rate),
            ('待接单占比', pending_rate),
            ('业务状态', self.business_status(total, pending)),
            ('数据完整性', self.integrity_status()),
        ]

    def business_status(self, total, pending):
        if total == 0:
            return '暂无业务数据'
        if pending > total * 0.6:
            return '待接单较多，建议增加代取员'
        return '运行正常'

    def integrity_status(self):
        orphan_logs = self.scalar('''
            SELECT COUNT(*) FROM order_log l
            LEFT JOIN express_order o ON l.order_id=o.order_id
            WHERE o.order_id IS NULL
        ''')
        if orphan_logs:
            return f'发现 {orphan_logs} 条异常日志'
        return '正常'


class ChartTextBuilder:
    @staticmethod
    def bar_lines(items, width=30):
        if not items:
            return ['暂无数据']
        max_value = max(int(v) for _, v in items) or 1
        lines = []
        for label, value in items:
            count = int(value)
            bar_len = max(1, int(count / max_value * width)) if count else 0
            lines.append(f'{label:<10} ' + '█' * bar_len + f' {count}')
        return lines

    @staticmethod
    def table_lines(rows, columns):
        lines = []
        if not rows:
            return ['暂无数据']
        header = ' | '.join(columns)
        lines.append(header)
        lines.append('-' * len(header))
        for row in rows:
            lines.append(' | '.join(str(row.get(col, '')) for col in columns))
        return lines


class ReportBuilder:
    def __init__(self, analytics: AnalyticsService):
        self.analytics = analytics

    def build_text_report(self):
        metrics = self.analytics.dashboard_metrics()
        status = self.analytics.status_distribution()
        company = self.analytics.company_distribution()
        health = self.analytics.health_report()
        lines = ['校园快递代取管理系统数据报告', '=' * 32, '']
        lines.append('一、核心指标')
        for key, value in metrics.items():
            lines.append(f'{key}：{value}')
        lines.extend(['', '二、订单状态分布'])
        lines.extend(ChartTextBuilder.bar_lines(status))
        lines.extend(['', '三、快递公司分布'])
        lines.extend(ChartTextBuilder.bar_lines(company))
        lines.extend(['', '四、系统健康状态'])
        for key, value in health:
            lines.append(f'{key}：{value}')
        return '\n'.join(lines)
