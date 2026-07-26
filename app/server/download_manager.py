import uuid
import os
from typing import Dict, List, Optional
from pydantic import BaseModel

class SharedFile(BaseModel):
    id: str
    name: str
    path: str
    size: int
    mime_type: str

class DownloadManager:
    def __init__(self):
        self.shared_files: Dict[str, SharedFile] = {}

    def add_file(self, file_path: str) -> Optional[SharedFile]:
        if not os.path.exists(file_path):
            return None
            
        file_stat = os.stat(file_path)
        file_name = os.path.basename(file_path)
        file_id = uuid.uuid4().hex
        
        # Determine mime type roughly
        ext = os.path.splitext(file_name)[1].lower()
        mime_type = "application/octet-stream"
        if ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"]:
            mime_type = f"image/{ext[1:]}"
        elif ext in [".mp4", ".avi", ".mkv", ".mov"]:
            mime_type = f"video/{ext[1:]}"
        elif ext in [".pdf"]:
            mime_type = "application/pdf"
        elif ext in [".txt"]:
            mime_type = "text/plain"
            
        shared_file = SharedFile(
            id=file_id,
            name=file_name,
            path=file_path,
            size=file_stat.st_size,
            mime_type=mime_type
        )
        self.shared_files[file_id] = shared_file
        return shared_file

    def remove_file(self, file_id: str):
        if file_id in self.shared_files:
            del self.shared_files[file_id]

    def get_file(self, file_id: str) -> Optional[SharedFile]:
        return self.shared_files.get(file_id)

    def get_all_files(self) -> List[dict]:
        return [
            {
                "id": f.id,
                "name": f.name,
                "size": f.size,
                "mime_type": f.mime_type
            }
            for f in self.shared_files.values()
        ]

download_manager = DownloadManager()
