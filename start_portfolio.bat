@echo off
title Pawan Budha Portfolio Server
cd /d "%~dp0"

set "PY_CMD=python"
where python >nul 2>&1
if errorlevel 1 (
    if exist "C:\Users\LENOVO\AppData\Local\Python\bin\python.exe" (
        set "PY_CMD=C:\Users\LENOVO\AppData\Local\Python\bin\python.exe"
    )
)

echo Starting Dynamic Portfolio Backend on http://127.0.0.1:5000 ...
echo Admin Studio: http://127.0.0.1:5000/admin
start "" http://127.0.0.1:5000
"%PY_CMD%" app.py
pause
