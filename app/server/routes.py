import os
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, StreamingResponse
from app.server.session_manager import session_manager
from app.server.websocket_manager import ws_manager
from app.paths import MOBILE_WEB_DIR, RECEIVED_DIR
import aiofiles
import uuid

router = APIRouter()

def verify_token(token: str):
    if not session_manager.is_valid_token(token):
        raise HTTPException(status_code=403, detail="Phiên kết nối không hợp lệ hoặc đã hết hạn")
    return token

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = None):
    if not token or not session_manager.is_valid_token(token):
        await websocket.close(code=1008)
        return
        
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming WS messages if needed
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

@router.get("/connect", response_class=HTMLResponse)
async def connect_page(token: str):
    verify_token(token)
    index_path = MOBILE_WEB_DIR / "index.html"
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except Exception:
        raise HTTPException(status_code=404, detail="Không tìm thấy giao diện")

@router.get("/api/status")
def get_status():
    return {"status": "running"}

@router.post("/api/upload")
async def upload_file(
    request: Request,
    file: UploadFile = File(...)
):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Thiếu token")
        
    token = auth_header.split(" ")[1]
    verify_token(token)

    # Lấy đường dẫn lưu file từ cài đặt
    from app.services.settings_service import settings_service
    from app.services.history_service import history_service
    
    download_folder = settings_service.get("download_folder")
    save_dir = Path(download_folder) if download_folder else RECEIVED_DIR
    save_dir.mkdir(parents=True, exist_ok=True)

    # Làm sạch tên file
    safe_filename = "".join(c for c in file.filename if c.isalnum() or c in " ._-()").strip()
    if not safe_filename:
        safe_filename = f"file_{uuid.uuid4().hex[:8]}"

    # Xử lý trùng tên
    file_path = save_dir / safe_filename
    base, ext = os.path.splitext(safe_filename)
    counter = 1
    while file_path.exists():
        file_path = save_dir / f"{base} ({counter}){ext}"
        counter += 1

    # Lưu file dạng streaming theo chunk (hỗ trợ file lớn)
    try:
        await ws_manager.send_event("upload_started", {"filename": safe_filename})
        async with aiofiles.open(file_path, 'wb') as out_file:
            while content := await file.read(1024 * 1024):  # 1MB chunks
                await out_file.write(content)
                # In real scenario, we can calculate progress here, but XMLHttpRequest tracks upload from client side to server.
                # So the client knows the progress. The server just saves it.
        
        await ws_manager.send_event("upload_completed", {"filename": safe_filename})
        
        # Ghi nhận lịch sử
        file_size = os.path.getsize(file_path)
        history_service.add_record(file_path.name, file_size, "phone_to_pc")
        
        return {"status": "success", "filename": file_path.name}
    except Exception as e:
        if file_path.exists():
            os.remove(file_path)
        await ws_manager.send_event("upload_failed", {"filename": safe_filename, "error": str(e)})
        raise HTTPException(status_code=500, detail=f"Lỗi khi lưu file: {str(e)}")

from app.server.download_manager import download_manager
import mimetypes

@router.get("/api/shared-files")
def get_shared_files(token: str):
    verify_token(token)
    return {"files": download_manager.get_all_files()}

@router.get("/api/download/{file_id}")
async def download_file(file_id: str, token: str):
    verify_token(token)
    shared_file = download_manager.get_file(file_id)
    if not shared_file:
        raise HTTPException(status_code=404, detail="File không tồn tại hoặc đã bị hủy chia sẻ")
        
    if not os.path.exists(shared_file.path):
        download_manager.remove_file(file_id)
        raise HTTPException(status_code=404, detail="File không còn tồn tại trên hệ thống")
        
    # Xử lý streaming response
    def file_iterator(path):
        with open(path, "rb") as file_data:
            while chunk := file_data.read(1024 * 1024):  # 1MB chunks
                yield chunk

    from urllib.parse import quote
    filename_encoded = quote(shared_file.name)
    headers = {
        "Content-Disposition": f"attachment; filename*=UTF-8''{filename_encoded}"
    }

    return StreamingResponse(
        file_iterator(shared_file.path),
        media_type=shared_file.mime_type,
        headers=headers
    )
