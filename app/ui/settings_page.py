from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QFileDialog, QFormLayout, QMessageBox
from app.services.settings_service import settings_service
import os

class SettingsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        title = QLabel("Cài đặt hệ thống")
        font = title.font()
        font.setBold(True)
        font.setPointSize(16)
        title.setFont(font)
        layout.addWidget(title)
        
        form = QFormLayout()
        
        self.txt_download_folder = QLineEdit()
        btn_browse = QPushButton("Chọn...")
        btn_browse.clicked.connect(self.browse_folder)
        
        folder_layout = QHBoxLayout()
        folder_layout.addWidget(self.txt_download_folder)
        folder_layout.addWidget(btn_browse)
        
        self.txt_port = QLineEdit()
        
        form.addRow("Thư mục lưu file:", folder_layout)
        form.addRow("Cổng mặc định:", self.txt_port)
        
        layout.addLayout(form)
        layout.addStretch()
        
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("Lưu cài đặt")
        btn_save.clicked.connect(self.save_data)
        
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save)
        
        layout.addLayout(btn_layout)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Chọn thư mục lưu file")
        if folder:
            self.txt_download_folder.setText(folder)

    def load_data(self):
        self.txt_download_folder.setText(settings_service.get("download_folder"))
        self.txt_port.setText(str(settings_service.get("preferred_port")))

    def save_data(self):
        folder = self.txt_download_folder.text()
        if not os.path.exists(folder):
            QMessageBox.warning(self, "Lỗi", "Thư mục lưu file không tồn tại!")
            return
            
        try:
            port = int(self.txt_port.text())
            if port <= 0 or port > 65535:
                raise ValueError()
        except ValueError:
            QMessageBox.warning(self, "Lỗi", "Cổng không hợp lệ!")
            return
            
        settings_service.save_settings({
            "download_folder": folder,
            "preferred_port": port
        })
        
        QMessageBox.information(self, "Thành công", "Đã lưu cài đặt!")
