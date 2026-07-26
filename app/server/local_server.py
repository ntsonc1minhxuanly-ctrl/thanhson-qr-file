import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from PySide6.QtCore import QThread, Signal
from app.server.session_manager import session_manager
from app.paths import MOBILE_WEB_DIR
import asyncio

app = FastAPI(title="Thanh Sơn QR File API")

app.mount("/static", StaticFiles(directory=MOBILE_WEB_DIR), name="static")

from app.server.routes import router as api_router
app.include_router(api_router)

class ServerThread(QThread):
    started_signal = Signal()
    stopped_signal = Signal()
    error_signal = Signal(str)

    def __init__(self, host: str, port: int):
        super().__init__()
        self.host = host
        self.port = port
        self.server = None

    def run(self):
        try:
            config = uvicorn.Config(
                app=app, 
                host=self.host, 
                port=self.port, 
                log_level="info",
                log_config=None  # Vô hiệu hóa file config log mặc định để tránh lỗi khi build EXE
            )
            self.server = uvicorn.Server(config)
            
            # Gửi tín hiệu đã khởi động
            self.started_signal.emit()
            
            # Khởi chạy server
            # Note: uvicorn.Server.run() uses asyncio, it needs an event loop in this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.server.serve())
        except Exception as e:
            self.error_signal.emit(str(e))
        finally:
            self.stopped_signal.emit()

    def stop(self):
        if self.server:
            self.server.should_exit = True
