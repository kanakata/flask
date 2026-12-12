@echo off
setlocal

if "%~1"=="" (
    echo Usage: %~nx0 ^<app_name^>
    exit /b 1
)

set "ROOT=D:\coding\python\native\apps\ui\flask\apps"
set "APP_DIR=%ROOT%\%~1"
set "VENV_PY=D:\coding\python\native\apps\ui\flask\.flask\Scripts\python.exe"

if not exist "%APP_DIR%\index.py" (
    echo Could not find "%APP_DIR%\index.py"
    exit /b 1
)

if not exist "%VENV_PY%" (
    echo Could not find virtual environment Python at "%VENV_PY%"
    exit /b 1
)

cd /d "%APP_DIR%" || exit /b 1

start "" "http://127.0.0.1:5000"
"%VENV_PY%" index.py