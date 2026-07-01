import re
from decimal import Decimal, InvalidOperation

PHONE_RE = re.compile(r'^1[3-9]\d{9}$')
ACCOUNT_RE = re.compile(r'^[A-Za-z0-9_]{3,30}$')


class ValidationError(ValueError):
    pass


def require_text(value, field_name, min_len=1, max_len=255):
    text = str(value or '').strip()
    if len(text) < min_len:
        raise ValidationError(f'{field_name}不能为空')
    if len(text) > max_len:
        raise ValidationError(f'{field_name}不能超过{max_len}个字符')
    return text


def validate_account(value):
    account = require_text(value, '账号', 3, 30)
    if not ACCOUNT_RE.match(account):
        raise ValidationError('账号只能由字母、数字或下划线组成，长度 3-30 位')
    return account


def validate_password(value):
    password = require_text(value, '密码', 6, 128)
    return password


def validate_phone(value, required=False):
    text = str(value or '').strip()
    if not text and not required:
        return ''
    if not PHONE_RE.match(text):
        raise ValidationError('手机号格式不正确')
    return text


def validate_money(value):
    try:
        amount = Decimal(str(value or '0').strip())
    except InvalidOperation as exc:
        raise ValidationError('悬赏金额必须是数字') from exc
    if amount < 0:
        raise ValidationError('悬赏金额不能小于 0')
    if amount > Decimal('9999'):
        raise ValidationError('悬赏金额不能超过 9999')
    return str(amount.quantize(Decimal('0.01')))


def validate_role(value, role_options):
    role = require_text(value, '角色')
    if role not in role_options:
        raise ValidationError('角色选择不正确')
    return role
