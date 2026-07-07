@echo off
setlocal
cd /d %~dp0

where python >nul 2>nul
if errorlevel 1 (
  echo Python belum ditemukan. Install Python 3.11 atau lebih baru, lalu centang Add Python to PATH.
  pause
  exit /b 1
)

if not exist venv (
  python -m venv venv
)

call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
python seed.py

echo.
echo Instalasi selesai.
echo Jalankan run_windows.bat untuk membuka aplikasi.
pause
