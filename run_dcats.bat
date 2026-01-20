@echo off
setlocal
title DCATS Unified Launcher

echo ==============================================================================
echo   DCATS: DIGITAL CONTENT AUTHENTICITY ^& TRACING SYSTEM - STARTUP
echo ==============================================================================
echo.

:: Get the directory where the batch file is located
set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%"

echo [1/2] Launching Django Backend...
start "DCATS Backend Server" cmd /k "cd /d backend\dcats_backend && ..\venv\Scripts\activate && python manage.py runserver"

echo [2/2] Launching React Frontend...
start "DCATS Frontend Server" cmd /k "cd /d frontend\dcats-ui && npm start"

echo.
echo ==============================================================================
echo   SUCCESS: Both servers are starting in separate windows.
echo   - Backend: http://127.0.0.1:8000
echo   - Frontend: http://localhost:3000
echo ==============================================================================
echo.
echo Press any key to close this launcher window (servers will keep running).
pause > nul
exit
