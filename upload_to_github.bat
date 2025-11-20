@echo off
echo ============================================================
echo    GITHUB UPLOAD HELPER
echo    Ausbildung.de Scraper - Production Ready
echo ============================================================
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git is not installed!
    echo Please install Git from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo Step 1: Preparing repository...
echo.

REM Initialize git if not already done
if not exist .git (
    git init
    echo Git repository initialized.
) else (
    echo Git repository already exists.
)

REM Add all files
echo.
echo Step 2: Adding all files to git...
git add .

REM Show status
echo.
echo Step 3: Current git status:
git status --short

REM Commit
echo.
echo Step 4: Committing files...
git commit -m "Production ready - Ausbildung.de Nursing Job Scraper with Database"

echo.
echo ============================================================
echo    ALMOST DONE! Now you need to:
echo ============================================================
echo.
echo 1. Go to GitHub: https://github.com/new
echo 2. Create a new repository named: ausbildung-scraper
echo 3. DO NOT initialize with README, license, or .gitignore
echo 4. Copy the repository URL (it will look like:)
echo    https://github.com/YOUR_USERNAME/ausbildung-scraper.git
echo.
echo 5. Come back here and paste the URL when prompted
echo ============================================================
echo.

REM Prompt for GitHub URL
set /p GITHUB_URL="Enter your GitHub repository URL: "

if "%GITHUB_URL%"=="" (
    echo ERROR: No URL provided!
    pause
    exit /b 1
)

echo.
echo Step 5: Adding GitHub remote...
git remote remove origin 2>nul
git remote add origin %GITHUB_URL%

echo.
echo Step 6: Renaming branch to main...
git branch -M main

echo.
echo Step 7: Pushing to GitHub...
git push -u origin main

if errorlevel 1 (
    echo.
    echo ============================================================
    echo    ERROR: Push failed!
    echo ============================================================
    echo.
    echo Possible reasons:
    echo 1. Invalid repository URL
    echo 2. No GitHub authentication
    echo 3. Repository already has content
    echo.
    echo To fix authentication:
    echo 1. Go to: https://github.com/settings/tokens
    echo 2. Generate new token (classic)
    echo 3. Select scopes: repo (all)
    echo 4. Use token as password when prompted
    echo.
    echo Try again with: git push -u origin main
    echo ============================================================
    pause
    exit /b 1
)

echo.
echo ============================================================
echo    SUCCESS! Your code is now on GitHub!
echo ============================================================
echo.
echo Repository URL: %GITHUB_URL%
echo.
echo Next steps:
echo 1. View your repository on GitHub
echo 2. Deploy on Render.com: https://render.com
echo 3. Read DEPLOYMENT_GUIDE.md for deployment steps
echo.
echo ============================================================

pause
