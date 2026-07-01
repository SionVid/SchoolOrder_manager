from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class User:
    user_id: int
    account: str
    name: str
    role: str


@dataclass
class ExpressOrder:
    order_id: int
    order_no: str
    student_id: int
    pickup_address: str
    delivery_address: str
    express_company: str
    tracking_no: str
    reward: Decimal
    status: str
    publish_time: datetime | None = None
    courier_id: int | None = None
    package_desc: str = ''
    remark: str = ''


@dataclass
class OrderLog:
    log_id: int
    order_id: int
    action: str
    operator_id: int
    action_time: datetime | None = None
    note: str = ''


@dataclass
class SystemNotice:
    notice_id: int
    title: str
    content: str
    publisher_id: int
    publish_time: datetime | None = None
