@echo off
chcp 65001 > nul
title Subslate.ai - Automated Setup Wizard

echo ========================================================
echo          Subslate.ai Automated Setup Wizard
echo ========================================================
echo.

:: 1. PYTHON CHECK
python --version >nul 2>&1
if %errorlevel% equ 0 goto PYTHON_READY

py --version >nul 2>&1
if %errorlevel% equ 0 goto PYTHON_READY

:: 2. DOWNLOAD & INSTALL PYTHON 3.12.10
echo [*] Python not found on system!
echo [*] Downloading Python 3.12.10 from official server...

curl -sSL "https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe" -o "python_installer.exe"
if not exist "python_installer.exe" (
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile 'python_installer.exe'"
)

echo [*] Installing Python 3.12.10 silently and adding to PATH...
start /wait python_installer.exe /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1 ShortWay=1
if exist "python_installer.exe" del python_installer.exe

set "PATH=%LocalAppData%\Programs\Python\Python312;%LocalAppData%\Programs\Python\Python312\Scripts;%PATH%"
timeout /t 3 > nul

:PYTHON_READY

:: 3. CREATE VIRTUAL ENVIRONMENT
echo.
echo [1/3] Creating Python Virtual Environment (venv)...
if not exist "venv" (
    python -m venv venv
    if errorlevel 1 (
        py -m venv venv
    )
)

:: 4. PIP, PYTORCH & DEPENDENCIES
echo [2/3] Installing PyTorch & Required Libraries...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt

:: 5. FFMPEG SETUP
echo [3/3] Checking FFmpeg and Tools...
python setup_deps.py

echo.
echo ========================================================
echo           ALL SETUP COMPLETED SUCCESSFULLY!
echo  You can start the application using start.bat
echo ========================================================
echo               Created by Cancixx
echo ========================================================
echo.
pause