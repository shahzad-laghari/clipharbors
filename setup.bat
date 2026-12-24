@echo off
setlocal EnableExtensions
title ClipHarbor - Setup

cd /d "%~dp0"
echo ============================================
echo   ClipHarbor Localhost Setup
echo ============================================
echo.

where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo [ERROR] Python 3.11+ was not found on PATH.
    echo Install Python from https://www.python.org/downloads/ and re-run setup.bat.
    pause
    exit /b 1
  )
  set "PY_CMD=python"
) else (
  py -3.11 -V >nul 2>nul
  if not errorlevel 1 (
    set "PY_CMD=py -3.11"
  ) else (
    set "PY_CMD=py"
  )
)

where node >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Node.js 20+ was not found on PATH.
  echo Install Node.js LTS from https://nodejs.org/ and re-run setup.bat.
  pause
  exit /b 1
)

if not exist "backend\.venv\Scripts\python.exe" (
  echo [1/3] Creating Python virtual environment...
  %PY_CMD% -m venv backend\.venv
  if errorlevel 1 (
    echo [ERROR] Failed to create Python venv.
    pause
    exit /b 1
  )
) else (
  echo [1/3] Python virtual environment already exists.
)

echo [2/3] Installing backend dependencies...
"backend\.venv\Scripts\python.exe" -m pip install --upgrade pip
"backend\.venv\Scripts\pip.exe" install -r backend\requirements.txt
if errorlevel 1 (
  echo [ERROR] Failed to install backend dependencies.
  pause
  exit /b 1
)

echo [3/3] Installing frontend dependencies...
pushd frontend
call npm install
if errorlevel 1 (
  popd
  echo [ERROR] Failed to install frontend dependencies.
  pause
  exit /b 1
)
popd

echo.
echo Checking optional/recommended media tools:
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo [WARN] FFmpeg not found on PATH. HD merging and MP3 conversion require FFmpeg.
) else (
  echo [OK] FFmpeg found.
)

if exist "backend\bin\deno.exe" (
  echo [OK] Project-local Deno found: backend\bin\deno.exe
) else (
  where deno >nul 2>nul
  if errorlevel 1 (
    echo [WARN] Deno not found. YouTube JS extraction (yt-dlp-ejs) requires Deno >= 2.3.0.
    echo        Place official deno.exe in backend\bin\deno.exe or add Deno to PATH.
  ) else (
    echo [OK] Deno found on PATH.
  )
)

echo.
echo Setup complete! Run start.bat to launch ClipHarbor.
endlocal
