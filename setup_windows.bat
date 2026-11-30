@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo   GymFlow - First Time Windows Setup
echo ==========================================

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python was not found. Install Python 3.12 or newer and enable Add Python to PATH.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 goto :error
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 goto :error

echo Installing project dependencies...
python -m pip install --upgrade pip
if errorlevel 1 goto :error
python -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo Applying database migrations (this creates the missing database tables)...
python manage.py migrate --noinput
if errorlevel 1 goto :error

echo.
echo Setup completed successfully.
echo Create an admin account with: python manage.py createsuperuser
echo Then start the project using: run_windows.bat
pause
exit /b 0

:error
echo.
echo SETUP FAILED. Read the error shown above and fix it before starting the server.
pause
exit /b 1
