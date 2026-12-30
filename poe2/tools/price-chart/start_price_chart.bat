@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
echo [1/3] Updating latest code...
git -C "%~dp0..\..\.." pull --ff-only origin main
if errorlevel 1 echo [WARN] git pull skipped or failed - continuing with local files.
echo [2/3] Collecting missing hourly prices...
python price_chart.py collect
if errorlevel 1 (
    echo [ERROR] collect failed. Check Python / internet connection.
    pause
    exit /b 1
)
echo [3/3] Opening PoE2 Price Chart...
python price_chart.py serve
pause
