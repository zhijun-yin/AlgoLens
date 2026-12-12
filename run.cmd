@echo off
setlocal
cd /d "%~dp0"
wsl.exe -d Ubuntu-24.04 -- python3 benchmark.py %*
if errorlevel 1 (
  pause
  exit /b 1
)
if exist "out\index.html" start "" "out\index.html"
