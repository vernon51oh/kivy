REM run in cmd not powershell run build.bat will compile the application and copy needed files to dist\Smokes folder

@echo off
echo Building Smokes application...
echo.

:: Clean previous builds
if exist "dist\Smokes" rmdir /s /q "dist\Smokes"
if exist "build" rmdir /s /q "build"

:: Build with PyInstaller
pyinstaller Smokes.spec --noconfirm --clean

:: Copy additional files to root directory
echo.
echo Copying additional files to root directory...
copy "smokes.ini" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied smokes.ini || echo ✗ Failed to copy smokes.ini
copy "changes.txt" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied changes.txt || echo ✗ Failed to copy changes.txt
copy "InstallSmokes.ps1" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied InstallSmokes.ps1 || echo ✗ Failed to copy InstallSmokes.ps1
copy "Install.bat" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied Install.bat || echo ✗ Failed to copy Install.bat
copy "readme.txt" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied readme.txt || echo ✗ Failed to copy readme.txt
copy "smokes_48x48.ico" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied smokes_48x48.ico || echo ✗ Failed to copy smokes_48x48.ico
copy "smokes_64x64.png" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied smokes_64x64.png || echo ✗ Failed to copy smokes_64x64.png
copy "version_info.txt" "dist\Smokes\" >nul 2>&1 && echo ✓ Copied version_info.txt || echo ✗ Failed to copy version_info.txt

echo.
echo Build completed! Files are in dist\Smokes\
echo.
dir "dist\Smokes\" /b

:: Set version number (update this when version changes)
set VERSION=1.4.2.0

:: Create destination directory if it doesn't exist
echo.
echo Creating deployment package...
set DEST_DIR=T:\Custom Programs\Smokes\Version%VERSION%
if not exist "%DEST_DIR%" (
    mkdir "%DEST_DIR%"
    echo ✓ Created directory: %DEST_DIR%
) else (
    echo ! Directory already exists: %DEST_DIR%
)

:: Check if 7-Zip is available (common installation paths)

set ZIP_CMD=powershell


:: Create zip file
echo.
echo Zipping contents to %DEST_DIR%\Smokes_v%VERSION%.zip...

if "%ZIP_CMD%"=="powershell" (
    :: Use PowerShell compression if 7-Zip not available
    powershell -Command "Compress-Archive -Path 'dist\Smokes\*' -DestinationPath '%DEST_DIR%\Smokes_v%VERSION%.zip' -Force"
    if %ERRORLEVEL% EQU 0 (
        echo ✓ Successfully created zip file using PowerShell
    ) else (
        echo ✗ Failed to create zip file using PowerShell
        goto :error
    )
) else (
    :: Use 7-Zip if available (better compression)
    %ZIP_CMD% a -tzip "%DEST_DIR%\Smokes_v%VERSION%.zip" "dist\Smokes\*" -mx=9
    if %ERRORLEVEL% EQU 0 (
        echo ✓ Successfully created zip file using 7-Zip
    ) else (
        echo ✗ Failed to create zip file using 7-Zip
        goto :error
    )
)

:: Copy individual files for easier access (optional)
echo.
echo Copying individual files for easy access...
copy "dist\Smokes\Smokes.exe" "%DEST_DIR%\" >nul 2>&1 && echo ✓ Copied Smokes.exe || echo ✗ Failed to copy Smokes.exe
copy "dist\Smokes\readme.txt" "%DEST_DIR%\" >nul 2>&1 && echo ✓ Copied readme.txt || echo ✗ Failed to copy readme.txt
copy "dist\Smokes\changes.txt" "%DEST_DIR%\" >nul 2>&1 && echo ✓ Copied changes.txt || echo ✗ Failed to copy changes.txt

:: Show final results
echo.
echo ================================================
echo DEPLOYMENT PACKAGE CREATED SUCCESSFULLY
echo ================================================
echo Location: %DEST_DIR%
echo Zip File: Smokes_v%VERSION%.zip
echo Version: %VERSION%
echo.
echo Contents of deployment directory:
dir "%DEST_DIR%" /b
echo.

:: Get file size of zip
for %%A in ("%DEST_DIR%\Smokes_v%VERSION%.zip") do (
    echo Zip file size: %%~zA bytes
)

echo.
echo Deployment package ready for distribution!
goto :end

:error
echo.
echo ================================================
echo ERROR: DEPLOYMENT PACKAGE CREATION FAILED
echo ================================================
echo Please check:
echo 1. T: drive is accessible
echo 2. You have write permissions to T:\Custom Programs\Smokes\
echo 3. 7-Zip or PowerShell compression is working
echo.

:end
pause