@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment not found. Run setup_windows.bat first.
    pause
    exit /b 1
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 exit /b 1

echo Checking database migrations...
python manage.py migrate --noinput
if errorlevel 1 (
    echo Database migration failed. The server was not started.
    pause
    exit /b 1
)

python manage.py check
if errorlevel 1 (
    echo Django system check failed. The server was not started.
    pause
    exit /b 1
)

python manage.py runserver
