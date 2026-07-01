from validators import require_text


class OrderQueryService:
    def __init__(self, db):
        self.db = db

    def build_where(self, keyword='', status='', company='', student='', courier=''):
        clauses = []
        params = []
        if keyword:
            kw = f'%{keyword.strip()}%'
            clauses.append('(o.order_no LIKE %s OR o.tracking_no LIKE %s OR o.package_desc LIKE %s OR o.remark LIKE %s)')
            params.extend([kw, kw, kw, kw])
        if status:
            clauses.append('o.status=%s')
            params.append(status)
        if company:
            clauses.append('o.express_company=%s')
            params.append(company)
        if student:
            clauses.append('s.name LIKE %s')
            params.append(f'%{student.strip()}%')
        if courier:
            clauses.append('c.name LIKE %s')
            params.append(f'%{courier.strip()}%')
        where = ' WHERE ' + ' AND '.join(clauses) if clauses else ''
        return where, params

    def search_orders(self, keyword='', status='', company='', student='', courier='', limit=200):
        where, params = self.build_where(keyword, status, company, student, courier)
        params.append(int(limit))
        return self.db.query(f'''
            SELECT o.order_id, o.order_no, s.name AS student, COALESCE(c.name, '') AS courier,
                   o.express_company, o.tracking_no, o.reward, o.status, o.publish_time
            FROM express_order o
            JOIN users s ON o.student_id=s.user_id
            LEFT JOIN users c ON o.courier_id=c.user_id
            {where}
            ORDER BY o.order_id DESC
            LIMIT %s
        ''', tuple(params))

    def get_order_detail(self, order_id):
        row = self.db.query('''
            SELECT o.*, s.name AS student_name, s.tel AS student_tel,
                   COALESCE(c.name, '') AS courier_name, COALESCE(c.tel, '') AS courier_tel
            FROM express_order o
            JOIN users s ON o.student_id=s.user_id
            LEFT JOIN users c ON o.courier_id=c.user_id
            WHERE o.order_id=%s
        ''', (order_id,), one=True)
        if not row:
            raise ValueError('订单不存在')
        return row

    def get_order_logs(self, order_id):
        return self.db.query('''
            SELECT l.log_id, l.action, u.name AS operator_name, l.action_time, l.note
            FROM order_log l
            JOIN users u ON l.operator_id=u.user_id
            WHERE l.order_id=%s
            ORDER BY l.log_id ASC
        ''', (order_id,))

    def list_companies(self):
        rows = self.db.query('SELECT DISTINCT express_company FROM express_order WHERE express_company IS NOT NULL ORDER BY express_company')
        return [r['express_company'] for r in rows]

    def list_status_options(self):
        return ['', '待接单', '已接单', '取件中', '已送达', '已取消']


class UserQueryService:
    def __init__(self, db):
        self.db = db

    def search_users(self, keyword='', role='', status=''):
        clauses = []
        params = []
        if keyword:
            kw = f'%{keyword.strip()}%'
            clauses.append('(account LIKE %s OR name LIKE %s OR tel LIKE %s OR stu_no LIKE %s)')
            params.extend([kw, kw, kw, kw])
        if role:
            clauses.append('role=%s')
            params.append(role)
        if status:
            clauses.append('status=%s')
            params.append(status)
        where = ' WHERE ' + ' AND '.join(clauses) if clauses else ''
        return self.db.query(f'''
            SELECT user_id, account, name, role, tel, status
            FROM users
            {where}
            ORDER BY user_id ASC
        ''', tuple(params))

    def get_user_profile(self, user_id):
        row = self.db.query('''
            SELECT user_id, account, name, role, sex, age, tel, stu_no, qq, weixin, address, status, create_time, update_time
            FROM users WHERE user_id=%s
        ''', (user_id,), one=True)
        if not row:
            raise ValueError('用户不存在')
        return row

    def user_order_summary(self, user_id):
        profile = self.get_user_profile(user_id)
        if profile['role'] == '学生':
            rows = self.db.query('SELECT status, COUNT(*) AS cnt FROM express_order WHERE student_id=%s GROUP BY status', (user_id,))
        elif profile['role'] == '代取员':
            rows = self.db.query('SELECT status, COUNT(*) AS cnt FROM express_order WHERE courier_id=%s GROUP BY status', (user_id,))
        else:
            rows = self.db.query('SELECT status, COUNT(*) AS cnt FROM express_order GROUP BY status')
        return rows
