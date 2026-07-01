from pathlib import Path
import sys

PACKAGE_DIR = Path(__file__).resolve().parent
if str(PACKAGE_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGE_DIR))

__version__ = '1.0.0'
APP_NAME = '校园快递代取管理系统'
