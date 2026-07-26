import qrcode
from PIL import Image
from PySide6.QtGui import QImage, QPixmap

def generate_qr_code(data: str) -> Image.Image:
    """Tạo đối tượng Image QR Code từ dữ liệu chuỗi (URL)."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    # Tạo image với màu xanh chủ đạo
    img = qr.make_image(fill_color="#000000", back_color="white")
    return img

def pil_image_to_qpixmap(img: Image.Image) -> QPixmap:
    """Chuyển PIL Image thành QPixmap để hiển thị lên QLabel của PySide6."""
    img = img.convert("RGBA")
    data = img.tobytes("raw", "RGBA")
    qim = QImage(data, img.width, img.height, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qim)
