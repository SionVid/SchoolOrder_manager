import tkinter as tk
from tkinter import messagebox, ttk

from theme import COLORS


class ScrollableTextPanel:
    def __init__(self, parent, title='', height=20):
        self.frame = tk.Frame(parent, bg=COLORS['card'])
        if title:
            tk.Label(self.frame, text=title, bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 12, 'bold')).pack(anchor='w', pady=(0, 8))
        self.text = tk.Text(
            self.frame,
            height=height,
            wrap='word',
            bg=COLORS['input'],
            fg=COLORS['text'],
            insertbackground=COLORS['primary'],
            relief='flat',
            font=('Microsoft YaHei', 10),
        )
        self.text.pack(side='left', fill='both', expand=True)
        scroll = ttk.Scrollbar(self.frame, orient='vertical', command=self.text.yview)
        scroll.pack(side='right', fill='y')
        self.text.configure(yscrollcommand=scroll.set)

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)

    def set_text(self, value):
        self.text.configure(state='normal')
        self.text.delete('1.0', 'end')
        self.text.insert('end', value)
        self.text.configure(state='disabled')

    def append(self, value):
        self.text.configure(state='normal')
        self.text.insert('end', value)
        self.text.configure(state='disabled')


class FormDialog(tk.Toplevel):
    def __init__(self, master, title, fields, on_submit, width=460, height=420):
        super().__init__(master)
        self.title(title)
        self.geometry(f'{width}x{height}')
        self.configure(bg=COLORS['card'])
        self.fields = {}
        self.on_submit = on_submit
        self.build(fields)

    def build(self, fields):
        for field in fields:
            label = field.get('label')
            kind = field.get('type', 'entry')
            default = field.get('default', '')
            box = tk.Frame(self, bg=COLORS['card'])
            box.pack(fill='x', padx=20, pady=6)
            tk.Label(box, text=label, bg=COLORS['card'], fg=COLORS['muted']).pack(anchor='w')
            if kind == 'combo':
                var = tk.StringVar(value=default)
                widget = ttk.Combobox(box, textvariable=var, values=field.get('values', []), state='readonly')
                widget.pack(fill='x', ipady=4)
            elif kind == 'text':
                widget = tk.Text(box, height=field.get('height', 5), bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary'], relief='flat')
                widget.pack(fill='x')
                widget.insert('end', default)
                var = None
            else:
                var = tk.StringVar(value=default)
                widget = tk.Entry(box, textvariable=var, bg=COLORS['input'], fg=COLORS['text'], insertbackground=COLORS['primary'], relief='flat')
                widget.pack(fill='x', ipady=7)
            self.fields[label] = (kind, var, widget)
        tk.Button(self, text='保存', bg=COLORS['primary'], fg='#111827', relief='flat', command=self.submit, width=12).pack(pady=18, ipady=6)

    def values(self):
        data = {}
        for label, (kind, var, widget) in self.fields.items():
            if kind == 'text':
                data[label] = widget.get('1.0', 'end').strip()
            else:
                data[label] = var.get()
        return data

    def submit(self):
        try:
            self.on_submit(self.values())
            self.destroy()
        except Exception as exc:
            messagebox.showerror('错误', str(exc))


class Confirm:
    @staticmethod
    def ask(title, text):
        return messagebox.askyesno(title, text)

    @staticmethod
    def info(title, text):
        messagebox.showinfo(title, text)

    @staticmethod
    def warn(title, text):
        messagebox.showwarning(title, text)

    @staticmethod
    def error(title, text):
        messagebox.showerror(title, text)


class EmptyState:
    def __init__(self, parent, title='暂无数据', description='当前页面没有可展示的数据'):
        self.frame = tk.Frame(parent, bg=COLORS['card'])
        tk.Label(self.frame, text=title, bg=COLORS['card'], fg=COLORS['text'], font=('Microsoft YaHei', 14, 'bold')).pack(pady=(30, 8))
        tk.Label(self.frame, text=description, bg=COLORS['card'], fg=COLORS['muted']).pack()

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
