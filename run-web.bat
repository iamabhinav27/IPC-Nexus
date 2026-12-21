@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv
  if errorlevel 1 exit /b 1
)
".venv\Scripts\python.exe" -m pip install -r requirements-web.txt
if errorlevel 1 exit /b 1
echo Starting IPC Nexus. Open the URL printed below.
".venv\Scripts\python.exe" launch_web.py
pause
