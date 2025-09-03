SMOKES INVENTORY MANAGEMENT SYSTEM - INSTALLATION GUIDE
=======================================================

INSTALLATION INSTRUCTIONS:
1. Extract the Smokes_v1.3.0.0.zip to C:\Smokes  ( You will have to create a new directoy C:\Smokes, files should be in C:\Smokes)
2. Run Install.bat
3. When prompted, enter the server name or IP address of the SMS Server in store that has the SQL database
4. Enter store number in 3-digit format (i.e., 001, 002, etc.)
5. Click on the Smokes.exe file and test the system

WHAT GETS INSTALLED:
- All files, databases, and connections will be configured automatically
- Stored procedures will be created and updated
- SQL Server will be configured for mixed authentication mode
- Desktop shortcut will be created for easy access
NEW IN VERSION 1.4.2.0
- No longer have to choose to include today's truck in count - included automatically once receiving is closed

NEW IN VERSION 1.4.0.1:
- Update logic for main screen to show verison number. 
- system ehancments upgrade to version 1.4.0.0
- Added logo and ico files 

NEW IN VERSION 1.4.0.0:
- Bug fix only no other changes 
- Replaces Version 1.3.0.0 not backwards compatible.

NEW IN VERSION 1.3.0.0:
- 10-minute automatic logout for security
- Visual countdown timer in final 60 seconds
- Enhanced over/short screen with color-coded backgrounds
- Improved user interface with better contrast and styling
- Enhanced security features and activity tracking
- Fixed stored procedure installation issues

SYSTEM REQUIREMENTS:
- Windows 10/11 (64-bit)
- SQL Server Express or Full (with ODBC Driver 17 or compatible)
- Administrative privileges for installation
- Network connectivity to SQL Server instances

TROUBLESHOOTING:
- If PowerShell execution is blocked, run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
- If SQL Server connection fails, verify server name and ensure SQL Server is running
- If stored procedure creation fails, it may be normal if StoreSql database doesn't exist yet
- Check the installation log file (C:\Smokes\install.log) for detailed error information
- Ensure Windows and SQL Server authentication are both enabled

COMMON INSTALLATION NOTES:
- StoreSql database warnings are normal if the POS system database isn't set up yet
- The installer will create what it can and skip what's not available
- Core Smokes functionality will work even if StoreSql procedures aren't created initially

SUPPORT:
For technical support or installation issues, contact your system administrator.

Version 1.3.0.0 - Copyright © 2025 1st Stop Inc.