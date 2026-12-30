@echo off
chcp 65001 >nul
title K-BBQ PRIME CHAIN SERVER LAUNCHER
echo ======================================================================
echo    KHỞI ĐỘNG HỆ THỐNG MÁY CHỦ QUẢN TRỊ KHO & BẾP K-BBQ
echo ======================================================================
echo.

cd /d "%~dp0"

echo [1/2] Đang làm sạch các cổng mạng cũ (nếu bị treo)...
for %%p in (8080 8000 8001 8002 8003 8004) do (
    for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":%%p " ^| findstr "LISTENING"') do (
        taskkill /F /PID %%a >nul 2>&1
    )
)
set "TARGET_URL=http://localhost:8080/"
findstr /i "PRJ1restaurant" "%WINDIR%\System32\drivers\etc\hosts" >nul 2>&1
if %errorlevel% neq 0 (
    echo [THÔNG BÁO] Tên miền PRJ1restaurant chưa có trong hosts -> Hệ thống tự động dùng LOCALHOST.
) else (
    echo [OK] Tên miền PRJ1restaurant đã sẵn sàng!
)

echo [2/2] Đang khởi chạy máy chủ Python Chain Server...
echo.
echo CÁC ĐƯỜNG DẪN TRUY CẬP HỆ THỐNG (CLICK HOẶC DÁN VÀO TRÌNH DUYỆT):
echo  - Toàn bộ chuỗi (Port 8080): http://localhost:8080/
echo  - Bếp Trung Tâm (Port 8000): http://localhost:8000/  (hoặc http://localhost:8080/0)
echo  - Nhà Hàng 1 (Port 8001):    http://localhost:8001/  (hoặc http://localhost:8080/1)
echo  - Nhà Hàng 2 (Port 8002):    http://localhost:8002/  (hoặc http://localhost:8080/2)
echo  - Nhà Hàng 3 (Port 8003):    http://localhost:8003/  (hoặc http://localhost:8080/3)
echo  - Nhà Hàng 4 (Port 8004):    http://localhost:8004/  (hoặc http://localhost:8080/4)
echo.
echo ======================================================================
echo Đang mở trình duyệt tự động tại %TARGET_URL% sau 2 giây...
start "" cmd /c "timeout /t 2 >nul & start %TARGET_URL%"

python "server\chain_server.py"
pause
