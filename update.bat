@echo off
setlocal EnableExtensions
title ClipHarbor - Update

cd /d "%~dp0"

if not exist "backend\.venv\Scripts\pip.exe" (
  echo [ERROR] Backend environment not found. Run setup.bat first.
  pause
  exit /b 1
)

echo Updating yt-dlp and yt-dlp-ejs inside backend\.venv ...
"backend\.venv\Scripts\pip.exe" install --upgrade "yt-dlp[default]"
if errorlevel 1 (
  echo [ERROR] Failed to update yt-dlp.
  pause
  exit /b 1
)

echo Current yt-dlp version:
"backend\.venv\Scripts\python.exe" -c "import yt_dlp; print(yt_dlp.version.__version__)"

echo.
echo Update complete! Restart ClipHarbor with stop.bat then start.bat.
endlocal
