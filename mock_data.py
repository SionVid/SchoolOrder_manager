import random
import string
from datetime import datetime, timedelta

from logger_config import get_logger

logger = get_logger(__name__)

NAMES_STUDENT = ['张明', '李华', '王芳', '赵强', '陈晨', '刘洋', '周敏', '黄磊', '林可', '孙悦']
NAMES_COURIER = ['何俊', '邓宇', '梁鑫', '郭鹏', '罗欣', '许诺']
COMPANIES = ['顺丰速运', '中通快递', '圆通快递', '韵达快递', '申通快递', '京东物流', '邮政 EMS']
PICKUP_POINTS = ['一号快递站', '二号快递站', '北门菜鸟驿站', '南区快递柜', '图书馆旁快递点']
DORM_AREAS = ['1 栋 305', '2 栋 618', '3 栋 409', 'A 区 1208', 'B 区 711', '研究生公寓 503']
PACKAGE_DESC = ['小件包裹', '文件袋', '电子产品', '衣物包裹', '书籍资料', '生活用品', '食品包裹']
STATUSES = ['待接单', '已接单', '已送达', '已取消']


def random_phone(index):
    return '138' + str(10000000 + index).zfill(8)


def random_tracking():
    prefix = random.choice(['SF', 'YT', 'ZT', 'YD', 'JD', 'EMS'])
    return prefix + ''.join(random.choices(string.digits, k=12))


def random_order_no():
    return 'PK' + datetime.now().strftime('%Y%m%d%H%M%S') + ''.join(random.choices(string.digits, k=5))


class MockDataSeeder:
    def __init__(self, db):
        self.db = db

    def seed_all(self):
        self.seed_students()
        self.seed_couriers()
        self.seed_orders()
        self.seed_notices()
        logger.info('演示数据生成完成')

    def seed_students(self):
        for idx, name in enumerate(NAMES_STUDENT, 1):
            account = f'student{idx + 1}'
            exists = self.db.query('SELECT user_id FROM users WHERE account=%s', (account,), one=True)
            if exists:
                continue
            self.db.execute('''
                INSERT INTO users(account, password, name, role, sex, age, tel, stu_no, qq, weixin, address)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ''', (
                account, '123456', name, '学生', random.choice(['男', '女']), random.randint(18, 24),
                random_phone(idx), f'2026{idx:04d}', f'10000{idx}', f'wx_student_{idx}', random.choice(DORM_AREAS)
            ))

    def seed_couriers(self):
        for idx, name in enumerate(NAMES_COURIER, 1):
            account = f'courier{idx + 1}'
            exists = self.db.query('SELECT user_id FROM users WHERE account=%s', (account,), one=True)
            if exists:
                continue
            self.db.execute('''
                INSERT INTO users(account, password, name, role, sex, age, tel, stu_no, qq, weixin, address)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ''', (
                account, '123456', name, '代取员', random.choice(['男', '女']), random.randint(19, 25),
                random_phone(100 + idx), f'2025{idx:04d}', f'20000{idx}', f'wx_courier_{idx}', random.choice(DORM_AREAS)
            ))

    def seed_orders(self, count=26):
        students = self.db.query("SELECT user_id FROM users WHERE role='学生'")
        couriers = self.db.query("SELECT user_id FROM users WHERE role='代取员'")
        if not students:
            return
        for _ in range(count):
            order_no = random_order_no()
            exists = self.db.query('SELECT order_id FROM express_order WHERE order_no=%s', (order_no,), one=True)
            if exists:
                continue
            status = random.choice(STATUSES)
            student_id = random.choice(students)['user_id']
            courier_id = random.choice(couriers)['user_id'] if couriers and status in ('已接单', '已送达') else None
            publish_time = datetime.now() - timedelta(days=random.randint(0, 15), hours=random.randint(0, 23))
            accept_time = publish_time + timedelta(minutes=random.randint(5, 90)) if courier_id else None
            finish_time = accept_time + timedelta(minutes=random.randint(20, 180)) if status == '已送达' and accept_time else None
            self.db.execute('''
                INSERT INTO express_order(order_no, student_id, courier_id, pickup_address, delivery_address,
                    express_company, tracking_no, package_desc, reward, status, publish_time, accept_time, finish_time, remark)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ''', (
                order_no, student_id, courier_id, random.choice(PICKUP_POINTS), random.choice(DORM_AREAS),
                random.choice(COMPANIES), random_tracking(), random.choice(PACKAGE_DESC),
                round(random.uniform(1.5, 8.0), 2), status, publish_time, accept_time, finish_time,
                random.choice(['请尽快送达', '放门口即可', '电话联系', '易碎物品请轻拿轻放'])
            ))
            order = self.db.query('SELECT order_id FROM express_order WHERE order_no=%s', (order_no,), one=True)
            if order:
                self.db.execute('INSERT INTO order_log(order_id, action, operator_id, note) VALUES(%s,%s,%s,%s)', (order['order_id'], '发布', student_id, '学生发布代取订单'))
                if courier_id:
                    self.db.execute('INSERT INTO order_log(order_id, action, operator_id, note) VALUES(%s,%s,%s,%s)', (order['order_id'], '接单', courier_id, '代取员接单'))
                if status == '已送达' and courier_id:
                    self.db.execute('INSERT INTO order_log(order_id, action, operator_id, note) VALUES(%s,%s,%s,%s)', (order['order_id'], '完成', courier_id, '订单送达完成'))

    def seed_notices(self):
        admin = self.db.query("SELECT user_id FROM users WHERE role='管理员' LIMIT 1", one=True)
        if not admin:
            return
        notices = [
            ('系统上线通知', '校园快递代取管理系统已上线，学生可发布代取订单，代取员可进入接单大厅接单。'),
            ('取件安全提醒', '代取员取件时请核对运单号与收件人信息，避免错取和漏取。'),
            ('课程答辩说明', '本系统使用 Python、Tkinter、pymysql 和 MySQL 实现，符合课程项目要求。'),
        ]
        for title, content in notices:
            exists = self.db.query('SELECT notice_id FROM system_notice WHERE title=%s', (title,), one=True)
            if exists:
                continue
            self.db.execute('INSERT INTO system_notice(title, content, publisher_id) VALUES(%s,%s,%s)', (title, content, admin['user_id']))
