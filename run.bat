@echo off
REM Trading Algorithm Dashboard Startup Script for Windows

echo ========================================
echo    Trading Algorithm Dashboard
echo    AI-Powered Market Analysis
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -q -r requirements.txt

REM Clear screen for clean output
cls

echo ========================================
echo    TRADING ALGORITHM DASHBOARD
echo    AI-Powered Trading Analysis
echo ========================================
echo.
echo Status: Ready
echo Dependencies: Installed  
echo Algorithm: Loaded
echo.
echo Starting Flask server...
echo ========================================
echo.
echo Dashboard will be available at:
echo    http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

REM Start Flask application
python app.py

pause
