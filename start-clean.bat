@echo off
REM DCATS Clean Development Startup Script (Windows)
REM Prevents legacy code and stale data issues

echo 🚀 Starting DCATS Development Environment (Clean Mode)
echo ==================================================

REM Function to kill existing processes
echo 🔧 Killing existing processes...
taskkill /f /im node.exe 2>nul
taskkill /f /im npm.exe 2>nul
taskkill /f /im python.exe 2>nul
taskkill /f /im manage.exe 2>nul
echo ✅ Processes killed

REM Function to clear caches
echo 🧹 Clearing all caches...

REM Clear Python cache
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc 2>nul
del /s /q *.pyo 2>nul

REM Clear Node.js cache
if exist node_modules\.cache rd /s /q node_modules\.cache
if exist .cache rd /s /q .cache
if exist build rd /s /q build
if exist dist rd /s /q dist

REM Clear Django cache
cd backend\dcats_backend
python manage.py clear_cache 2>nul
python manage.py collectstatic --noinput --clear 2>nul
cd ..\..
echo ✅ Caches cleared

REM Function to validate environment
echo 🔍 Validating development environment...

REM Check Python version
python --version
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

REM Check Node.js version
node --version
if errorlevel 1 (
    echo ❌ Node.js not found. Please install Node.js 16+
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist .venv (
    echo ⚠️ Virtual environment not found. Creating...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Install Python dependencies
echo 📦 Installing Python dependencies...
pip install -r backend\requirements.txt

REM Install Node.js dependencies
echo 📦 Installing Node.js dependencies...
cd frontend\dcats-ui
npm install
cd ..\..
echo ✅ Environment validated

REM Function to start services
echo 🚀 Starting services...

REM Start backend
echo 🔧 Starting Django backend...
cd backend\dcats_backend
start "Django Backend" cmd /k "python manage.py runserver"
cd ..\..

REM Wait for backend to start
echo ⏳ Waiting for backend to start...
timeout /t 5 /nobreak >nul

REM Start frontend
echo 🎨 Starting React frontend...
cd frontend\dcats-ui
start "React Frontend" cmd /k "npm start"
cd ..\..
echo ✅ Services started

echo.
echo 🎉 DCATS Development Environment Started!
echo ==================================
echo 📊 Backend: http://localhost:8000
echo 🎨 Frontend: http://localhost:3000
echo 🔧 Admin: http://localhost:8000/admin
echo.
echo Close this window to stop all services
echo.

REM Keep the script running
pause
