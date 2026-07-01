from dataclasses import dataclass


@dataclass(frozen=True)
class Permission:
    code: str
    name: str
    description: str


PERMISSIONS = {
    'order.view': Permission('order.view', '查看订单', '查看订单列表与订单详情'),
    'order.create': Permission('order.create', '发布订单', '学生发布新的代取订单'),
    'order.accept': Permission('order.accept', '接单', '代取员接收待处理订单'),
    'order.cancel': Permission('order.cancel', '取消订单', '取消未完成订单'),
    'order.finish': Permission('order.finish', '完成订单', '将订单标记为已送达'),
    'user.view': Permission('user.view', '查看用户', '查看系统用户列表'),
    'user.create': Permission('user.create', '新增用户', '创建学生、代取员或管理员账号'),
    'notice.manage': Permission('notice.manage', '管理公告', '新增、编辑与删除系统公告'),
    'stats.view': Permission('stats.view', '查看统计', '查看业务统计与数据报告'),
    'data.export': Permission('data.export', '导出数据', '导出订单、用户和日志数据'),
    'tool.seed': Permission('tool.seed', '生成演示数据', '生成用于答辩展示的模拟数据'),
}

ROLE_PERMISSION_MAP = {
    '管理员': set(PERMISSIONS.keys()),
    '学生': {'order.view', 'order.create', 'order.cancel', 'stats.view'},
    '代取员': {'order.view', 'order.accept', 'order.finish', 'stats.view'},
}


class PermissionService:
    def __init__(self, role):
        self.role = role
        self.permissions = ROLE_PERMISSION_MAP.get(role, set())

    def has(self, code):
        return code in self.permissions

    def require(self, code):
        if not self.has(code):
            raise PermissionError(f'当前角色无权限执行：{PERMISSIONS.get(code, Permission(code, code, code)).name}')

    def list_permissions(self):
        return [PERMISSIONS[c] for c in sorted(self.permissions) if c in PERMISSIONS]

    def explain(self):
        lines = [f'当前角色：{self.role}', '可用权限：']
        for perm in self.list_permissions():
            lines.append(f'- {perm.name}：{perm.description}')
        return '\n'.join(lines)


class RolePolicy:
    @staticmethod
    def can_access_menu(role, menu):
        if role == '管理员':
            return True
        if role == '学生':
            return menu in ['首页', '订单管理', '数据统计', '修改密码', '退出登录']
        if role == '代取员':
            return menu in ['首页', '接单大厅', '订单日志', '数据统计', '修改密码', '退出登录']
        return menu in ['首页', '修改密码', '退出登录']

    @staticmethod
    def visible_menus(role, menus):
        return [m for m in menus if RolePolicy.can_access_menu(role, m)]
