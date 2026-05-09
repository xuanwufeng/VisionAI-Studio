@echo off
setlocal

set "VENV_DIR=.venv"
set "BACKEND_DIR=image-recognition"
set "FRONTEND_DIR=frontend"
set "BACKEND_PORT=8081"
set "FRONTEND_PORT=5173"

echo ===============================================
echo         AI Image Recognition - Start
echo ===============================================
echo.

echo [1/3] Checking virtual environment...
if not exist "%VENV_DIR%\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first to create environment.
    pause
    exit /b 1
)

echo [2/3] Starting backend server (port: %BACKEND_PORT%)...
start "Backend - FastAPI" cmd /k "%VENV_DIR%\Scripts\python.exe -m uvicorn %BACKEND_DIR%.src.main:app --host 0.0.0.0 --port %BACKEND_PORT%"

echo Waiting for backend to start...
timeout /t 3 /nobreak >nul

echo [3/3] Starting frontend server (port: %FRONTEND_PORT%)...
start "Frontend - Vue" cmd /k "cd /d %FRONTEND_DIR% && npm run dev"

echo.
echo ===============================================
echo         Services Started Successfully!
echo ===============================================
echo.
echo Backend Service: http://localhost:%BACKEND_PORT%
echo Frontend Service: http://localhost:%FRONTEND_PORT%
echo.
echo Press any key to exit...
pause >nul