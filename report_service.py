from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

from analytics import ReportBuilder
from audit_service import AuditService, DatabaseHealthChecker
from logger_config import get_logger

logger = get_logger(__name__)


class PlainTextReportExporter:
    def __init__(self, db, analytics):
        self.db = db
        self.analytics = analytics
        self.audit = AuditService(db)
        self.health = DatabaseHealthChecker(db)

    def choose_path(self, title, default_name):
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return filedialog.asksaveasfilename(
            title=title,
            defaultextension='.txt',
            initialfile=f'{default_name}_{stamp}.txt',
            filetypes=[('文本文件', '*.txt'), ('所有文件', '*.*')],
        )

    def save_text(self, text, title, default_name):
        path = self.choose_path(title, default_name)
        if not path:
            return False
        try:
            Path(path).write_text(text, encoding='utf-8')
            logger.info('文本报告导出成功 path=%s', path)
            messagebox.showinfo('导出成功', f'报告已保存到：\n{path}\n\n如需在另一台电脑查看，请复制该文件。')
            return True
        except Exception as exc:
            logger.exception('文本报告导出失败')
            messagebox.showerror('导出失败', f'{exc}\n\n请检查保存路径是否可写，或重新选择导出位置。')
            return False

    def export_data_report(self):
        text = ReportBuilder(self.analytics).build_text_report()
        return self.save_text(text, '导出数据统计报告', '数据统计报告')

    def export_audit_report(self):
        text = self.audit.build_audit_report()
        return self.save_text(text, '导出审计报告', '系统审计报告')

    def export_health_report(self):
        text = self.health.build_health_text()
        return self.save_text(text, '导出健康检查报告', '数据库健康检查')


class SubmissionChecklistBuilder:
    def __init__(self):
        self.required_files = [
            ('app.py', '程序入口'),
            ('config.py', '系统配置'),
            ('db_config.json', '数据库连接配置示例'),
            ('database.py', '数据库访问层'),
            ('models.py', '数据模型'),
            ('ui_login.py', '登录界面'),
            ('ui_dashboard.py', '主界面'),
            ('services.py', '业务服务层'),
            ('validators.py', '数据校验'),
            ('schema.sql', '数据库建表脚本'),
            ('requirements.txt', '依赖说明'),
            ('start_db_and_app.bat', '一键启动脚本'),
            ('dist/校园快递代取管理系统.exe', '打包后的程序'),
        ]

    def build(self):
        lines = ['课程作业最终提交清单', '=' * 28, '']
        for path, desc in self.required_files:
            exists = Path(path).exists()
            status = '已存在' if exists else '缺失'
            lines.append(f'{path:<35} {status:<6} {desc}')
        lines.extend([
            '',
            '提交建议：',
            '1. 保留源代码、多文件结构和数据库脚本。',
            '2. 保留可执行程序，便于教师直接运行验收。',
            '3. 保留说明文档和项目设计文档。',
            '4. 如需压缩提交，请将整个项目目录压缩为 zip。',
        ])
        return '\n'.join(lines)


class HelpDocumentProvider:
    def sections(self):
        return [
            ('登录说明', '选择正确角色并输入账号密码。账号需要存在于当前数据库中。'),
            ('学生操作', '学生可以在订单管理页面新增代取订单，填写快递公司、运单号、地址和悬赏金额。'),
            ('代取员操作', '代取员可以进入接单大厅查看待接单订单，选择订单后点击接单。'),
            ('管理员操作', '管理员可以管理用户、公告，导出数据，生成演示数据并查看统计报表。'),
            ('数据库说明', '系统使用 MySQL 保存数据，连接由 pymysql 完成，建表脚本为 schema.sql。数据库参数可在程序中配置。'),
            ('运行说明', '双击 start_db_and_app.bat 可尝试自动初始化数据库并启动程序。'),
            ('日志说明', '系统运行日志保存在 logs/system.log，可用于排查数据库连接和业务操作问题。'),
            ('首次运行建议', '先打开“数据库配置”填写本机 MySQL 信息，再使用“测试数据库连接”检查配置是否可用。'),
        ]

    def build_text(self):
        lines = ['系统帮助中心', '=' * 20, '']
        for title, content in self.sections():
            lines.append(title)
            lines.append('-' * len(title))
            lines.append(content)
            lines.append('')
        return '\n'.join(lines)
