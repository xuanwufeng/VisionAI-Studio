@echo off
setlocal

echo ===============================================
echo         AI Image Recognition - Stop
echo ===============================================
echo.

echo Stopping Python processes...
taskkill /F /IM python.exe 2>nul || echo No Python processes found

echo Stopping Node.js processes...
taskkill /F /IM node.exe 2>nul || echo No Node.js processes found

echo.
echo ===============================================
echo         All Services Stopped
echo ===============================================
echo.
echo Press any key to exit...
pause >nul