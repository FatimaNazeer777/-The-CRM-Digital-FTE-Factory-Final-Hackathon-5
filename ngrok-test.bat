@echo off
REM ngrok-test.bat - Start the API server and expose it via ngrok for Twilio webhook testing (Windows version)

echo Starting Customer Success FTE API server...
echo.

REM Start the FastAPI server in the background
start /B uvicorn api.main:app --reload --port 8000

REM Wait a moment for the server to start
timeout /t 2 /nobreak >nul

echo.
echo Server started.
echo.
echo Starting ngrok tunnel...
echo.
echo ============================================================
echo Paste this URL into Twilio Console as your webhook endpoint:
echo   [ngrok URL will appear below]/webhooks/whatsapp
echo ============================================================
echo.

REM Start ngrok to expose port 8000
ngrok http 8000
