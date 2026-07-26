import secrets
from datetime import datetime, timedelta

class SessionManager:
    def __init__(self):
        self.session_token = ""
        self.expiry_time = None
        self.connected_devices = {}
        
    def generate_new_session(self, expiry_minutes: int = 60) -> str:
        """Tạo token phiên mới và thời gian hết hạn."""
        self.session_token = secrets.token_urlsafe(32)
        self.expiry_time = datetime.now() + timedelta(minutes=expiry_minutes)
        self.connected_devices.clear()
        return self.session_token
        
    def is_valid_token(self, token: str) -> bool:
        if not self.session_token or not self.expiry_time:
            return False
        if token != self.session_token:
            return False
        if datetime.now() > self.expiry_time:
            return False
        return True

session_manager = SessionManager()
