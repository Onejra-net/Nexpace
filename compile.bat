@echo off
cd /d "%~dp0"

:: Virtual environment
if not exist .venv (
    echo Creating virtual environment...
    py -m venv .venv

    if errorlevel 1 (
        echo Failed to create the virtual environment.
        pause
        exit /b 1
    )
)

set "PYTHON_EXE=.venv\Scripts\python.exe"
set "PIP_EXE=.venv\Scripts\pip.exe"
set "PYINSTALLER_EXE=.venv\Scripts\pyinstaller.exe"

:: pip
echo Updating pip...
"%PIP_EXE%" install --quiet --upgrade pip

if errorlevel 1 (
    echo Failed to upgrade pip.
    pause
    exit /b 1
)

echo Installing dependencies...
"%PIP_EXE%" install --quiet PySide6 pypdf pyinstaller

if errorlevel 1 (
    echo Failed to install required packages.
    pause
    exit /b 1
)

:: Install from requirements.txt
if exist requirements.txt (
    echo Installing requirements.txt...
    "%PIP_EXE%" install --quiet -r requirements.txt

    if errorlevel 1 (
        echo Failed to install packages from requirements.txt.
        pause
        exit /b 1
    )
)

:: Stop previous Nexpace instance
echo Stopping previous Nexpace instance...
taskkill /f /im Nexpace.exe >nul 2>&1

echo Cleaning previous build...

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist Nexpace.spec del /f /q Nexpace.spec

echo.
echo Building Nexpace...
echo.

"%PYINSTALLER_EXE%" ^
    --noconsole ^
    --onedir ^
    --name Nexpace ^
    --icon=icon.ico ^
    --clean ^
    --add-data "translations.json;." ^
    --add-data "version.txt;." ^
    main.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo Build failed.
    echo ========================================
    pause
    exit /b 1
)

if exist translations.json copy /Y translations.json dist\Nexpace\ >nul
if exist version.txt copy /Y version.txt dist\Nexpace\ >nul

:: Portable marker
echo Nexpace portable build > dist\Nexpace\PORTABLE.txt

:: Temporary build files
if exist build rmdir /s /q build
if exist Nexpace.spec del /f /q Nexpace.spec

:: Verify
if not exist dist\Nexpace\Nexpace.exe (
    echo.
    echo Nexpace.exe was not created.
    pause
    exit /b 1
)

start "" "dist\Nexpace\Nexpace.exe"

exit /b 0