@echo off
chcp 65001 >nul
title Ozanlar Odasi 1.0 - Windows Uygulamasi Olusturuluyor
cd /d "%~dp0"
echo Ozanlar Odasi 1.0 hazirlaniyor...
py -3 -m pip install --upgrade pip
if errorlevel 1 goto hata
py -3 -m pip install -r requirements.txt
if errorlevel 1 goto hata
py -3 -m PyInstaller --noconfirm --clean --windowed --onefile --name "OzanlarOdasi" --add-data "ozanlar_app\assets;assets" --collect-all winotify --collect-all PIL ozanlar_app\main.py
if errorlevel 1 goto hata
echo.
echo BASARILI! Uygulamaniz dist\OzanlarOdasi.exe dosyasinda.
echo Bu EXE dosyasini Python kurulu olmayan Windows bilgisayarlara da verebilirsiniz.
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
  "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "OzanlarOdasi_1_0.iss"
  echo Kurulum paketi varsa Output klasorune olusturuldu.
) else (
  echo Isterseniz Inno Setup 6 kurarak tek dosyalik Kurulum.exe de olusturabilirsiniz.
)
pause
exit /b 0
:hata
echo.
echo Olusturma sirasinda hata olustu. Hata mesajini kontrol edin.
pause
exit /b 1
