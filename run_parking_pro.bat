@echo off
title Smart Parking Pro - Launcher
color 0A

echo ============================================
echo       SMART PARKING PRO - AUTO SETUP
echo ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python from https://python.org
    pause
    exit /b
)

echo [1/3] Python found. Checking dependencies...
echo.

:: Install required packages silently
echo [2/3] Installing required packages (if missing)...
python -m pip install customtkinter mysql-connector-python --quiet --disable-pip-version-check

IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to install packages. Check your internet connection.
    pause
    exit /b
)

echo        customtkinter    - OK
echo        mysql-connector  - OK
echo.

:: Run the main app
echo [3/3] Launching Smart Parking Pro...
echo.
echo ============================================
python parking_pro_final.py

:: If app crashes, keep window open to show error
IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] App exited with an error. See above for details.
    echo Make sure MySQL is running and your password in the script is correct.
    pause
)
