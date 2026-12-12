@echo off
setlocal
chcp 65001 >nul
title JIZURA - Build and Deploy to VPS

echo ========================================================
echo   JIZURA STUDIO - QUY TRINH BUILD VA DEPLOY LEN VPS
echo ========================================================
echo.

cd /d "%~dp0"

echo [1/2] Dang bien dich giao dien va cac ban ngon ngu (py build.py)...
py build.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Bien dich build.py that bai!
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [2/2] Dang trien khai len VPS (py deploy_vps.py %*)...
py deploy_vps.py %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Trien khai len VPS that bai!
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [SUCCESS] Toan bo quy trinh Build va Deploy da hoan tat thanh cong!
echo.

exit /b 0