@echo off
chcp 65001 >nul
title K-BBQ Demo
cd /d "%~dp0"
echo Bản DEMO, số liệu mô phỏng tháng 12/2026. Không đụng tới CSDL thật.
echo Mở http://localhost:8090/ và chọn ngày 31/12/2026.
if not exist "data\kbbq_demo.db" python "server\make_demo_db.py"
set "KBBQ_DB=%~dp0data\kbbq_demo.db"
set "KBBQ_PORTS=8090"
set "KBBQ_TODAY=2026-12-31"
start "" cmd /c "timeout /t 3 >nul & start http://localhost:8090/"
python "server\chain_server.py"
pause
