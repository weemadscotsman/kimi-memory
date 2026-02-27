# Kimi Memory CLI Launcher for PowerShell
# Usage: .\kimi-mem.ps1 [command] [args]

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonScript = Join-Path $ScriptDir "scripts\kimi-mem.py"

& python $PythonScript @args
