@echo off
echo ========================================
echo Building Habit Tracker EXE
echo ========================================
echo.

REM Clean previous builds
echo [1/4] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo Done!
echo.

REM Install PyInstaller if not present
echo [2/4] Checking PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
) else (
    echo PyInstaller already installed!
)
echo.

REM Build executable
echo [3/4] Building executable...
pyinstaller habit_tracker.spec
echo.

REM Check if build succeeded
echo [4/4] Checking build...
if exist "dist\HabitTracker.exe" (
    echo.
    echo ========================================
    echo BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Your executable is ready:
    echo   dist\HabitTracker.exe
    echo.
    echo File size:
    for %%A in ("dist\HabitTracker.exe") do echo   %%~zA bytes
    echo.
    echo You can now:
    echo   1. Run: dist\HabitTracker.exe
    echo   2. Copy to another computer
    echo   3. Share with others
    echo.
) else (
    echo.
    echo ========================================
    echo BUILD FAILED!
    echo ========================================
    echo.
    echo Please check the errors above.
    echo.
)

pause