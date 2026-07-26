@echo off
echo ===========================================
echo Build Thanh Son QR File EXE bằng PyInstaller
echo ===========================================

if not exist ".venv\Scripts\activate.bat" (
    echo [!] Khong tim thay moi truong ao .venv.
    echo Vui long chay: python -m venv .venv
    echo Sau do chay: .venv\Scripts\activate
    echo Va: pip install -r requirements.txt
    pause
    exit /b
)

call .venv\Scripts\activate.bat

echo [1/3] Cai dat PyInstaller...
pip install pyinstaller

echo [2/3] Xoa thu muc build cu...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [3/3] Dang build ung dung (dang onefile)...
pyinstaller --noconfirm --onefile --windowed --add-data "app/resources/mobile_web;app/resources/mobile_web/" --name "ThanhSonQRFile" "main.py"

echo ===========================================
echo Build hoan tat!
echo File EXE nam o: dist\ThanhSonQRFile.exe
echo ===========================================
pause
