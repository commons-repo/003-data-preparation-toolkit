@echo off
REM Signal Dataset Preparation Toolkit - Launcher
REM Double-click this file to run the toolkit

REM Check if virtual environment exists
if not exist "myenv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first to create the environment and install dependencies.
    echo.
    pause
    exit /b 1
)

REM Run the launcher using the virtual environment's Python
myenv\Scripts\python.exe launcher.py

REM Keep window open if there was an error
if errorlevel 1 (
    echo.
    echo An error occurred. See above for details.
    pause
)
