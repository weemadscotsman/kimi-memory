@echo off
REM Kimi Memory CLI Launcher for Windows
REM Usage: kimi-mem.bat [command] [args]

set SCRIPT_DIR=%~dp0
set PYTHON_SCRIPT=%SCRIPT_DIR%scripts\kimi-mem.py

python "%PYTHON_SCRIPT%" %*
