@echo off
setlocal enabledelayedexpansion

echo ============================================
echo   APEX COMMAND CENTER
echo ============================================

set ROOT=%~dp0
set VENV=%ROOT%venv

:: ── Create virtual environment if needed ──────────────────
if not exist "%VENV%\Scripts\activate.bat" (
    echo [1/3] Creating virtual environment...
    python -m venv "%VENV%"
    if errorlevel 1 (
        echo [!] Failed to create venv. Make sure Python 3.10+ is installed.
        pause
        exit /b 1
    )
    echo       Done.
) else (
    echo [1/3] Virtual environment found.
)

:: ── Activate venv ─────────────────────────────────────────
call "%VENV%\Scripts\activate.bat"

:: ── Install backend dependencies ──────────────────────────
echo [2/3] Installing backend dependencies...
pip install -r "%ROOT%backend\requirements.txt" --quiet --upgrade
if errorlevel 1 (
    echo [!] Backend install failed.
    pause
    exit /b 1
)

:: ── Start backend ─────────────────────────────────────────
echo [3/3] Starting services...
start "Apex Backend" cmd /k "call "%VENV%\Scripts\activate.bat" && cd /d "%ROOT%backend" && echo [BACKEND] Starting on http://localhost:8000 ... && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

:: Wait for backend to initialise
timeout /t 4 /nobreak >nul

:: ── Serve frontend (plain HTML — no Streamlit needed) ─────
start "Apex Frontend" cmd /k "cd /d "%ROOT%frontend" && echo [FRONTEND] Serving on http://localhost:8501 ... && python -m http.server 8501"

:: Open browser
timeout /t 3 /nobreak >nul
start http://localhost:8501/login.html

echo.
echo ============================================
echo   APEX COMMAND CENTER IS RUNNING
echo   Dashboard: http://localhost:8501
echo   Backend  : http://localhost:8000
echo   API docs : http://localhost:8000/docs
echo ============================================
echo.
echo This window can be closed. To stop the app,
echo close the "Apex Backend" and "Apex Frontend" windows.
pause
