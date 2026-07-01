from config import ROLE_OPTIONS
from logger_config import get_logger
from validators import (
    ValidationError,
    require_text,
    validate_account,
    validate_money,
    validate_password,
    validate_phone,
    validate_role,
)

logger = get_logger(__name__)


class AuthService:
    def __init__(self, db):
        self.db = db

    def login(self, account, password, role):
        account = require_text(account, '账号')
        password = require_text(password, '密码')
        role = validate_role(role, ROLE_OPTIONS)
        row = self.db.query(
            'SELECT user_id, account, password, name, role FROM users WHERE account=%s AND password=%s LIMIT 1',
            (account, password),
            one=True,
        )
        if not row:
            logger.warning('登录失败：账号或密码错误 account=%s', account)
            raise ValidationError('账号或密码错误，请确认当前数据库中是否存在该账号。')
        if row['role'] != role:
            logger.warning('登录失败：角色不匹配 account=%s role=%s actual=%s', account, role, row['role'])
            raise ValidationError(f'当前账号角色为 {row["role"]}，请切换正确角色登录。')
        logger.info('登录成功 account=%s role=%s', account, role)
        return row

    def change_password(self, user_id, old_password, new_password):
        old_password = require_text(old_password, '原密码')
        new_password = validate_password(new_password)
        row = self.db.query('SELECT password FROM users WHERE user_id=%s', (user_id,), one=True)
        if not row or row['password'] != old_password:
            raise ValidationError('原密码不正确，请重新输入。')
        self.db.execute('UPDATE users SET password=%s WHERE user_id=%s', (new_password, user_id))
        logger.info('用户修改密码 user_id=%s', user_id)


class OrderService:
    def __init__(self, db):
        self.db = db

    def create_order(self, user_id, data):
        pickup = require_text(data.get('收件地址'), '收件地址', 2, 255)
        delivery = require_text(data.get('送达地址'), '送达地址', 2, 255)
        company = require_text(data.get('快递公司'), '快递公司', 2, 50)
        tracking_no = require_text(data.get('运单号'), '运单号', 3, 80)
        package_desc = require_text(data.get('包裹描述') or '普通包裹', '包裹描述', 1, 255)
        reward = validate_money(data.get('悬赏金额'))
        order_no = data['订单编号']
        self.db.execute('''
            INSERT INTO express_order(order_no, student_id, pickup_address, delivery_address, express_company, tracking_no, package_desc, reward, status)
            VALUES(%s, %s, %s, %s, %s, %s, %s, %s, '待接单')
        ''', (order_no, user_id, pickup, delivery, company, tracking_no, package_desc, reward))
        logger.info('新增订单 order_no=%s student_id=%s', order_no, user_id)

    def accept_order(self, order_id, courier_id):
        row = self.db.query('SELECT status FROM express_order WHERE order_id=%s', (order_id,), one=True)
        if not row:
            raise ValidationError('订单不存在')
        if row['status'] != '待接单':
            raise ValidationError('只有待接单订单可以接单')
        self.db.execute("UPDATE express_order SET courier_id=%s, status='已接单', accept_time=NOW() WHERE order_id=%s", (courier_id, order_id))
        self.db.execute('INSERT INTO order_log(order_id, action, operator_id, note) VALUES(%s, %s, %s, %s)', (order_id, '接单', courier_id, '代取员接单'))
        logger.info('接单成功 order_id=%s courier_id=%s', order_id, courier_id)

    def cancel_order(self, order_id, operator_id):
        row = self.db.query('SELECT status FROM express_order WHERE order_id=%s', (order_id,), one=True)
        if not row:
            raise ValidationError('订单不存在')
        if row['status'] == '已送达':
            raise ValidationError('已完成订单不能取消')
        self.db.execute("UPDATE express_order SET status='已取消' WHERE order_id=%s", (order_id,))
        self.db.execute('INSERT INTO order_log(order_id, action, operator_id, note) VALUES(%s, %s, %s, %s)', (order_id, '取消', operator_id, '取消订单'))
        logger.info('取消订单 order_id=%s operator_id=%s', order_id, operator_id)

    def finish_order(self, order_id, operator_id):
        row = self.db.query('SELECT status FROM express_order WHERE order_id=%s', (order_id,), one=True)
        if not row:
            raise ValidationError('订单不存在')
        if row['status'] in ('已取消', '已送达'):
            raise ValidationError('当前状态不能标记完成')
        self.db.execute("UPDATE express_order SET status='已送达', finish_time=NOW() WHERE order_id=%s", (order_id,))
        self.db.execute('INSERT INTO order_log(order_id, action, operator_id, note) VALUES(%s, %s, %s, %s)', (order_id, '完成', operator_id, '订单完成'))
        logger.info('订单完成 order_id=%s operator_id=%s', order_id, operator_id)


class UserService:
    def __init__(self, db):
        self.db = db

    def create_user(self, data):
        account = validate_account(data.get('账号'))
        password = validate_password(data.get('密码'))
        name = require_text(data.get('姓名'), '姓名', 2, 50)
        role = validate_role(data.get('角色') or '学生', ROLE_OPTIONS)
        tel = validate_phone(data.get('电话'))
        stu_no = str(data.get('学号') or '').strip()
        exists = self.db.query('SELECT user_id FROM users WHERE account=%s', (account,), one=True)
        if exists:
            raise ValidationError('账号已存在')
        self.db.execute('''
            INSERT INTO users(account, password, name, role, tel, stu_no)
            VALUES(%s,%s,%s,%s,%s,%s)
        ''', (account, password, name, role, tel, stu_no))
        logger.info('新增用户 account=%s role=%s', account, role)
