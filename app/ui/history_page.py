from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QLabel
from PySide6.QtCore import Qt
from app.services.history_service import history_service

class HistoryWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        title = QLabel("Lịch sử truyền file")
        font = title.font()
        font.setBold(True)
        font.setPointSize(16)
        title.setFont(font)
        layout.addWidget(title)
        
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Thời gian", "Tên File", "Dung lượng", "Hướng", "Trạng thái"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        
        layout.addWidget(self.table)

    def load_data(self):
        records = history_service.get_all()
        self.table.setRowCount(len(records))
        
        for row, rec in enumerate(records):
            time_str = rec.get("timestamp", "")[:19].replace("T", " ")
            size_mb = f"{(rec.get('file_size', 0) / 1024 / 1024):.2f} MB"
            direction = "Điện thoại -> PC" if rec.get("direction") == "phone_to_pc" else "PC -> Điện thoại"
            
            self.table.setItem(row, 0, QTableWidgetItem(time_str))
            self.table.setItem(row, 1, QTableWidgetItem(rec.get("file_name", "")))
            self.table.setItem(row, 2, QTableWidgetItem(size_mb))
            self.table.setItem(row, 3, QTableWidgetItem(direction))
            self.table.setItem(row, 4, QTableWidgetItem(rec.get("status", "")))

