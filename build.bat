@echo off
title PDF Merger - Build

set PYTHON=C:\Users\polestar\AppData\Local\Programs\Python\Python313\python.exe

echo ============================================
echo   PDF Merger - Build Windows EXE
echo ============================================
echo.

echo [1/3] Installing dependencies...
%PYTHON% -m pip install PyPDF2 pyinstaller -q
echo Done.

echo [2/3] Cleaning...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

echo [3/3] Building...
%PYTHON% -m PyInstaller --onefile --windowed --clean --name PDFMerger --add-data icon.ico:. --hidden-import PyPDF2 --hidden-import tkinter main.py

echo.
if exist "dist\PDFMerger.exe" (
    echo ============================================
    echo   BUILD SUCCESS
    for %%A in ("dist\PDFMerger.exe") do echo   File: dist\PDFMerger.exe  Size: %%~zA bytes
    echo ============================================
) else (
    echo ERROR: Build failed.
)
pause
