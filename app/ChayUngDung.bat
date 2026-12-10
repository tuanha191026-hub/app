@echo off
cd /d "%~dp0"
python Main.py
if errorlevel 1 (
    echo.
    echo Chuong trinh dung voi ma loi %errorlevel%.
    pause
)