@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (echo Run install.bat first. & pause & exit /b 1)
start "LUQEN API" cmd /k "cd /d %~dp0 && call .venv\Scripts\activate.bat && python -m luqen.cli api"
timeout /t 3 >nul
start "" http://127.0.0.1:8765/hq
echo LUQEN API is running in its own terminal. Close that terminal to stop it.
