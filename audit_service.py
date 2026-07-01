from datetime import datetime


class AuditService:
    def __init__(self, db):
        self.db = db

    def find_orders_without_logs(self):
        return self.db.query('''
            SELECT o.order_id, o.order_no, o.status, o.publish_time
            FROM express_order o
            LEFT JOIN order_log l ON o.order_id=l.order_id
            WHERE l.log_id IS NULL
            ORDER BY o.order_id DESC
        ''')

    def find_orders_without_courier(self):
        return self.db.query('''
            SELECT order_id, order_no, status, publish_time
            FROM express_order
            WHERE status IN ('已接单', '取件中', '已送达') AND courier_id IS NULL
            ORDER BY order_id DESC
        ''')

    def find_duplicate_tracking(self):
        return self.db.query('''
            SELECT tracking_no, COUNT(*) AS cnt
            FROM express_order
            GROUP BY tracking_no
            HAVING COUNT(*) > 1
            ORDER BY cnt DESC
        ''')

    def find_inactive_users(self):
        return self.db.query('''
            SELECT user_id, account, name, role, status
            FROM users
            WHERE status <> 1
            ORDER BY user_id ASC
        ''')

    def build_audit_report(self):
        no_logs = self.find_orders_without_logs()
        no_courier = self.find_orders_without_courier()
        dup_tracking = self.find_duplicate_tracking()
        inactive = self.find_inactive_users()
        lines = [
            '校园快递代取管理系统审计报告',
            f'生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            '=' * 38,
            '',
            f'1. 缺少日志的订单：{len(no_logs)} 条',
        ]
        lines.extend(self.format_rows(no_logs, ['order_id', 'order_no', 'status', 'publish_time']))
        lines.append('')
        lines.append(f'2. 状态异常但无代取员订单：{len(no_courier)} 条')
        lines.extend(self.format_rows(no_courier, ['order_id', 'order_no', 'status', 'publish_time']))
        lines.append('')
        lines.append(f'3. 重复运单号：{len(dup_tracking)} 组')
        lines.extend(self.format_rows(dup_tracking, ['tracking_no', 'cnt']))
        lines.append('')
        lines.append(f'4. 非正常状态用户：{len(inactive)} 个')
        lines.extend(self.format_rows(inactive, ['user_id', 'account', 'name', 'role', 'status']))
        if len(no_logs) + len(no_courier) + len(dup_tracking) + len(inactive) == 0:
            lines.append('')
            lines.append('审计结论：当前数据库关键业务数据未发现明显异常。')
        else:
            lines.append('')
            lines.append('审计结论：发现部分可优化数据，请管理员根据报告检查。')
        return '\n'.join(lines)

    def format_rows(self, rows, columns, max_rows=8):
        if not rows:
            return ['  无']
        result = []
        for row in rows[:max_rows]:
            result.append('  ' + '，'.join([f'{col}={row.get(col, "")}' for col in columns]))
        if len(rows) > max_rows:
            result.append(f'  仅显示前 {max_rows} 条，共 {len(rows)} 条')
        return result


class DatabaseHealthChecker:
    def __init__(self, db):
        self.db = db

    def check_tables(self):
        tables = ['users', 'express_order', 'order_log', 'system_notice']
        rows = []
        for table in tables:
            try:
                count = self.db.query(f'SELECT COUNT(*) AS cnt FROM {table}', one=True)['cnt']
                rows.append((table, '正常', count))
            except Exception as exc:
                rows.append((table, f'异常：{exc}', 0))
        return rows

    def check_default_accounts(self):
        accounts = ['admin', 'student1', 'courier1']
        rows = []
        for account in accounts:
            row = self.db.query('SELECT account, name, role FROM users WHERE account=%s', (account,), one=True)
            if row:
                rows.append((account, '存在', row['role']))
            else:
                rows.append((account, '缺失', ''))
        return rows

    def build_health_text(self):
        lines = ['数据库健康检查', '=' * 20, '', '数据表检查：']
        for table, status, count in self.check_tables():
            lines.append(f'- {table}：{status}，记录数：{count}')
        lines.extend(['', '默认账号检查：'])
        for account, status, role in self.check_default_accounts():
            lines.append(f'- {account}：{status} {role}')
        return '\n'.join(lines)
