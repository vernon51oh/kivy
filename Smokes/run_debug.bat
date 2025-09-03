@echo off
echo Starting Smokes Application Debug Mode
echo ====================================
echo.
echo Checking for required files...
if exist "Smokes.exe" (
    echo [OK] Smokes.exe found
) else (
    echo [ERROR] Smokes.exe not found
    pause
    exit /b 1
)

if exist "smokes.ini" (
    echo [OK] smokes.ini found
) else (
    echo [ERROR] smokes.ini not found
    pause
    exit /b 1
)

echo.
echo Starting application with console output...
echo Press Ctrl+C to stop the application
echo ====================================
echo.

Smokes.exe
echo.
echo Application has exited. Press any key to close this window.
pause >nul
