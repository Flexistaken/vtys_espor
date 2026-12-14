@echo off
chcp 65001 >nul
title E-spor Turnuva Yonetim Sistemi
cd /d "%~dp0uygulama"

rem Python var mi?
where python >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python bulunamadi. Python 3 kurulu olmali ve PATH'e eklenmis olmali.
    pause
    exit /b 1
)

rem pyodbc yuklu mu? Degilse yukle.
python -c "import pyodbc" >nul 2>&1
if errorlevel 1 (
    echo pyodbc yuklu degil, yukleniyor...
    python -m pip install --user -r requirements.txt
)

rem Uygulamayi ac. Hata olursa pencere acik kalsin.
python espor_app.py
if errorlevel 1 (
    echo.
    echo [HATA] Uygulama hata ile kapandi.
    pause
)
