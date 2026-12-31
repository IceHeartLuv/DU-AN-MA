@echo off
chcp 65001 >nul
title K-BBQ Server
cd /d "%~dp0"
echo ======================================================================
echo    HỆ THỐNG QUẢN TRỊ KHO ^& BẾP K-BBQ
echo ======================================================================
echo  - Toàn chuỗi:     http://localhost:8080/
echo  - Bếp Trung Tâm:  http://localhost:8000/
echo  - Chi nhánh 1-4:  http://localhost:8001/  đến  http://localhost:8004/
echo  - Máy khác cùng mạng: thay localhost bằng địa chỉ IP của máy này.
echo.
echo Nếu báo [CỔNG BẬN], hãy tự đóng chương trình đang dùng cổng đó rồi chạy lại.
echo ======================================================================
start "" cmd /c "timeout /t 3 >nul & start http://localhost:8080/"
python "server\chain_server.py"
pause
