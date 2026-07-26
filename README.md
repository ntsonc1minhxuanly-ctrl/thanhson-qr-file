# Thanh Sơn QR File

Phần mềm truyền file hai chiều qua mạng LAN (từ Điện thoại <-> Máy tính) thông qua quét mã QR an toàn.

## Tính năng nổi bật
- Quét mã QR để truyền file nhanh mà không cần tài khoản hay cáp kết nối.
- Sử dụng nội bộ mạng LAN, bảo mật tuyệt đối, file không tải lên server bên ngoài.
- Ứng dụng Desktop bằng PySide6, Server tích hợp FastAPI hiệu suất cao.
- Mobile Web Responsive trực quan.

## Hướng dẫn chạy từ mã nguồn

### Yêu cầu:
- Python 3.11 hoặc 3.12
- Đã cài đặt môi trường ảo

### Cài đặt và chạy:

1. **Tạo môi trường ảo:**
```bash
python -m venv .venv
```

2. **Kích hoạt môi trường (Windows):**
```bash
.\.venv\Scripts\activate
```

3. **Cài đặt thư viện:**
```bash
pip install -r requirements.txt
```

4. **Khởi chạy ứng dụng:**
```bash
python main.py
```

## Hướng dẫn Build EXE
Chỉ cần chạy file `build.bat`:
```cmd
build.bat
```
File EXE sẽ được tạo tại `dist/ThanhSonQRFile/ThanhSonQRFile.exe`.

## Ghi chú về Firewall
Khi chạy ứng dụng lần đầu, Windows Firewall có thể hỏi quyền truy cập mạng cho Python hoặc ứng dụng. Vui lòng **Allow Access (Private network)** để điện thoại có thể quét và tải trang.

## Môi trường hoạt động
- Chỉ cần PC và Điện thoại dùng chung mạng Wi-Fi / LAN.
- Có thể dùng với mạng host-spot (điểm phát Wi-Fi từ điện thoại hoặc PC).
