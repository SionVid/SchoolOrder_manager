import tkinter as tk
from tkinter import messagebox, ttk

from config import ROLE_OPTIONS
from database import Database
from models import User
from settings_dialog import DatabaseSettingsDialog
from services import AuthService
from theme import COLORS, FONTS
from ui_dashboard import DashboardWindow


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('校园快递代取管理系统')
        self.geometry('980x620')
        self.minsize(900, 560)
        self.configure(bg=COLORS['bg'])
        self.db = Database()
        self.auth_service = AuthService(self.db)
        self._build_ui()
        self.after(300, self.show_first_run_tip)

    def _build_ui(self):
        outer = tk.Frame(self, bg=COLORS['bg'])
        outer.pack(fill='both', expand=True)

        left = tk.Frame(outer, bg=COLORS['bg_soft'], width=390)
        left.pack(side='left', fill='y')
        left.pack_propagate(False)

        tk.Label(left, text='校园快递代取', bg=COLORS['bg_soft'], fg=COLORS['text'], font=('Microsoft YaHei', 28, 'bold')).pack(anchor='w', padx=32, pady=(48, 8))
        tk.Label(left, text='管理系统', bg=COLORS['bg_soft'], fg=COLORS['primary'], font=('Microsoft YaHei', 28, 'bold')).pack(anchor='w', padx=32)
        tk.Label(left, text='学生发布代取单 · 代取员接单 · 管理员统计管理', bg=COLORS['bg_soft'], fg=COLORS['muted'], font=('Microsoft YaHei', 11)).pack(anchor='w', padx=32, pady=(18, 0))

        art = tk.Canvas(left, width=320, height=260, bg=COLORS['bg_soft'], highlightthickness=0, bd=0)
        art.pack(anchor='w', padx=22, pady=(22, 0))
        art.create_oval(42, 28, 264, 250, fill=COLORS['panel_2'], outline=COLORS['border'], width=2)
        art.create_oval(76, 62, 230, 216, fill=COLORS['bg'], outline=COLORS['accent'], width=3)
        art.create_polygon(153, 50, 190, 112, 260, 124, 210, 168, 222, 238, 153, 202, 84, 238, 96, 168, 46, 124, 116, 112, fill=COLORS['primary'], outline='')
        art.create_rectangle(30, 172, 130, 196, fill=COLORS['accent'], outline='')
        art.create_rectangle(186, 172, 286, 196, fill=COLORS['accent_blue'], outline='')
        art.create_text(160, 242, text='Express Pick-up', fill=COLORS['text'], font=('Segoe UI', 13, 'bold'))

        right = tk.Frame(outer, bg=COLORS['bg'])
        right.pack(side='right', fill='both', expand=True)

        card = tk.Frame(right, bg=COLORS['card'], highlightbackground=COLORS['border'], highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor='center')

        tk.Label(card, text='用户登录', bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 22, 'bold')).pack(anchor='w', padx=28, pady=(26, 18))

        self.var_user = tk.StringVar(value='admin')
        self.var_pwd = tk.StringVar(value='123456')
        self.var_role = tk.StringVar(value='管理员')

        self._form_row(card, '账号', self.var_user)
        self._form_row(card, '密码', self.var_pwd, show='*')

        role_box = tk.Frame(card, bg=COLORS['card'])
        role_box.pack(fill='x', padx=28, pady=(8, 0))
        tk.Label(role_box, text='角色', bg=COLORS['card'], fg=COLORS['muted'], font=('Microsoft YaHei', 10)).pack(anchor='w')
        role_combo = ttk.Combobox(role_box, textvariable=self.var_role, values=ROLE_OPTIONS, state='readonly')
        role_combo.pack(fill='x', pady=6)
        role_combo.configure(height=6)

        btns = tk.Frame(card, bg=COLORS['card'])
        btns.pack(fill='x', padx=28, pady=18)
        btns.columnconfigure(0, weight=1, uniform='loginbtn')
        btns.columnconfigure(1, weight=1, uniform='loginbtn')
        login_btn = tk.Button(btns, text='登录', command=self.login, bg=COLORS['primary'], fg='#111827', activebackground=COLORS['primary_dark'], relief='flat', font=('Microsoft YaHei', 12, 'bold'))
        clear_btn = tk.Button(btns, text='清空', command=self.clear, bg=COLORS['panel_2'], fg=COLORS['text'], activebackground=COLORS['border'], relief='flat', font=('Microsoft YaHei', 12, 'bold'))
        login_btn.grid(row=0, column=0, sticky='ew', padx=(0, 6), ipady=8)
        clear_btn.grid(row=0, column=1, sticky='ew', padx=(6, 0), ipady=8)

        bottom = tk.Frame(card, bg=COLORS['card'])
        bottom.pack(fill='x', padx=28, pady=(0, 18))
        tk.Label(bottom, text='程序首次使用时，建议先完成数据库配置。登录账号必须存在于当前数据库中。', bg=COLORS['card'], fg=COLORS['muted'], font=('Microsoft YaHei', 9), wraplength=320, justify='left').pack(anchor='w')
        tk.Button(bottom, text='数据库配置', command=self.open_db_settings, bg=COLORS['panel_2'], fg=COLORS['text'], relief='flat').pack(anchor='e', pady=(10, 0), ipadx=10, ipady=4)
        tk.Button(bottom, text='测试数据库连接', command=self.test_db_connection, bg=COLORS['accent'], fg='#111827', relief='flat').pack(anchor='e', pady=(8, 0), ipadx=10, ipady=4)

    def _form_row(self, parent, label, var, show=None):
        box = tk.Frame(parent, bg=COLORS['card'])
        box.pack(fill='x', padx=28, pady=(10, 0))
        tk.Label(box, text=label, bg=COLORS['card'], fg=COLORS['muted'], font=('Microsoft YaHei', 10)).pack(anchor='w')
        tk.Entry(box, textvariable=var, show=show, font=('Microsoft YaHei', 11), relief='flat', bd=0, bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary']).pack(fill='x', pady=4, ipady=8)

    def clear(self):
        self.var_user.set('')
        self.var_pwd.set('')
        self.var_role.set('管理员')

    def login(self):
        user = self.var_user.get().strip()
        pwd = self.var_pwd.get().strip()
        role = self.var_role.get().strip()
        if not user or not pwd:
            messagebox.showwarning('提示', '请输入账号和密码。若尚未配置数据库，请先点击“数据库配置”填写连接信息。')
            return

        try:
            row = self.auth_service.login(user, pwd, role)
            self.withdraw()
            DashboardWindow(self, self.db, User(row['user_id'], row['account'], row['name'], row['role']))
        except Exception as e:
            messagebox.showerror('登录失败', f'{e}\n\n请先确认数据库配置是否正确、数据库是否已初始化，以及当前账号是否存在于数据库中。')

    def open_db_settings(self):
        DatabaseSettingsDialog(self)

    def test_db_connection(self):
        try:
            self.db.ping()
            messagebox.showinfo('连接正常', '当前数据库配置可正常连接。')
        except Exception as exc:
            messagebox.showerror('连接失败', f'{exc}\n\n请先点击“数据库配置”检查主机、用户名、密码和端口是否正确。')

    def show_first_run_tip(self):
        try:
            row_count = self.db.seed_check()
            if row_count == 0:
                messagebox.showinfo('首次使用提示', '当前数据库还没有业务数据。建议先点击“数据库配置”并测试连接，再执行数据库初始化。')
        except Exception:
            messagebox.showinfo('首次使用提示', '程序检测到数据库暂不可用。请先点击“数据库配置”填写本机 MySQL 信息，再使用“测试数据库连接”检查配置。')
