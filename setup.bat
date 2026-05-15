@echo off
REM Data Preparation Toolkit - One-Time Setup
REM Run this ONCE after downloading the project from GitHub

echo.
echo ======================================================================
echo Data Preparation Toolkit - One-Time Setup
echo ======================================================================
echo.
echo [TESTED AND RECOMMENDED CONFIGURATION]
echo This toolkit is optimized and strictly verified for:
echo - Python 3.12.6 (Windows 64-bit)
echo - Python 3.12.10 (Windows 64-bit)
echo.
echo NOTICE: To prevent library dependency errors, this installer intentionally
echo blocks older micro-releases (e.g., 3.12.3) as well as newer lines (3.13+).
echo.
echo If you need to install a verified version, copy and paste a link below:
echo.
echo Download Python 3.12.6 (Windows 64-bit Direct Link):
echo https://www.python.org/ftp/python/3.12.6/python-3.12.6-amd64.exe
echo.
echo Download Python 3.12.10 (Windows 64-bit Direct Link):
echo https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe
echo ======================================================================
echo.

REM 1. Grab the exact active 3.12 string from the Python Launcher
for /f "tokens=*" %%i in ('py -3.12 --version 2^>^&1') do set "PY_VER=%%i"

REM 2. Enforce explicit boundaries against unauthorized patch releases
echo %PY_VER% | findstr /C:"3.12.6" /C:"3.12.10" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Incompatible Python environment detected.
    echo System Active Version: %PY_VER%
    echo.
    echo Dependency risk mitigation is active. Setup halted.
    echo Please run one of the verified installers listed above and try again.
    echo.
    pause
    exit /b 1
)

echo Verified Version Match Found:
echo %PY_VER%
echo.

REM Check if virtual environment already exists
if exist "myenv\" (
    echo WARNING: Virtual environment 'myenv' already exists.
    echo If you want to recreate it, please delete the 'myenv' folder first.
    echo.
    pause
    exit /b 1
)

REM 3. Deploy isolated environment via target version
echo Creating virtual environment using Python 3.12...
py -3.12 -m venv myenv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment.
    echo.
    pause
    exit /b 1
)
echo Virtual environment created successfully.
echo.

REM Activate virtual environment and install dependencies
echo Activating virtual environment...
call myenv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    echo.
    pause
    exit /b 1
)

echo Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo WARNING: Some dependencies may not have installed correctly.
    echo Please check the output above for errors.
    echo.
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo Setup Complete!
echo ======================================================================
echo.
echo You can now run the toolkit safely by double-clicking: run_launcher.bat
echo.
pause
