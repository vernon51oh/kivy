@echo off
echo Smokes Application - Quick Setup
echo =================================
echo.

REM Check if we're in the right directory
if not exist "Smokes.exe" (
    echo ERROR: Smokes.exe not found in current directory!
    echo Please run this script from the deployment folder.
    pause
    exit /b 1
)

REM Check if config file exists
if not exist "smokes.ini" (
    echo ERROR: smokes.ini configuration file not found!
    pause
    exit /b 1
)

echo Checking system requirements...
echo.

REM Check for ODBC drivers
echo Checking for SQL Server ODBC drivers...
reg query "HKLM\SOFTWARE\ODBC\ODBCINST.INI\ODBC Driver 17 for SQL Server" >nul 2>&1
if %errorlevel% == 0 (
    echo ✓ ODBC Driver 17 for SQL Server found
    goto :drivers_ok
)

reg query "HKLM\SOFTWARE\ODBC\ODBCINST.INI\ODBC Driver 13 for SQL Server" >nul 2>&1
if %errorlevel% == 0 (
    echo ✓ ODBC Driver 13 for SQL Server found
    goto :drivers_ok
)

reg query "HKLM\SOFTWARE\ODBC\ODBCINST.INI\ODBC Driver 11 for SQL Server" >nul 2>&1
if %errorlevel% == 0 (
    echo ✓ ODBC Driver 11 for SQL Server found
    goto :drivers_ok
)

echo ⚠ WARNING: No modern SQL Server ODBC drivers found!
echo Please install Microsoft ODBC Driver for SQL Server.
echo Download from: https://aka.ms/downloadmsodbcsql
echo.
echo The application may still work with legacy drivers...
echo.

:drivers_ok
echo.
echo System check complete!
echo.
echo Before running the application:
echo 1. Edit smokes.ini to configure your database connection
echo 2. Ensure your SQL Server is accessible
echo 3. Double-click Smokes.exe to start the application
echo.
echo If you encounter problems:
echo - Run run_debug.bat for diagnostic information
echo - Check README.txt for detailed troubleshooting
echo.
pause
