@echo off
echo Starting DCATS Backend and Frontend Servers...
echo.

echo Activating virtual environment...
call "%~dp0.venv\Scripts\activate.bat"

echo.
echo Starting Django Backend Server...
cd "%~dp0backend\dcats_backend"
start "DCATS Backend" python manage.py runserver 127.0.0.1:8000

echo.
echo Starting React Frontend Server...
cd "%~dp0frontend\dcats-ui"
start "DCATS Frontend" npm start

echo.
echo Servers starting...
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:3000
echo.
echo Press any key to exit (servers will continue running)...
pause > nul