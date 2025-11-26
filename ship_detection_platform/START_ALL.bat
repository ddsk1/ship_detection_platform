@echo off
title Ship Detection Platform - Startup

echo ============================================================
echo Ship Detection Platform - Quick Start
echo ============================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found, please install Python 3.8+
    pause
    exit /b 1
)

echo [1/4] Starting REST API Service...
start "REST API" cmd /k "python api/rest_api.py --port 8000"
timeout /t 3 /nobreak >nul

echo [2/4] Starting WebSocket API Service...
start "WebSocket API" cmd /k "python api/websocket_api.py --port 8001"
timeout /t 3 /nobreak >nul

echo [3/4] Starting Web Frontend Service...
start "Web Frontend" cmd /k "python web/server.py --port 8080"
timeout /t 2 /nobreak >nul

echo [4/4] Opening Browser...
timeout /t 2 /nobreak >nul
start http://localhost:8080

echo.
echo ============================================================
echo All services started successfully!
echo ============================================================
echo.
echo Service URLs:
echo   - Web Frontend:  http://localhost:8080
echo   - REST API:      http://localhost:8000
echo   - WebSocket:     ws://localhost:8001
echo.
echo Press any key to close this window (services will continue)
echo To stop services, close the corresponding command windows
echo ============================================================
pause >nul
