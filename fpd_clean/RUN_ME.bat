@echo off
title Fake Profile Detection System
color 0A

echo ================================================
echo   Fake Profile Detection System - Auto Launcher
echo ================================================
echo.

:: Check Python
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo [ERROR] Python not found!
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during install!
    pause
    exit
)

echo [1/4] Python found!

:: Install requirements
echo [2/4] Installing required libraries...
python -m pip install -r requirements.txt
IF ERRORLEVEL 1 (
    echo [ERROR] Failed to install libraries!
    pause
    exit
)
echo Libraries installed!

:: Train models
echo [3/4] Training ML Models...
python backend\model.py
IF ERRORLEVEL 1 (
    echo [ERROR] Model training failed!
    pause
    exit
)
echo Models trained!

:: Start Backend in new window
echo [4/4] Starting Backend API...
start "Backend API - Port 8000" cmd /k "python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000"

:: Wait 3 seconds for backend to start
timeout /t 3 /nobreak >nul

:: Start Frontend in new window
echo Starting Streamlit Frontend...
start "Frontend UI - Port 8501" cmd /k "python -m streamlit run frontend\streamlit_app.py"

:: Wait and open browser
timeout /t 4 /nobreak >nul
echo.
echo ================================================
echo   App is running!
echo   Opening browser at http://localhost:8501
echo ================================================
start http://localhost:8501

echo.
echo Both windows are running.
echo Close those windows to stop the app.
echo.
pause
