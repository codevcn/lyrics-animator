@echo off
title JIZURA Local Studio Server
echo ========================================================
echo   JIZURA - Procedural Motion & Kinetic Typography Studio
echo ========================================================
echo Starting local server on http://localhost:8765/ ...
echo Vietnamese app: http://localhost:8765/vi/
echo English app:    http://localhost:8765/en/
echo.
py server/local_server.py 8765
if errorlevel 1 (
    echo.
    echo Server stopped with error.
    pause
)
