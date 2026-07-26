import socket

def get_local_ip() -> str:
    """Tự động tìm địa chỉ IP LAN của máy tính."""
    # Kết nối giả đến một IP public (không truyền dữ liệu) để lấy IP thật của giao diện mạng đang dùng ra internet
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        pass
    
    # Fallback nếu không có internet: Lấy host name và tìm IP
    try:
        host_name = socket.gethostname()
        ip_address = socket.gethostbyname(host_name)
        if ip_address and ip_address != "127.0.0.1":
            return ip_address
    except Exception:
        pass

    return "127.0.0.1"

def get_free_port(start_port: int = 8765) -> int:
    """Tìm cổng đang trống bắt đầu từ start_port."""
    port = start_port
    while port < 65535:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("0.0.0.0", port)) != 0:
                return port
        port += 1
    raise RuntimeError("Không tìm thấy cổng trống.")
