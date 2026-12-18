@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (echo Run install.bat first. & pause & exit /b 1)
call .venv\Scripts\activate.bat
start "" http://127.0.0.1:8765/hq
python -m luqen.cli api
