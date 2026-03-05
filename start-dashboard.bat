@echo off
echo ============================================================
echo   FlowSync FTE - Starting Animated Robotic Website
echo ============================================================
echo.

REM Check if server is already running on port 8001
curl -s http://localhost:8001/health >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] API server is already running on port 8001
) else (
    echo [INFO] Starting API server on port 8001...
    start "FlowSync API Server" uvicorn api.main:app --reload --port 8001
    timeout /t 5 /nobreak >nul
)

echo.
echo [OK] Opening Animated Robotic Website...
start index-robotic.html

echo.
echo [OK] Opening Elegant Dashboard...
start dashboard-elegant.html

echo.
echo ============================================================
echo   Website & Dashboard are now open!
echo.
echo   - API Server: http://localhost:8001
echo   - Website: index-robotic.html (Animated Robots!)
echo   - Dashboard: dashboard-elegant.html
echo   - Swagger Docs: http://localhost:8001/docs
echo.
echo   Features:
echo   - 8000+ animated particles (mouse responsive)
echo   - 3 Animated robot avatars with moving eyes
echo   - Floating robot emojis in background
echo   - Blinking, looking, animated agents
echo   - Pulsing rings and glowing effects
echo   - Built with love by Fatima Nazeer
echo.
echo   Press Ctrl+C to stop this window (server runs separately)
echo ============================================================
echo.

REM Keep window open to show status
pause
