from __future__ import annotations

import random
import string
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from analytics import AnalyticsService
from audit_service import AuditService, DatabaseHealthChecker
from config import ROLE_OPTIONS
from export_utils import CsvExporter
from mock_data import MockDataSeeder
from models import User
from notice_service import NoticeService
from permissions import PermissionService, RolePolicy
from query_service import OrderQueryService, UserQueryService
from report_service import HelpDocumentProvider, PlainTextReportExporter, SubmissionChecklistBuilder
from services import AuthService, OrderService, UserService
from settings_dialog import DatabaseSettingsDialog
from settings_service import RuntimeState, SettingsService, StartupAdvisor
from theme import COLORS
from ui_helpers import EmptyState, ScrollableTextPanel


class DashboardWindow(tk.Toplevel):
    def __init__(self, master, db, user: User):
        super().__init__(master)
        self.master_app = master
        self.db = db
        self.user = user
        self.permission = PermissionService(user.role)
        self.order_service = OrderService(db)
        self.user_service = UserService(db)
        self.auth_service = AuthService(db)
        self.analytics = AnalyticsService(db)
        self.exporter = CsvExporter(db)
        self.mock_seeder = MockDataSeeder(db)
        self.notice_service = NoticeService(db)
        self.order_query = OrderQueryService(db)
        self.user_query = UserQueryService(db)
        self.audit_service = AuditService(db)
        self.health_checker = DatabaseHealthChecker(db)
        self.report_exporter = PlainTextReportExporter(db, self.analytics)
        self.help_provider = HelpDocumentProvider()
        self.checklist_builder = SubmissionChecklistBuilder()
        self.settings = SettingsService()
        self.runtime_state = RuntimeState()
        self.title('校园快递代取管理系统')
        self.geometry('1240x780')
        self.configure(bg=COLORS['bg'])
        self.protocol('WM_DELETE_WINDOW', self.logout)
        self._build_ui()
        self.show_page('首页')

    def _build_ui(self):
        top = tk.Frame(self, bg=COLORS['bg_soft'], height=64)
        top.pack(side='top', fill='x')
        top.pack_propagate(False)
        tk.Label(top, text='校园快递代取管理系统', bg=COLORS['bg_soft'], fg=COLORS['text'], font=('Microsoft YaHei', 18, 'bold')).pack(side='left', padx=22)
        tk.Label(top, text=f'当前用户：{self.user.name}   角色：{self.user.role}', bg=COLORS['bg_soft'], fg=COLORS['muted'], font=('Microsoft YaHei', 10)).pack(side='right', padx=22)

        body = tk.Frame(self, bg=COLORS['bg'])
        body.pack(fill='both', expand=True, padx=18, pady=18)

        left = tk.Frame(body, bg=COLORS['card'], width=240, highlightbackground=COLORS['border'], highlightthickness=1)
        left.pack(side='left', fill='y')
        left.pack_propagate(False)

        tk.Label(left, text='功能菜单', bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 14, 'bold')).pack(anchor='w', padx=18, pady=(18, 10))
        items = ['首页', '订单管理', '订单日志', '接单大厅', '用户管理', '公告管理', '数据统计', '系统工具', '修改密码', '退出登录']
        self.menu_buttons = {}
        for item in items:
            if not RolePolicy.can_access_menu(self.user.role, item) and self.user.role != '管理员':
                continue
            btn = tk.Button(left, text=item, anchor='w', relief='flat', bg=COLORS['card'], fg=COLORS['text'], activebackground=COLORS['panel_2'], activeforeground=COLORS['primary'], command=lambda i=item: self.show_page(i), height=1)
            btn.pack(fill='x', padx=12, pady=5, ipady=10)
            self.menu_buttons[item] = btn

        self.main = tk.Frame(body, bg=COLORS['bg'])
        self.main.pack(side='right', fill='both', expand=True)

    def clear_main(self):
        for w in self.main.winfo_children():
            w.destroy()

    def show_page(self, name):
        self.runtime_state.visit_page(name)
        self.clear_main()
        if name == '首页':
            self.page_home()
        elif name == '订单管理':
            self.page_orders()
        elif name == '订单日志':
            self.page_order_logs()
        elif name == '接单大厅':
            self.page_accept()
        elif name == '用户管理':
            self.page_users()
        elif name == '公告管理':
            self.page_notice()
        elif name == '数据统计':
            self.page_stats()
        elif name == '系统工具':
            self.page_tools()
        elif name == '修改密码':
            self.page_password()
        elif name == '退出登录':
            self.logout()

    def create_card(self, title):
        card = tk.Frame(self.main, bg=COLORS['card'], highlightbackground=COLORS['border'], highlightthickness=1)
        card.pack(fill='both', expand=True)
        tk.Label(card, text=title, bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 18, 'bold')).pack(anchor='w', padx=20, pady=18)
        return card

    def page_home(self):
        card = self.create_card('系统首页')
        stats = self.get_dashboard_stats()
        grid = tk.Frame(card, bg=COLORS['card'])
        grid.pack(fill='x', padx=20, pady=10)
        for i, (k, v) in enumerate(stats):
            b = tk.Frame(grid, bg=COLORS['panel'], highlightbackground=COLORS['border'], highlightthickness=1)
            b.grid(row=0, column=i, padx=8, sticky='nsew')
            tk.Label(b, text=k, bg=COLORS['panel'], fg=COLORS['muted'], font=('Microsoft YaHei', 10)).pack(padx=16, pady=(14, 6))
            tk.Label(b, text=str(v), bg=COLORS['panel'], fg=COLORS['primary'], font=('Microsoft YaHei', 22, 'bold')).pack(padx=16, pady=(0, 14))
            grid.columnconfigure(i, weight=1)
        text = tk.Label(card, text='这里展示校园快递代取管理系统的概览信息，可用于课程答辩演示。', bg=COLORS['card'], fg=COLORS['muted'], font=('Microsoft YaHei', 11))
        text.pack(anchor='w', padx=20, pady=16)

    def page_orders(self):
        card = self.create_card('订单管理')
        self.order_tree = self.make_tree(card, ['order_id', 'order_no', 'student', 'courier', 'express_company', 'tracking_no', 'reward', 'status', 'publish_time'])
        self.load_orders()
        self.order_tools(card)

    def page_order_logs(self):
        card = self.create_card('订单日志')
        self.log_tree = self.make_tree(card, ['log_id', 'order_no', 'action', 'operator_name', 'action_time', 'note'])
        self.load_order_logs()
        bar = tk.Frame(card, bg=COLORS['card'])
        bar.pack(fill='x', padx=20, pady=(0, 10))
        tk.Button(bar, text='刷新日志', bg=COLORS['primary'], fg='#111827', relief='flat', command=self.load_order_logs, width=12).pack(side='left', padx=6, pady=2, ipady=4)
        tk.Button(bar, text='导出日志', bg=COLORS['accent'], fg='#111827', relief='flat', command=self.exporter.export_logs, width=12).pack(side='left', padx=6, pady=2, ipady=4)

    def page_accept(self):
        card = self.create_card('接单大厅')
        self.accept_tree = self.make_tree(card, ['order_id', 'order_no', 'student', 'express_company', 'tracking_no', 'reward', 'status'])
        self.load_accept_orders()
        self.accept_tools(card)

    def page_users(self):
        card = self.create_card('用户管理')
        self.user_tree = self.make_tree(card, ['user_id', 'account', 'name', 'role', 'tel', 'status'])
        self.load_users()
        self.user_tools(card)

    def page_notice(self):
        card = self.create_card('公告管理')
        self.notice_tree = self.make_tree(card, ['notice_id', 'title', 'publisher', 'publish_time'])
        self.load_notices()
        bar = tk.Frame(card, bg=COLORS['card'])
        bar.pack(fill='x', padx=20, pady=(0, 10))
        for text, cmd in [('刷新公告', self.load_notices), ('新增公告', self.add_notice_dialog), ('编辑公告', self.edit_notice_dialog), ('删除公告', self.delete_notice)]:
            tk.Button(bar, text=text, bg=COLORS['primary'], fg='#111827', relief='flat', command=cmd, width=12).pack(side='left', padx=6, pady=2, ipady=4)

    def page_stats(self):
        card = self.create_card('数据统计')
        report = self.analytics.build_dashboard_report()
        txt = tk.Text(card, height=24, wrap='word', font=('Consolas', 11), bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary'], relief='flat')
        txt.pack(fill='both', expand=True, padx=20, pady=10)
        txt.insert('end', report)
        txt.configure(state='disabled')

    def page_tools(self):
        card = self.create_card('系统工具')
        desc = tk.Label(card, text='这里提供演示数据生成、数据导出和系统运维辅助功能。', bg=COLORS['card'], fg=COLORS['muted'], font=('Microsoft YaHei', 11))
        desc.pack(anchor='w', padx=20, pady=(0, 12))
        panel = tk.Frame(card, bg=COLORS['card'])
        panel.pack(fill='x', padx=20, pady=8)
        tools = [
            ('生成演示数据', self.seed_mock_data, COLORS['primary']),
            ('导出订单 CSV', self.exporter.export_orders, COLORS['accent']),
            ('导出用户 CSV', self.exporter.export_users, COLORS['accent_blue']),
            ('导出统计报告', self.report_exporter.export_data_report, COLORS['primary']),
            ('导出审计报告', self.report_exporter.export_audit_report, COLORS['accent']),
            ('导出健康报告', self.report_exporter.export_health_report, COLORS['accent_blue']),
            ('查看健康检查', self.show_health_dialog, COLORS['panel_2']),
            ('查看审计报告', self.show_audit_dialog, COLORS['panel_2']),
            ('数据库配置', self.open_db_settings, COLORS['panel_2']),
            ('测试数据库连接', self.test_db_connection, COLORS['panel_2']),
            ('帮助中心', self.show_help_dialog, COLORS['panel_2']),
            ('提交清单', self.show_checklist_dialog, COLORS['panel_2']),
        ]
        for text, cmd, color in tools:
            tk.Button(panel, text=text, bg=color, fg='#111827' if color != COLORS['panel_2'] else COLORS['text'], relief='flat', command=cmd, width=16).pack(side='left', padx=8, pady=8, ipady=6)
        health = self.analytics.health_report()
        runtime = self.runtime_state.summary()
        setting_lines = self.settings.as_lines()[:5]
        info = '\n'.join([f'{k}：{v}' for k, v in health])
        info += '\n\n运行状态：\n' + '\n'.join([f'{k}：{v}' for k, v in runtime.items()])
        info += '\n\n系统设置：\n' + '\n'.join(setting_lines)
        tk.Label(card, text=info, bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 11), justify='left').pack(anchor='w', padx=20, pady=16)

    def show_text_dialog(self, title, text):
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry('760x560')
        win.configure(bg=COLORS['card'])
        tk.Label(win, text=title, bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 16, 'bold')).pack(anchor='w', padx=18, pady=(18, 8))
        box = tk.Text(win, wrap='word', bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary'], relief='flat', font=('Microsoft YaHei', 10))
        box.pack(fill='both', expand=True, padx=18, pady=(0, 18))
        box.insert('end', text)
        box.configure(state='disabled')

    def show_health_dialog(self):
        self.show_text_dialog('数据库健康检查', self.health_checker.build_health_text())

    def show_audit_dialog(self):
        self.show_text_dialog('系统审计报告', self.audit_service.build_audit_report())

    def show_help_dialog(self):
        advice = StartupAdvisor(self.settings).build_advice()
        self.show_text_dialog('帮助中心', self.help_provider.build_text() + '\n\n' + advice)

    def show_checklist_dialog(self):
        self.show_text_dialog('提交清单', self.checklist_builder.build())

    def open_db_settings(self):
        DatabaseSettingsDialog(self, on_saved=self.reload_after_db_change, on_test=self.db_test_result)

    def test_db_connection(self):
        try:
            self.db.ping()
            messagebox.showinfo('连接正常', '当前数据库配置可正常连接。')
        except Exception as exc:
            messagebox.showerror('连接失败', f'{exc}\n\n请点击“数据库配置”检查主机、用户名、密码和端口是否正确。')

    def db_test_result(self, ok):
        if ok:
            self.runtime_state.clear_error()
        else:
            self.runtime_state.set_error('数据库连接测试失败')

    def reload_after_db_change(self):
        self.runtime_state.mark_dirty()
        messagebox.showinfo('提示', '数据库配置已更新，建议重新启动程序以加载新配置。')

    def page_password(self):
        card = self.create_card('修改密码')
        form = tk.Frame(card, bg=COLORS['card'])
        form.pack(fill='x', padx=20, pady=10)
        oldv = tk.StringVar()
        newv = tk.StringVar()
        self._add_entry(form, '原密码', oldv, '*')
        self._add_entry(form, '新密码', newv, '*')
        tk.Button(form, text='确认修改', bg=COLORS['primary'], fg='#111827', relief='flat', command=lambda: self.change_password(oldv.get(), newv.get()), width=12, height=1).pack(anchor='w', padx=4, pady=16, ipady=4)

    def _add_entry(self, parent, label, var, show=None):
        box = tk.Frame(parent, bg=COLORS['card'])
        box.pack(fill='x', pady=6)
        tk.Label(box, text=label, bg=COLORS['card'], fg=COLORS['muted'], font=('Microsoft YaHei', 10)).pack(anchor='w')
        tk.Entry(box, textvariable=var, show=show, font=('Microsoft YaHei', 11), relief='solid', bd=1, bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary']).pack(fill='x', pady=4, ipady=8)

    def get_dashboard_stats(self):
        try:
            return self.analytics.dashboard_stats()
        except Exception:
            return [('订单总数', 0), ('学生数', 0), ('代取员数', 0), ('待接单', 0)]

    def make_tree(self, parent, columns):
        frame = tk.Frame(parent, bg=COLORS['card'])
        frame.pack(fill='both', expand=True, padx=20, pady=6)
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=14)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor='center')
        tree.pack(side='left', fill='both', expand=True)
        ttk.Scrollbar(frame, orient='vertical', command=tree.yview).pack(side='right', fill='y')
        tree.configure(yscrollcommand=lambda *args: None)
        return tree

    def load_orders(self):
        for i in self.order_tree.get_children():
            self.order_tree.delete(i)
        try:
            rows = self.order_query.search_orders(limit=500)
            for r in rows:
                self.order_tree.insert('', 'end', values=(r['order_id'], r['order_no'], r['student'], r['courier'], r['express_company'], r['tracking_no'], r['reward'], r['status'], r['publish_time']))
        except Exception as e:
            messagebox.showinfo('提示', f'暂无订单数据，或当前数据库连接不可用。\n{e}')

    def load_accept_orders(self):
        for i in self.accept_tree.get_children():
            self.accept_tree.delete(i)
        try:
            rows = self.db.query('''
                SELECT o.order_id, o.order_no, s.name AS student, o.express_company, o.tracking_no, o.reward, o.status
                FROM express_order o
                JOIN users s ON o.student_id=s.user_id
                WHERE o.status='待接单'
                ORDER BY o.order_id DESC
            ''')
            for r in rows:
                self.accept_tree.insert('', 'end', values=(r['order_id'], r['order_no'], r['student'], r['express_company'], r['tracking_no'], r['reward'], r['status']))
        except Exception as e:
            messagebox.showinfo('提示', f'暂无可接订单，或当前数据库连接不可用。\n{e}')

    def load_users(self):
        for i in self.user_tree.get_children():
            self.user_tree.delete(i)
        try:
            rows = self.user_query.search_users()
            for r in rows:
                self.user_tree.insert('', 'end', values=(r['user_id'], r['account'], r['name'], r['role'], r['tel'], r['status']))
        except Exception as e:
            messagebox.showinfo('提示', f'暂无用户数据，或当前数据库连接不可用。\n{e}')

    def load_order_logs(self):
        for i in self.log_tree.get_children():
            self.log_tree.delete(i)
        try:
            rows = self.analytics.recent_activity()
            for r in rows:
                self.log_tree.insert('', 'end', values=(r['log_id'], r['order_no'], r['action'], r['operator_name'], r['action_time'], r['note']))
        except Exception as e:
            messagebox.showinfo('提示', f'暂无日志数据，或当前数据库连接不可用。\n{e}')

    def load_notices(self):
        for i in self.notice_tree.get_children():
            self.notice_tree.delete(i)
        try:
            rows = self.notice_service.list_notices()
            for r in rows:
                self.notice_tree.insert('', 'end', values=(r['notice_id'], r['title'], r['publisher'], r['publish_time']))
        except Exception as e:
            messagebox.showinfo('提示', f'暂无公告数据，或当前数据库连接不可用。\n{e}')

    def selected_notice_id(self):
        item = self.notice_tree.selection()
        if not item:
            return None
        return self.notice_tree.item(item[0], 'values')[0]

    def seed_mock_data(self):
        try:
            self.mock_seeder.seed_all()
            messagebox.showinfo('完成', '演示数据已生成，可在订单管理、接单大厅和数据统计中查看。')
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def add_notice_dialog(self):
        self.notice_dialog('新增公告')

    def edit_notice_dialog(self):
        notice_id = self.selected_notice_id()
        if not notice_id:
            messagebox.showwarning('提示', '请先选择一条公告，或先刷新列表。')
            return
        try:
            row = self.notice_service.get_notice(notice_id)
            self.notice_dialog('编辑公告', row)
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def notice_dialog(self, title, row=None):
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry('520x430')
        win.configure(bg=COLORS['card'])
        title_var = tk.StringVar(value=row['title'] if row else '')
        tk.Label(win, text='公告标题', bg=COLORS['card'], fg=COLORS['muted']).pack(anchor='w', padx=20, pady=(18, 4))
        tk.Entry(win, textvariable=title_var, bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary'], relief='flat').pack(fill='x', padx=20, ipady=8)
        tk.Label(win, text='公告内容', bg=COLORS['card'], fg=COLORS['muted']).pack(anchor='w', padx=20, pady=(14, 4))
        content = tk.Text(win, height=12, bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary'], relief='flat')
        content.pack(fill='both', expand=True, padx=20, pady=(0, 12))
        if row:
            content.insert('end', row['content'])

        def save():
            try:
                if row:
                    self.notice_service.update_notice(row['notice_id'], title_var.get(), content.get('1.0', 'end').strip())
                else:
                    self.notice_service.create_notice(title_var.get(), content.get('1.0', 'end').strip(), self.user.user_id)
                messagebox.showinfo('成功', '公告已保存，可在公告管理页面继续查看或编辑。')
                win.destroy()
                self.load_notices()
            except Exception as e:
                messagebox.showerror('错误', str(e))

        tk.Button(win, text='保存公告', bg=COLORS['primary'], fg='#111827', relief='flat', command=save, width=14).pack(pady=10, ipady=6)

    def delete_notice(self):
        notice_id = self.selected_notice_id()
        if not notice_id:
            messagebox.showwarning('提示', '请先选择一条公告，或先刷新列表。')
            return
        if not messagebox.askyesno('确认', '确定要删除该公告吗？'):
            return
        try:
            self.notice_service.delete_notice(notice_id)
            self.load_notices()
            messagebox.showinfo('成功', '公告已删除。')
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def order_tools(self, parent):
        bar = tk.Frame(parent, bg=COLORS['card'])
        bar.pack(fill='x', padx=20, pady=(0, 10))
        for txt, cmd in [('刷新', self.load_orders), ('订单详情', self.show_selected_order_detail), ('新增订单', self.add_order_dialog), ('取消订单', self.cancel_selected_order), ('标记完成', self.finish_selected_order), ('导出订单', self.exporter.export_orders)]:
            tk.Button(bar, text=txt, bg=COLORS['primary'], fg='#111827', relief='flat', command=cmd, width=12, height=1).pack(side='left', padx=6, pady=2, ipady=4)

    def accept_tools(self, parent):
        bar = tk.Frame(parent, bg=COLORS['card'])
        bar.pack(fill='x', padx=20, pady=(0, 10))
        for txt, cmd in [('刷新', self.load_accept_orders), ('接单', self.accept_selected_order)]:
            tk.Button(bar, text=txt, bg=COLORS['primary'], fg='#111827', relief='flat', command=cmd, width=12, height=1).pack(side='left', padx=6, pady=2, ipady=4)

    def user_tools(self, parent):
        bar = tk.Frame(parent, bg=COLORS['card'])
        bar.pack(fill='x', padx=20, pady=(0, 10))
        for txt, cmd in [('刷新', self.load_users), ('新增用户', self.add_user_dialog), ('导出用户', self.exporter.export_users)]:
            tk.Button(bar, text=txt, bg=COLORS['primary'], fg='#111827', relief='flat', command=cmd, width=12, height=1).pack(side='left', padx=6, pady=2, ipady=4)

    def selected_order_id(self, tree):
        item = tree.selection()
        if not item:
            return None
        return tree.item(item[0], 'values')[0]

    def show_selected_order_detail(self):
        oid = self.selected_order_id(self.order_tree)
        if not oid:
            messagebox.showwarning('提示', '请先选择一条订单，或先点击刷新。')
            return
        try:
            row = self.order_query.get_order_detail(oid)
            logs = self.order_query.get_order_logs(oid)
            if not row:
                messagebox.showerror('错误', '订单不存在，可能已被删除。')
                return
            lines = [
                f"订单编号：{row['order_no']}",
                f"学生：{row['student_name']}  电话：{row['student_tel'] or ''}",
                f"代取员：{row['courier_name']}  电话：{row['courier_tel'] or ''}",
                f"快递公司：{row['express_company']}",
                f"运单号：{row['tracking_no']}",
                f"收件地址：{row['pickup_address']}",
                f"送达地址：{row['delivery_address']}",
                f"包裹描述：{row['package_desc']}",
                f"悬赏金额：{row['reward']}",
                f"当前状态：{row['status']}",
                f"发布时间：{row['publish_time']}",
                f"接单时间：{row['accept_time'] or ''}",
                f"完成时间：{row['finish_time'] or ''}",
                '',
                '操作日志：',
            ]
            if logs:
                for log in logs:
                    lines.append(f"- {log['action_time']}  {log['operator_name']}  {log['action']}  {log['note']}")
            else:
                lines.append('- 暂无日志')
            self.show_text_dialog('订单详情', '\n'.join(lines))
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def add_order_dialog(self):
        win = tk.Toplevel(self)
        win.title('新增订单')
        win.geometry('420x430')
        win.configure(bg='white')
        fields = {}
        for label in ['收件地址', '送达地址', '快递公司', '运单号', '包裹描述', '悬赏金额']:
            box = tk.Frame(win, bg='white')
            box.pack(fill='x', padx=20, pady=6)
            tk.Label(box, text=label, bg='white').pack(anchor='w')
            v = tk.StringVar()
            tk.Entry(box, textvariable=v).pack(fill='x', ipady=5)
            fields[label] = v

        def save():
            order_no = 'PK' + datetime.now().strftime('%Y%m%d%H%M%S') + ''.join(random.choices(string.digits, k=4))
            try:
                self.order_service.create_order(self.user.user_id, {
                    '订单编号': order_no,
                    '收件地址': fields['收件地址'].get(),
                    '送达地址': fields['送达地址'].get(),
                    '快递公司': fields['快递公司'].get(),
                    '运单号': fields['运单号'].get(),
                    '包裹描述': fields['包裹描述'].get(),
                    '悬赏金额': fields['悬赏金额'].get(),
                })
                messagebox.showinfo('提示', '订单已新增，稍后可在订单管理页面查看。')
                win.destroy()
                self.load_orders()
            except Exception as e:
                messagebox.showerror('错误', str(e))

        tk.Button(win, text='保存', bg='#1f4f82', fg='white', command=save).pack(pady=20, ipadx=20, ipady=6)

    def accept_selected_order(self):
        oid = self.selected_order_id(self.accept_tree)
        if not oid:
            messagebox.showwarning('提示', '请先选择一条订单，或先点击刷新。')
            return
        try:
            self.order_service.accept_order(oid, self.user.user_id)
            messagebox.showinfo('提示', '接单成功，可在订单日志中查看操作记录。')
            self.load_accept_orders()
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def cancel_selected_order(self):
        oid = self.selected_order_id(self.order_tree)
        if not oid:
            messagebox.showwarning('提示', '请先选择一条订单，或先点击刷新。')
            return
        try:
            self.order_service.cancel_order(oid, self.user.user_id)
            self.load_orders()
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def finish_selected_order(self):
        oid = self.selected_order_id(self.order_tree)
        if not oid:
            messagebox.showwarning('提示', '请先选择一条订单，或先点击刷新。')
            return
        try:
            self.order_service.finish_order(oid, self.user.user_id)
            self.load_orders()
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def add_user_dialog(self):
        win = tk.Toplevel(self)
        win.title('新增用户')
        win.geometry('420x460')
        win.configure(bg='white')
        fields = {}
        for label in ['账号', '密码', '姓名', '角色', '电话', '学号']:
            box = tk.Frame(win, bg='white')
            box.pack(fill='x', padx=20, pady=6)
            tk.Label(box, text=label, bg='white').pack(anchor='w')
            v = tk.StringVar()
            if label == '角色':
                ttk.Combobox(box, textvariable=v, values=ROLE_OPTIONS, state='readonly').pack(fill='x', ipady=4)
            else:
                tk.Entry(box, textvariable=v).pack(fill='x', ipady=5)
            fields[label] = v

        def save():
            try:
                self.user_service.create_user({
                    '账号': fields['账号'].get(),
                    '密码': fields['密码'].get(),
                    '姓名': fields['姓名'].get(),
                    '角色': fields['角色'].get() or '学生',
                    '电话': fields['电话'].get(),
                    '学号': fields['学号'].get(),
                })
                messagebox.showinfo('提示', '用户已新增，可在用户管理列表中查看。')
                win.destroy()
                self.load_users()
            except Exception as e:
                messagebox.showerror('错误', str(e))

        tk.Button(win, text='保存', bg='#1f4f82', fg='white', command=save).pack(pady=20, ipadx=20, ipady=6)

    def change_password(self, old_pwd, new_pwd):
        if not old_pwd or not new_pwd:
            messagebox.showwarning('提示', '请填写原密码和新密码。')
            return
        try:
            self.auth_service.change_password(self.user.user_id, old_pwd, new_pwd)
            messagebox.showinfo('提示', '密码修改成功，下次登录请使用新密码。')
        except Exception as e:
            messagebox.showerror('错误', str(e))

    def logout(self):
        self.destroy()
        self.master_app.deiconify()
