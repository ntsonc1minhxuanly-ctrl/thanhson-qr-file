from PySide6.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QMessageBox, QFileDialog, QListWidget, QStackedWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from app.constants import APP_NAME, DEFAULT_PORT
from app.services.network_service import get_local_ip, get_free_port
from app.services.qr_service import generate_qr_code, pil_image_to_qpixmap
from app.server.local_server import ServerThread
from app.server.session_manager import session_manager
from app.server.download_manager import download_manager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} - Gửi file nhanh qua mã QR")
        self.resize(1100, 720)
        self.setMinimumSize(900, 620)
        
        self.server_thread = None
        self.current_ip = "127.0.0.1"
        self.current_port = DEFAULT_PORT

        self.setup_ui()
        self.setup_styles()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Left panel (Sidebar)
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        
        self.btn_home = QPushButton("Trang chủ", self)
        self.btn_transfer = QPushButton("Truyền file", self)
        self.btn_history = QPushButton("Lịch sử", self)
        self.btn_settings = QPushButton("Cài đặt", self)
        
        for btn in [self.btn_home, self.btn_transfer, self.btn_history, self.btn_settings]:
            btn.setObjectName("sidebar_btn")
            sidebar_layout.addWidget(btn)
        sidebar_layout.addStretch()
        
        main_layout.addWidget(sidebar)

        # Right panel (Main content - Stacked Widget)
        self.stacked_widget = QStackedWidget()
        
        # --- Page 0: Home (QR & Server) ---
        self.page_home = QWidget()
        home_layout = QVBoxLayout(self.page_home)
        
        self.title_label = QLabel(APP_NAME, self)
        font = QFont()
        font.setPointSize(24)
        font.setBold(True)
        self.title_label.setFont(font)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.status_label = QLabel("Trạng thái: Đã dừng", self)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.info_label = QLabel("IP: --- | Port: ---", self)
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.qr_label = QLabel(self)
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setMinimumSize(300, 300)
        
        self.url_label = QLabel("URL: ---", self)
        self.url_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        btn_layout = QHBoxLayout()
        self.btn_start_server = QPushButton("Bắt đầu Server", self)
        self.btn_stop_server = QPushButton("Dừng Server", self)
        self.btn_stop_server.setEnabled(False)
        self.btn_regenerate_qr = QPushButton("Tạo lại QR", self)
        
        btn_layout.addWidget(self.btn_start_server)
        btn_layout.addWidget(self.btn_stop_server)
        btn_layout.addWidget(self.btn_regenerate_qr)
        
        home_layout.addWidget(self.title_label)
        home_layout.addWidget(self.status_label)
        home_layout.addWidget(self.info_label)
        home_layout.addWidget(self.qr_label)
        home_layout.addWidget(self.url_label)
        home_layout.addLayout(btn_layout)
        home_layout.addStretch()
        
        # --- Page 1: Transfer (Share Files) ---
        self.page_transfer = QWidget()
        transfer_layout = QVBoxLayout(self.page_transfer)
        
        share_title = QLabel("Quản lý File Chia Sẻ (Từ Máy Tính -> Điện Thoại)")
        font_t = share_title.font()
        font_t.setBold(True)
        font_t.setPointSize(16)
        share_title.setFont(font_t)
        
        self.shared_list = QListWidget()
        self.btn_add_file = QPushButton("Chọn File Chia Sẻ", self)
        self.btn_add_file.clicked.connect(self.select_file_to_share)
        
        transfer_layout.addWidget(share_title)
        transfer_layout.addWidget(self.shared_list)
        transfer_layout.addWidget(self.btn_add_file)
        
        # --- Page 2 & 3: History & Settings ---
        from app.ui.history_page import HistoryWidget
        from app.ui.settings_page import SettingsWidget
        self.page_history = HistoryWidget(self)
        self.page_settings = SettingsWidget(self)
        
        # Thêm các trang vào StackedWidget
        self.stacked_widget.addWidget(self.page_home)
        self.stacked_widget.addWidget(self.page_transfer)
        self.stacked_widget.addWidget(self.page_history)
        self.stacked_widget.addWidget(self.page_settings)
        
        main_layout.addWidget(self.stacked_widget, 1)

        # Connect signals for server
        self.btn_start_server.clicked.connect(self.start_server)
        self.btn_stop_server.clicked.connect(self.stop_server)
        self.btn_regenerate_qr.clicked.connect(self.regenerate_qr)
        
        # Connect signals for sidebar navigation
        self.btn_home.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        self.btn_transfer.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        self.btn_history.clicked.connect(lambda: [self.page_history.load_data(), self.stacked_widget.setCurrentIndex(2)])
        self.btn_settings.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(3))

    def select_file_to_share(self):
        file_paths, _ = QFileDialog.getOpenFileNames(self, "Chọn File", "", "All Files (*)")
        for path in file_paths:
            shared = download_manager.add_file(path)
            if shared:
                self.shared_list.addItem(f"{shared.name} ({(shared.size / 1024 / 1024):.2f} MB)")
                


    def setup_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f6fa;
            }
            #sidebar {
                background-color: #2f3640;
            }
            #sidebar_btn {
                background-color: transparent;
                color: #dcdde1;
                border: none;
                padding: 15px;
                text-align: left;
                font-size: 16px;
                font-weight: bold;
            }
            #sidebar_btn:hover {
                background-color: #353b48;
                color: #00a8ff;
            }
            QLabel {
                color: #2f3640;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0097e6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #00a8ff;
            }
            QPushButton:disabled {
                background-color: #7f8fa6;
            }
        """)

    def start_server(self):
        if self.server_thread and self.server_thread.isRunning():
            return
            
        try:
            self.current_ip = get_local_ip()
            self.current_port = get_free_port(DEFAULT_PORT)
            
            self.status_label.setText("Trạng thái: Đang khởi động...")
            self.info_label.setText(f"IP: {self.current_ip} | Port: {self.current_port}")
            
            self.server_thread = ServerThread(host="0.0.0.0", port=self.current_port)
            self.server_thread.started_signal.connect(self.on_server_started)
            self.server_thread.stopped_signal.connect(self.on_server_stopped)
            self.server_thread.error_signal.connect(self.on_server_error)
            
            self.server_thread.start()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể khởi động server: {str(e)}")

    def stop_server(self):
        if self.server_thread:
            self.server_thread.stop()

    def regenerate_qr(self):
        if not self.server_thread or not self.server_thread.isRunning():
            return
        token = session_manager.generate_new_session(expiry_minutes=60)
        url = f"http://{self.current_ip}:{self.current_port}/connect?token={token}"
        self.url_label.setText(f"URL: {url}")
        
        pil_img = generate_qr_code(url)
        pixmap = pil_image_to_qpixmap(pil_img)
        self.qr_label.setPixmap(pixmap)

    def on_server_started(self):
        self.status_label.setText("Trạng thái: Đang hoạt động")
        self.btn_start_server.setEnabled(False)
        self.btn_stop_server.setEnabled(True)
        self.regenerate_qr()

    def on_server_stopped(self):
        self.status_label.setText("Trạng thái: Đã dừng")
        self.btn_start_server.setEnabled(True)
        self.btn_stop_server.setEnabled(False)
        self.qr_label.clear()
        self.url_label.setText("URL: ---")

    def on_server_error(self, err_msg):
        self.status_label.setText(f"Trạng thái: Có lỗi")
        QMessageBox.critical(self, "Lỗi Server", err_msg)
        self.on_server_stopped()

    def closeEvent(self, event):
        self.stop_server()
        if self.server_thread:
            self.server_thread.wait()
        event.accept()
