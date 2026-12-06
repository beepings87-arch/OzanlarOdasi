@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -3 -m pip install --upgrade pip
py -3 -m pip install -r requirements.txt
echo.
echo Gerekli bilesenler yuklendi.
pause
