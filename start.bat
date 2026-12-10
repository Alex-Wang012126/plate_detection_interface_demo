@echo off
cd /d "%~dp0"
set "PYTHON=C:\anaconda3\envs\interface\python.exe"
"%PYTHON%" -c "import sys; assert sys.version_info[:2] == (3, 10), 'The Conda interface environment must use Python 3.10.'"
if errorlevel 1 (
  echo [ERROR] Check the Conda interface environment and Python 3.10 installation.
  pause
  exit /b 1
)
"%PYTHON%" app.py --host 127.0.0.1 --port 7100
pause
