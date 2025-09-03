@echo off
echo Starting Smokes Installation with elevated privileges...
echo.

PowerShell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process PowerShell -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File C:\Smokes\InstallSmokes.ps1' -Verb RunAs -Wait"

echo.
echo Installation script completed.

echo Closing...