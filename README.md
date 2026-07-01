# SchoolOrder_manager

校园快递代取管理系统（SchoolTrans）是一个基于 Python + Tkinter + MySQL 的桌面管理系统，用于校园快递代取业务的订单管理、接单处理、公告发布、统计分析和数据导出。

## 功能简介

- 登录页支持学生、代取员、管理员三类角色
- 支持订单发布、接单、取消、完成和日志追踪
- 支持数据库配置、连接测试与首次运行引导
- 支持导出 CSV、统计报告、审计报告和健康检查报告
- 支持 PyInstaller 打包为 Windows 可执行程序

## 目录说明

- `schooltrans/`：核心源码目录
- `schema.sql`：数据库建表脚本
- `start_db_and_app.bat`：启动数据库并运行程序
- `build.bat`：打包脚本
- `requirements.txt`：Python 依赖
- `req/`：课程提交文档与相关材料

## 运行环境

- Windows 10 / 11
- Python 3.x
- MySQL 8.x 或兼容版本

## 安装依赖

```bash
pip install -r schooltrans/requirements.txt
```

## 首次运行

1. 安装并启动 MySQL
2. 检查 `schooltrans/db_config.json` 中的数据库配置
3. 执行数据库初始化：

```bash
cd schooltrans
python launcher.py init-db
```

4. 启动程序：

```bash
python launcher.py
```

## 打包

```bash
cd schooltrans
python launcher.py build
```

## 新电脑部署建议

如果你需要在新电脑上直接运行，建议先使用 `portable_setup.py` 或 `start_db_and_app.bat` 进行自动检测和引导。
