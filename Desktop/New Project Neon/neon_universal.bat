@echo off

REM Simple auto-startup script
echo ================================================
echo 🤖 NEON CHATBOT - SIMPLE AUTO STARTUP
echo ================================================
echo.

REM Kill existing processes
echo 🔄 Cleaning up existing processes...
for /f "tokens=5" %%a in ('netstat -aon ^| find ":3000" ^| find "LISTENING"') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8000" ^| find "LISTENING"') do taskkill /f /pid %%a >nul 2>&1

REM Start backend
echo 📦 Starting Backend Server...
start "Neon Backend" cmd /k "cd /d %~dp0 && set PYTHONPATH=%~dp0 && python backend\core\api.py"

REM Wait a bit
echo ⏳ Waiting for backend...
timeout /t 8 /nobreak > nul

REM Start frontend
echo 🎨 Starting Frontend Server...
start "Neon Frontend" cmd /k "cd /d %~dp0\frontend && npm start"

REM Success message
echo.
echo ================================================
echo ✅ SERVERS STARTED!
echo ================================================
echo.
echo 🌐 Frontend: http://localhost:3000
echo 🔗 Backend: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo.
echo 💡 Servers running in background windows.
echo    Close those windows to stop servers.
echo.
echo This CMD window will stay open for 10 seconds.
echo (you can close it sooner if you want)

REM Keep window open for 10 seconds
timeout /t 10 /nobreak > nul

echo.
echo Window closing... (servers still running in background)
