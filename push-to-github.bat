@echo off
echo ============================================================
echo   FlowSync FTE - Push to GitHub
echo ============================================================
echo.
echo This script will help you push your code to GitHub
echo.

REM Check if git is installed
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Git is not installed!
    echo Install from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo [OK] Git is installed
echo.

REM Get GitHub username
set /p GITHUB_USERNAME="Enter your GitHub username: "
if "%GITHUB_USERNAME%"=="" (
    echo [ERROR] GitHub username cannot be empty
    pause
    exit /b 1
)

echo.
echo [INFO] Creating repository on GitHub...
echo.
echo Please follow these steps in your browser:
echo.
echo 1. Go to: https://github.com/new
echo 2. Repository name: customer-success-fte
echo 3. Description: AI-Powered Customer Success FTE
echo 4. Keep it Private or make it Public (your choice)
echo 5. DO NOT initialize with README (we already have one)
echo 6. Click "Create repository"
echo.
pause

echo.
echo [INFO] Adding GitHub remote...
git remote remove origin 2>nul
git remote add origin https://github.com/%GITHUB_USERNAME%/customer-success-fte.git

echo.
echo [INFO] Pushing to GitHub...
echo This may take a few minutes...
echo.

git push -u origin master

if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo   SUCCESS! Your code is now on GitHub!
    echo ============================================================
    echo.
    echo Your repository URL:
    echo https://github.com/%GITHUB_USERNAME%/customer-success-fte
    echo.
    echo Next steps:
    echo 1. Visit your repository on GitHub
    echo 2. Go to Settings ^> Actions (enable GitHub Actions if needed)
    echo 3. Follow DEPLOYMENT.md to deploy your app
    echo.
    echo Deployment Options:
    echo - Railway: https://railway.app (Easiest - Recommended)
    echo - Render:  https://render.com
    echo - Heroku:  https://heroku.com
    echo.
    echo ============================================================
) else (
    echo.
    echo ============================================================
    echo   Push failed! Common issues:
    echo ============================================================
    echo.
    echo 1. Repository doesn't exist on GitHub
    echo    - Create it at: https://github.com/new
    echo.
    echo 2. Authentication failed
    echo    - Use GitHub Personal Access Token instead of password
    echo    - Create token at: https://github.com/settings/tokens
    echo.
    echo 3. Remote URL is incorrect
    echo    - Check: git remote -v
    echo    - Update: git remote set-url origin YOUR_REPO_URL
    echo.
    echo ============================================================
)

echo.
pause
