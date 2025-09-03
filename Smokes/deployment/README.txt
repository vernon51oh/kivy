Smokes Application - Deployment Package
========================================

Installation & Requirements:
-----------------------------
- Windows 10/11 (64-bit)
- Microsoft SQL Server ODBC Driver (any of the following):
  * ODBC Driver 17 for SQL Server (recommended)
  * ODBC Driver 13 for SQL Server
  * ODBC Driver 11 for SQL Server

Files Included:
---------------
- Smokes.exe          - Main application executable
- smokes.ini          - Configuration file (contains database connection settings)
- _internal/           - Application dependencies (DO NOT MODIFY)
- run_debug.bat        - Diagnostic tool for troubleshooting
- README.txt           - This file

Setup Instructions:
-------------------
1. Copy the entire deployment folder to the target PC
2. Ensure Microsoft SQL Server ODBC Driver is installed
3. Edit smokes.ini to configure your database connection:
   - server_name: Your SQL Server instance
   - database_name: Your database name
   - Additional settings as needed

Running the Application:
------------------------
- Double-click Smokes.exe to start the application
- The application runs without a console window
- If you encounter issues, run run_debug.bat for diagnostic information

Troubleshooting:
----------------
If the application won't start on other PCs:

1. First, run run_debug.bat to identify missing components
2. Check that ODBC drivers are installed:
   - Download from Microsoft's official website
   - Install "Microsoft ODBC Driver for SQL Server"
3. Verify all files in the deployment folder are present
4. Check Windows Event Viewer for detailed error messages
5. Ensure the target PC has the same architecture (64-bit)

Database Connection:
--------------------
The application will automatically try multiple ODBC driver versions:
- ODBC Driver 17 for SQL Server (preferred)
- ODBC Driver 13 for SQL Server
- ODBC Driver 11 for SQL Server
- SQL Server (fallback)

Make sure your smokes.ini file contains the correct:
- Server name/IP address
- Database name
- Authentication settings

Support:
--------
If you continue to have issues, check the diagnostic output from run_debug.bat
and verify that all required components are installed on the target system.
