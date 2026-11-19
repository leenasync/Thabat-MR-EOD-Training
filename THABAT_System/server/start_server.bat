@echo off
REM Starts the THABAT dashboard server and opens the dashboard in the browser.
cd /d "%~dp0"
echo Installing / checking Python package "websockets"...
python -m pip install -q -r requirements.txt
start "" "%~dp0..\dashboard\thabat_dashboard.html"
python dashboard_server.py
pause
