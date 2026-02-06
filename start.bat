@echo off
REM CodeGuardian Web Application Startup Script (Windows)
REM This script starts both the FastAPI backend and React frontend

echo.
echo 🚀 Starting CodeGuardian Web Application...
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo ❌ Virtual environment not found. Please run setup first:
    echo    python -m venv venv
    echo    venv\Scripts\activate
    echo    pip install -r requirements.txt
    exit /b 1
)

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js is not installed. Please install Node.js from https://nodejs.org/
    exit /b 1
)

REM Install frontend dependencies if needed
if not exist "frontend\node_modules\" (
    echo 📦 Installing frontend dependencies...
    cd frontend
    call npm install
    cd ..
)

REM Start backend
echo 🔧 Starting FastAPI backend on http://localhost:8000...
start "CodeGuardian Backend" cmd /k "venv\Scripts\activate && python app.py"

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend
echo ⚛️  Starting React frontend on http://localhost:3000...
cd frontend
start "CodeGuardian Frontend" cmd /k "npm run dev"
cd ..

echo.
echo ✅ CodeGuardian is running!
echo    📚 API Documentation: http://localhost:8000/docs
echo    🌐 Web Interface: http://localhost:3000
echo.
echo Press any key to open the web interface...
pause >nul
start http://localhost:3000
