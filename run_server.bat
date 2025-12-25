@echo off
REM Quick start script for NGO Donation Platform
REM This runs the server in the foreground (terminal window)

echo ========================================
echo NGO Donation Platform Server
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please create it first: python -m venv venv
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check activation
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo.
echo Starting server at http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/health
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

REM Start the server using uvicorn directly
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

echo.
echo Server stopped.
pause
