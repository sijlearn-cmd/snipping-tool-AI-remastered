@echo off
rem First run: creates a private .venv and installs SnapDoc into it (pip install -e .).
cd /d "%~dp0"
if exist ".venv\ready-v2.txt" goto run
echo Setting up SnapDoc for the first time - this takes about a minute...
where py >nul 2>nul
if %errorlevel%==0 (py -3 -m venv .venv) else (python -m venv .venv)
if not exist ".venv\Scripts\python.exe" goto nopython
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -e .
if errorlevel 1 goto failed
echo ok> ".venv\ready-v2.txt"
:run
start "" ".venv\Scripts\pythonw.exe" -m snapdoc
exit /b 0
:nopython
echo.
echo Python 3 was not found. Install it from https://www.python.org/downloads/
echo During install, tick "Add python.exe to PATH", then run this file again.
pause
exit /b 1
:failed
echo.
echo Installing packages failed. Check your internet connection and run this file again.
pause
exit /b 1
