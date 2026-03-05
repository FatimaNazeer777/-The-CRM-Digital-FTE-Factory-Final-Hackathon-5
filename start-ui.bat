@echo off
echo ============================================================
echo   FlowSync Customer Success FTE - UI Launcher
echo ============================================================
echo.
echo Starting API server...
start /B python -m uvicorn production.api.main:app --host 0.0.0.0 --port 8000

echo Waiting for server to start...
timeout /t 5 /nobreak >nul

echo.
echo Opening dashboard in browser...
start http://localhost:8000

echo.
echo ============================================================
echo   Dashboard is now running!
echo ============================================================
echo.
echo   UI Dashboard: http://localhost:8000
echo   API Docs:     http://localhost:8000/docs
echo   Health:       http://localhost:8000/health
echo   Metrics:      http://localhost:8000/metrics
echo.
echo Press Ctrl+C to stop the server.
echo ============================================================
