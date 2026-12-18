@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (echo Python 3.10+ is required. & pause & exit /b 1)
py -3 -m venv .venv
call .venv\Scripts\activate.bat
if not exist ".env" copy .env.example .env >nul
python -m pip install --upgrade pip
pip install -e ".[test,desktop]"
python -m luqen.cli init
echo LUQÉN installed. Run start.bat.
pause
