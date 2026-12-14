
@echo off
setlocal
title DataPilot AI Launcher

set "PROJECT_DIR=%~dp0"
cd /d "%PROJECT_DIR%"

echo ======================================
echo       STARTING DATAPILOT AI
echo ======================================

if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    pause
    exit /b 1
)

echo Starting PostgreSQL...
docker compose up -d
if errorlevel 1 (
    echo ERROR: Start Docker Desktop and try again.
    pause
    exit /b 1
)

echo Starting FastAPI...
start "DataPilot API" /D "%PROJECT_DIR%" cmd /k "call venv\Scripts\activate.bat && python -m uvicorn backend.realtime_api:app --reload --host 0.0.0.0 --port 8000"

timeout /t 3 /nobreak >nul

echo Starting Real-Time Data Generator...
start "DataPilot Generator" /D "%PROJECT_DIR%" cmd /k "call venv\Scripts\activate.bat && python -m backend.realtime_data_generator"

timeout /t 2 /nobreak >nul

echo Starting Streamlit...
start "DataPilot Streamlit" /D "%PROJECT_DIR%" cmd /k "call venv\Scripts\activate.bat && streamlit run frontend\app.py"

echo.
echo ======================================
echo       DATAPILOT AI STARTED
echo ======================================
echo API:      http://127.0.0.1:8000/docs
echo Dashboard: http://localhost:8501
echo.
pause
