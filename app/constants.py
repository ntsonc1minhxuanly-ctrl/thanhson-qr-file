APP_NAME = "Thanh Sơn QR File"
APP_VERSION = "1.0.0"

DEFAULT_PORT = 8765
DEFAULT_HOST = "0.0.0.0"

WS_ENDPOINT = "/ws"

# Các trạng thái của Server
class ServerState:
    STOPPED = "Đã dừng"
    STARTING = "Đang khởi động..."
    RUNNING = "Đang hoạt động"
    HAS_CLIENT = "Có thiết bị kết nối"
    TRANSFERRING = "Đang truyền file"
    ERROR = "Có lỗi"
