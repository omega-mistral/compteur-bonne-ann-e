@echo off
pip install pyinstaller
pyinstaller --onefile --windowed --name compte_a_rebour --add-data "petit_prince.png;." compte_a_rebour.py
echo.
echo EXE genere ici : dist\compte_a_rebour.exe
pause
