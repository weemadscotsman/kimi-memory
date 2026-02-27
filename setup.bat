@echo off
REM Kimi Memory System Setup Script for Windows

echo =========================================
echo    Kimi Memory System Setup
echo =========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.8+
    exit /b 1
)

echo [OK] Python found
python --version

REM Check pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] pip not found!
    exit /b 1
)

echo [OK] pip found

REM Check kimi-cli
kimi --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] kimi-cli not found! You'll need to install it:
    echo    pip install kimi-cli
    echo    or visit: https://github.com/moonshot-ai/Kimi-cli
) else (
    echo [OK] kimi-cli found
    kimi --version
)

echo.
echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    exit /b 1
)

echo [OK] Dependencies installed

echo.
echo Creating default profile...
python scripts\kimi-mem.py profile list >nul 2>&1

echo.
echo =========================================
echo    Setup Complete!
echo =========================================
echo.
echo Next steps:
echo   1. Place your chat logs in an accessible folder
echo   2. Run: .\kimi-mem ingest "path\to\chat.json"
echo   3. Start chatting: .\kimi-mem chat
echo.
echo For help: .\kimi-mem --help
echo.
pause
