@echo off
setlocal EnableExtensions
title ClipHarbor - Stop

echo Stopping ClipHarbor Backend (port 8000) and Frontend (port 5173)...

for %%P in (8000 5173) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr ":%%P " ^| findstr "LISTENING"') do (
    echo Stopping PID %%A on port %%P...
    taskkill /F /T /PID %%A >nul 2>nul
  )
)

echo Closing titled ClipHarbor windows...
taskkill /FI "WINDOWTITLE eq ClipHarbor Backend*" /T /F >nul 2>nul
taskkill /FI "WINDOWTITLE eq ClipHarbor Frontend*" /T /F >nul 2>nul

echo Done. Ports 8000 and 5173 are released.
endlocal
