@echo off
REM ============================================================================
REM FlowSync FTE - Complete Setup After Cloning
REM Run this file to set up and start the project
REM ============================================================================

echo.
echo ============================================================================
echo   FlowSync FTE - Setup & Start
echo ============================================================================
echo.

REM Step 1: Install dependencies
echo [Step 1/4] Installing dependencies...
call setup.bat

echo.
echo ============================================================================
echo   IMPORTANT: Add Your API Key
echo ============================================================================
echo.
echo Opening .env file - add your GEMINI_API_KEY
echo Get key from: https://makersuite.google.com/app/apikey
echo.
pause

REM Step 2: Open .env for editing
notepad .env

echo.
echo ============================================================================
echo   Starting API Server...
echo ============================================================================
echo.
echo API will run on: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.
echo Opening UI in browser...
timeout /t 3 /nobreak >nul
start index.html

REM Step 3: Start API server
call start.bat
