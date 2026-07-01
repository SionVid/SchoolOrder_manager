import tkinter as tk
from tkinter import messagebox

from config import config_summary, ensure_example_config
from database import Database
from theme import COLORS


class DatabaseSettingsDialog(tk.Toplevel):
    def __init__(self, master, on_saved=None, on_test=None):
        super().__init__(master)
        self.title('数据库配置')
        self.geometry('500x440')
        self.configure(bg=COLORS['card'])
        self.on_saved = on_saved
        self.on_test = on_test
        ensure_example_config()
        cfg = Database.get_config()
        self.vars = {
            'host': tk.StringVar(value=cfg.get('host', '127.0.0.1')),
            'user': tk.StringVar(value=cfg.get('user', 'root')),
            'password': tk.StringVar(value=cfg.get('password', '')),
            'database': tk.StringVar(value=cfg.get('database', 'express_pickup')),
            'port': tk.StringVar(value=str(cfg.get('port', 3306))),
        }
        self.status_var = tk.StringVar(value='请填写数据库连接信息，然后点击“测试连接”验证配置。')
        self._build()

    def _row(self, label, key, show=None):
        box = tk.Frame(self, bg=COLORS['card'])
        box.pack(fill='x', padx=20, pady=6)
        tk.Label(box, text=label, bg=COLORS['card'], fg=COLORS['muted']).pack(anchor='w')
        tk.Entry(box, textvariable=self.vars[key], show=show, bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary'], relief='flat').pack(fill='x', ipady=7)

    def _build(self):
        tk.Label(self, text='数据库配置', bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 16, 'bold')).pack(anchor='w', padx=20, pady=(18, 8))
        tk.Label(self, text='此配置用于连接当前电脑上的 MySQL，请按实际环境填写。首次使用可先参考示例再修改。', bg=COLORS['card'], fg=COLORS['muted'], wraplength=440, justify='left').pack(anchor='w', padx=20, pady=(0, 8))
        self._row('主机地址', 'host')
        self._row('用户名', 'user')
        self._row('密码', 'password', show='*')
        self._row('数据库名', 'database')
        self._row('端口', 'port')

        btns = tk.Frame(self, bg=COLORS['card'])
        btns.pack(fill='x', padx=20, pady=(14, 6))
        tk.Button(btns, text='测试连接', bg=COLORS['accent'], fg='#111827', relief='flat', command=self.test_connection, width=12).pack(side='left', padx=(0, 8), ipady=5)
        tk.Button(btns, text='保存并应用', bg=COLORS['primary'], fg='#111827', relief='flat', command=self.save, width=14).pack(side='left', padx=(0, 8), ipady=5)
        tk.Button(btns, text='恢复默认', bg=COLORS['panel_2'], fg=COLORS['text'], relief='flat', command=self.reset_defaults, width=12).pack(side='left', ipady=5)

        tk.Label(self, textvariable=self.status_var, bg=COLORS['card'], fg=COLORS['muted'], justify='left', wraplength=440).pack(anchor='w', padx=20, pady=(10, 8))
        tk.Label(self, text=f'当前配置：{config_summary()}', bg=COLORS['card'], fg=COLORS['muted'], justify='left').pack(anchor='w', padx=20, pady=(0, 12))

    def _collect_config(self):
        return {
            'host': self.vars['host'].get().strip(),
            'user': self.vars['user'].get().strip(),
            'password': self.vars['password'].get().strip(),
            'database': self.vars['database'].get().strip(),
            'port': int(self.vars['port'].get().strip()),
        }

    def test_connection(self):
        try:
            Database.update_config(**self._collect_config())
            db = Database()
            db.ping()
            self.status_var.set('连接测试成功：当前配置可以正常连接数据库。')
            messagebox.showinfo('测试成功', '数据库连接正常。')
            if self.on_test:
                self.on_test(True)
        except Exception as exc:
            self.status_var.set(f'连接测试失败：{exc}')
            messagebox.showerror('测试失败', f'{exc}\n\n如果是 Access denied，请确认 MySQL 密码是否正确。')
            if self.on_test:
                self.on_test(False)

    def save(self):
        try:
            Database.update_config(**self._collect_config())
            self.status_var.set('数据库配置已保存。建议先测试连接，再重新启动程序。')
            messagebox.showinfo('成功', '数据库配置已保存。请重新启动程序后使用新的连接信息登录。')
            if self.on_saved:
                self.on_saved()
            self.destroy()
        except Exception as exc:
            messagebox.showerror('错误', f'{exc}\n\n请确认输入内容是否符合当前电脑上的数据库连接要求。')

    def reset_defaults(self):
        self.vars['host'].set('127.0.0.1')
        self.vars['user'].set('root')
        self.vars['password'].set('')
        self.vars['database'].set('express_pickup')
        self.vars['port'].set('3306')
        self.status_var.set('已恢复为示例配置。你可以修改后点击“测试连接”检查是否可用。')
