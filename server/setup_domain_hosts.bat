@echo off
REM Chay voi quyen Administrator de kich hoat ten mien PRJ1restaurant
set HOSTS_FILE=%WINDIR%\System32\drivers\etc\hosts
echo ===================================================
echo   CAU HINH TEN MIEN NOI BO: PRJ1restaurant
echo ===================================================
findstr /i "PRJ1restaurant" "%HOSTS_FILE%" >nul
if %errorlevel% equ 0 (
    echo [OK] Ten mien PRJ1restaurant da ton tai trong hosts.
) else (
    echo 127.0.0.1 PRJ1restaurant >> "%HOSTS_FILE%"
    echo [THANH CONG] Da them 127.0.0.1 PRJ1restaurant vao hosts!
)
ipconfig /flushdns >nul
echo Hoan tat! Ban co the truy cap http://PRJ1restaurant:8080/ hoac cac cong he thong.
pause
