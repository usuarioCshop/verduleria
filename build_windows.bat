@echo off
setlocal

REM Build Verduleria El Chiri for Windows (run on Windows)
REM Requires: Python 3.10+ and pip

python -m pip install --upgrade pip
python -m pip install PySide6 pyinstaller

python -m PyInstaller --noconfirm --clean verduleria.spec

echo.
echo Build listo en dist\VerduleriaElChiri\
echo Ejecutable: dist\VerduleriaElChiri\VerduleriaElChiri.exe
pause
