import os
import sys
from pathlib import Path

def get_base_dir() -> Path:
    """Trả về thư mục gốc của ứng dụng, hoạt động tốt với PyInstaller."""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent

BASE_DIR = get_base_dir()
APP_DIR = BASE_DIR / "app"
RESOURCES_DIR = APP_DIR / "resources"
MOBILE_WEB_DIR = RESOURCES_DIR / "mobile_web"

# Thư mục lưu trữ data của user
def get_user_data_dir() -> Path:
    app_data = Path(os.getenv('APPDATA', Path.home()))
    user_dir = app_data / "ThanhSonQRFile"
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir

USER_DATA_DIR = get_user_data_dir()
SETTINGS_FILE = USER_DATA_DIR / "settings.json"
HISTORY_FILE = USER_DATA_DIR / "history.json"
RECEIVED_DIR = USER_DATA_DIR / "received"
RECEIVED_DIR.mkdir(parents=True, exist_ok=True)
