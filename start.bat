@echo off
chcp 65001 > nul
title Subslate.ai

if not exist "venv\Scripts\activate.bat" (
    echo ========================================================
    echo  Required environment not found!
    echo  Launching Automated Setup Wizard...
    echo ========================================================
    echo.
    call install.bat
    echo.
)

if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    python main.py
) else (
    echo.
    echo [ERROR] Setup incomplete. Cannot start application.
)

pause