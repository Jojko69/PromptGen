@echo off
title PromptGen AI
echo.
echo  ==========================================
echo   PromptGen AI - uruchamianie...
echo  ==========================================
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo  [!] Nie znaleziono srodowiska venv.
    echo      Uruchamiam instalacje...
    echo.
    python -m venv venv
    venv\Scripts\pip install -r requirements.txt
    echo.
)

echo  [OK] Aktywacja srodowiska...
call venv\Scripts\activate.bat

echo  [OK] Uruchamiam serwer Flask...
echo.
echo  >> Otworz przegladarke: http://127.0.0.1:5000
echo  >> Zatrzymaj: Ctrl+C
echo.

python app.py

pause
