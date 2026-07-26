import json
import os
from datetime import datetime
from typing import List, Dict, Any
from app.paths import HISTORY_FILE
import uuid

class HistoryService:
    def __init__(self):
        self.history_file = HISTORY_FILE
        self.max_records = 5000
        self.records = self.load_history()

    def load_history(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.history_file):
            return []
            
        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def save_history(self):
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(self.records, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def add_record(self, file_name: str, file_size: int, direction: str, status: str = "completed"):
        record = {
            "id": uuid.uuid4().hex,
            "timestamp": datetime.now().isoformat(),
            "file_name": file_name,
            "file_size": file_size,
            "direction": direction,  # "phone_to_pc" or "pc_to_phone"
            "status": status
        }
        
        self.records.insert(0, record)
        if len(self.records) > self.max_records:
            self.records = self.records[:self.max_records]
            
        self.save_history()

    def get_all(self) -> List[Dict[str, Any]]:
        return self.records

history_service = HistoryService()
