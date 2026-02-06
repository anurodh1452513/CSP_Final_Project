# DCATS Server Startup Script
Write-Host "Starting DCATS Backend and Frontend Servers..." -ForegroundColor Green
Write-Host ""

# Get the script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& "$scriptDir\.venv\Scripts\Activate.ps1"

Write-Host ""
Write-Host "Starting Django Backend Server..." -ForegroundColor Yellow
Set-Location "$scriptDir\backend\dcats_backend"
Start-Process -FilePath "python" -ArgumentList "manage.py runserver 127.0.0.1:8000" -WindowStyle Normal

Write-Host ""
Write-Host "Starting React Frontend Server..." -ForegroundColor Yellow
Set-Location "$scriptDir\frontend\dcats-ui"
Start-Process -FilePath "npm" -ArgumentList "start" -WindowStyle Normal

Write-Host ""
Write-Host "Servers starting..." -ForegroundColor Green
Write-Host "Backend: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to exit (servers will continue running)..." -ForegroundColor Gray
Read-Host