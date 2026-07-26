@echo off
title Hunger Atlas - local server
cd /d "%~dp0"
echo.
echo   ================================================
echo     THE HUNGER ATLAS - local server
echo   ================================================
echo.
echo     Open:  http://localhost:8080
echo.
echo     Keep this window OPEN while you browse.
echo     Press Ctrl+C or close it to stop.
echo.
start "" http://localhost:8080
python -m http.server 8080
pause
