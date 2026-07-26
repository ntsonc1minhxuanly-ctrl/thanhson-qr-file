import json
import os
from typing import Dict, Any
from app.paths import SETTINGS_FILE, RECEIVED_DIR

class SettingsService:
    def __init__(self):
        self.settings_file = SETTINGS_FILE
        self.default_settings = {
            "download_folder": str(RECEIVED_DIR),
            "preferred_port": 8765,
            "auto_start_server": False,
            "auto_regenerate_token": True,
            "token_expiry_minutes": 60,
            "max_devices": 5,
            "max_file_size_mb": 10240,
            "duplicate_file_action": "rename"
        }
        self.settings = {}
        self.settings = self.load_settings()

    def load_settings(self) -> Dict[str, Any]:
        if not os.path.exists(self.settings_file):
            self.save_settings(self.default_settings)
            return self.default_settings.copy()
            
        try:
            with open(self.settings_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Merge with defaults to ensure all keys exist
                merged = self.default_settings.copy()
                merged.update(data)
                return merged
        except Exception:
            return self.default_settings.copy()

    def save_settings(self, new_settings: Dict[str, Any]):
        self.settings.update(new_settings)
        try:
            with open(self.settings_file, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def get(self, key: str) -> Any:
        return self.settings.get(key, self.default_settings.get(key))

settings_service = SettingsService()
