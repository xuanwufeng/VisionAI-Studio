@echo off
setlocal

set "VENV_DIR=.venv"
set "BACKEND_DIR=image-recognition"
set "FRONTEND_DIR=frontend"

echo ===============================================
echo         AI Image Recognition Setup
echo ===============================================
echo.

echo [1/3] Checking Python virtual environment...
if exist "%VENV_DIR%\Scripts\python.exe" (
    echo Virtual environment already exists, skipping...
) else (
    echo Creating Python virtual environment...
    python -m venv %VENV_DIR%
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully
)

echo.
echo [2/3] Installing backend dependencies...
"%VENV_DIR%\Scripts\pip.exe" install -r "%BACKEND_DIR%\requirements.txt"
if %errorlevel% neq 0 (
    echo ERROR: Failed to install backend dependencies
    pause
    exit /b 1
)
echo Backend dependencies installed successfully

echo.
echo [3/3] Installing frontend dependencies...
cd /d "%FRONTEND_DIR%"
if exist "node_modules" (
    echo Frontend dependencies already installed, skipping...
) else (
    npm install
    if %errorlevel% neq 0 (
        echo ERROR: Failed to install frontend dependencies
        pause
        exit /b 1
    )
    echo Frontend dependencies installed successfully
)

cd /d ..

echo.
echo ===============================================
echo         Setup Complete!
echo ===============================================
echo.
echo To start the application:
echo   Double-click start.bat
echo.
echo To stop the application:
echo   Double-click stop.bat
echo.
echo Press any key to exit...
pause >nul