@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (echo Run install.bat first. & pause & exit /b 1)
call .venv\Scripts\activate.bat
python -c "from pathlib import Path; from luqen.db import Database; import datetime; p=Path('backups'); p.mkdir(exist_ok=True); out=p/('luqen-'+datetime.datetime.now().strftime('%%Y%%m%%d-%%H%%M%%S')+'.db'); Database().backup(out); print('Backup saved:',out)"
pause
