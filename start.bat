@echo off
setlocal EnableExtensions
title ClipHarbor - Start

cd /d "%~dp0"

if not exist "backend\.venv\Scripts\uvicorn.exe" (
  echo [ERROR] Backend environment not found. Run setup.bat first.
  pause
  exit /b 1
)
if not exist "frontend\node_modules" (
  echo [ERROR] Frontend node_modules not found. Run setup.bat first.
  pause
  exit /b 1
)

echo Stopping any existing ClipHarbor servers...
call "%~dp0stop.bat" >nul 2>nul

echo Starting ClipHarbor Backend on http://127.0.0.1:8000 ...
start "ClipHarbor Backend" /D "%~dp0backend" /min cmd /k .venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000

echo Starting ClipHarbor Frontend on http://127.0.0.1:5173 ...
start "ClipHarbor Frontend" /D "%~dp0frontend" /min cmd /k npm run dev

echo.
echo Waiting for servers to become ready...
ping -n 5 127.0.0.1 >nul
echo.
echo ============================================
echo   ClipHarbor is running!
echo   Frontend : http://127.0.0.1:5173
echo   Backend  : http://127.0.0.1:8000/api/health
echo   Stop     : run stop.bat
echo ============================================
echo.
endlocal
