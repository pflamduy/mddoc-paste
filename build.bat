@echo off
echo ==========================================
echo   Mddoc Paste - Build Script
echo ==========================================
echo.

REM 1. Install dependencies
echo [1/2] Installing dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo.

REM 2. Build EXE with PyInstaller
echo [2/2] Building EXE with PyInstaller...
pyinstaller --onefile --noconsole --name "MddocPaste" --icon=NONE zerog_paste.py
if %ERRORLEVEL% neq 0 (
    echo ERROR: PyInstaller build failed.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo   Build complete!
echo   Output: dist\MddocPaste.exe
echo ==========================================
echo.
pause
