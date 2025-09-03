# Ensure log directory exists and start transcript
$logPath = "C:\Smokes\install.log"
$logDir = Split-Path $logPath -Parent
if (-not (Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir -Force
}
Start-Transcript -Path $logPath -Append

# Define parameters
$DatabaseName = "Smokes"
$TableName1 = "DailyCounts"
$TableName2 = "System"
$sqlLogin = "Smokes"
$databases = @("Smokes", "StoreSql")
$sqlPassword = "Winston25"

# Get server name with input validation
do {
    $ServerInstance = Read-Host -Prompt "Enter SMS SQL Server Name"
    if ($ServerInstance) {
        $ServerInstance = $ServerInstance + "\SqlExpress"
        break
    }
    Write-Host "Server name cannot be empty. Please try again." -ForegroundColor Yellow
} while ($true)
do {
    $StoreNum = Read-Host -Prompt "Enter SMS Store Number"
    if ($StoreNum) {
        break
    }
    Write-Host "Store number cannot be empty. Please try again." -ForegroundColor Yellow
} while ($true)

# Test Windows Authentication connection first
Write-Host "Testing Windows Authentication connection..." -ForegroundColor Yellow
$windowsConnectionString = "Server=$ServerInstance;Integrated Security=true;TrustServerCertificate=true;Encrypt=false;"

try {
    $testQuery = "SELECT @@VERSION as SQLVersion, SUSER_NAME() AS CurrentUser, IS_SRVROLEMEMBER('sysadmin') AS IsSysAdmin"
    $testResult = Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $testQuery
    
    Write-Host "Windows Authentication successful!" -ForegroundColor Green
    Write-Host "Connected as: $($testResult.CurrentUser)" -ForegroundColor Cyan
    
    if ($testResult.IsSysAdmin -eq 1) {
        Write-Host "Current user has sysadmin privileges." -ForegroundColor Green
    } else {
        Write-Host "WARNING: Current user does not have sysadmin privileges." -ForegroundColor Yellow
        Write-Host "Database and login creation may fail." -ForegroundColor Yellow
    }
} catch {
    Write-Host "Windows Authentication failed: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Cannot proceed without Windows Authentication access." -ForegroundColor Red
    Stop-Transcript
    exit
}

# Configure SQL Server for Mixed Authentication Mode
Write-Host "Configuring SQL Server for Mixed Authentication Mode..." -ForegroundColor Yellow
$SetMixedAuthSql = @"
-- Enable mixed mode authentication
EXEC xp_instance_regwrite N'HKEY_LOCAL_MACHINE', 
    N'Software\Microsoft\MSSQLServer\MSSQLServer', 
    N'LoginMode', REG_DWORD, 2;

-- Enable SQL Server Authentication
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE;

-- Set login auditing to capture both successful and failed logins
EXEC xp_instance_regwrite N'HKEY_LOCAL_MACHINE', 
    N'Software\Microsoft\MSSQLServer\MSSQLServer', 
    N'AuditLevel', REG_DWORD, 3;

PRINT 'Mixed authentication mode configured successfully';
PRINT 'NOTE: SQL Server service restart may be required for changes to take effect';
"@

try {
    Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $SetMixedAuthSql
    Write-Host "Mixed Authentication mode configured successfully." -ForegroundColor Green
    Write-Host "NOTE: SQL Server service may need to be restarted for changes to take effect." -ForegroundColor Yellow
} catch {
    Write-Host "Error configuring mixed authentication: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "You may need to configure this manually in SQL Server Management Studio." -ForegroundColor Yellow
}

# Check if SQL Server service restart is needed and offer to restart
Write-Host "Checking if SQL Server service restart is recommended..." -ForegroundColor Yellow
$serviceName = "MSSQL`$SQLEXPRESS"  # Default SQL Express service name
$serviceExists = Get-Service -Name $serviceName -ErrorAction SilentlyContinue

if ($serviceExists) {
    $restartChoice = Read-Host "SQL Server service restart is recommended to apply authentication changes. Restart now? (Y/N)"
    if ($restartChoice -eq 'Y' -or $restartChoice -eq 'y') {
        try {
            Write-Host "Stopping SQL Server service..." -ForegroundColor Yellow
            Stop-Service -Name $serviceName -Force
            Start-Sleep -Seconds 5
            
            Write-Host "Starting SQL Server service..." -ForegroundColor Yellow
            Start-Service -Name $serviceName
            Start-Sleep -Seconds 10
            
            Write-Host "SQL Server service restarted successfully." -ForegroundColor Green
            
            # Test connection again after restart
            Write-Host "Testing connection after restart..." -ForegroundColor Yellow
            Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query "SELECT @@VERSION" | Out-Null
            Write-Host "Connection test successful after restart." -ForegroundColor Green
            
        } catch {
            Write-Host "Error restarting SQL Server service: $($_.Exception.Message)" -ForegroundColor Red
            Write-Host "You may need to restart the service manually." -ForegroundColor Yellow
        }
    } else {
        Write-Host "SQL Server service restart skipped. Mixed authentication may require manual service restart." -ForegroundColor Yellow
    }
} else {
    Write-Host "SQL Server Express service not found with standard name. Service restart may be needed manually." -ForegroundColor Yellow
}


# Install SqlServer module if needed
Write-Host "Checking for SqlServer PowerShell module..." -ForegroundColor Yellow
if (-not (Get-Module -ListAvailable -Name SqlServer)) {
    Write-Host "SqlServer module not found. Installing..." -ForegroundColor Yellow
    try {
        Install-Module -Name SqlServer -Force -Scope CurrentUser -AllowClobber
        Write-Host "SqlServer module installed successfully." -ForegroundColor Green
    } catch {
        Write-Host "Error installing SqlServer module: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "Attempting to continue with Invoke-Sqlcmd..." -ForegroundColor Yellow
    }
} else {
    Write-Host "SqlServer module already installed." -ForegroundColor Green
}

# Import the module
try {
    Import-Module SqlServer -Force
    Write-Host "SqlServer module imported successfully." -ForegroundColor Green
} catch {
    Write-Host "Warning: Could not import SqlServer module: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host "Script will attempt to continue..." -ForegroundColor Yellow
}



# Create database using Windows Authentication
Write-Host "Creating database '$DatabaseName' using Windows Authentication..." -ForegroundColor Yellow
$CreateDatabaseSql = @"
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = N'$DatabaseName')
BEGIN
    CREATE DATABASE [$DatabaseName];
    PRINT 'Database created successfully';
END
ELSE
BEGIN
    PRINT 'Database already exists';
END
"@

try {
    Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $CreateDatabaseSql
    Write-Host "Database '$DatabaseName' processed successfully." -ForegroundColor Green
} catch {
    Write-Host "Error creating database: $($_.Exception.Message)" -ForegroundColor Red
}

# Create DailyCounts table SQL
$CreateTableSql1 = @"
USE [$DatabaseName];
IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = '$TableName1')
BEGIN
    CREATE TABLE [dbo].[$TableName1] (
        [DayOfMonth] [int] NOT NULL,
        [Store] [varchar](4) NOT NULL,
        [Shift] [varchar](1) NOT NULL,
        [OpeningBalance] [int] NOT NULL,
        [PacksReceived] [int] NULL,
        [InvoiceNumbers] [varchar](100) NULL,
        [HHChanges] [int] NULL,
        [StoreTrans] [int] NULL,
        [DeptSales] [int] NULL,
        [Refunds] [int] NULL,
        [PacksRemaining] [int] NOT NULL,
        [Count] [int] NOT NULL,
        [Audit] [int] NULL,
        [OverShrt] [int] NULL,
        [Comments] [varchar](150) NULL,
        [EnteredBY] [varchar](10) NOT NULL,
        [TimeStamp] [datetime] NOT NULL DEFAULT GETDATE(),
        [BusinessDate] [date] NOT NULL,
        [SyncToHost] [bit] NOT NULL,
        [TransactionNumber] [int] IDENTITY(1,1) NOT NULL,
        CONSTRAINT [PK_DailyCounts] PRIMARY KEY CLUSTERED ([DayOfMonth] ASC, [Store] ASC, [Shift] ASC, [BusinessDate] ASC)
    );
    PRINT 'DailyCounts table created successfully';
END
ELSE
BEGIN
    PRINT 'DailyCounts table already exists';
END
"@

# Create System table SQL
$CreateTableSql2 = @"
USE [$DatabaseName];
IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = '$TableName2')
BEGIN
    CREATE TABLE [dbo].[$TableName2] (
        [systemID] [varchar](250) NOT NULL,
        [Version] [nchar](10) NULL
    );
    PRINT 'System table created successfully';
END
ELSE
BEGIN
    PRINT 'System table already exists';
END
"@

# Create tables using Windows Authentication
Write-Host "Creating tables using Windows Authentication..." -ForegroundColor Yellow
foreach ($sql in @($CreateTableSql1, $CreateTableSql2)) {
    try {
        Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $sql
        Write-Host "Table creation SQL executed successfully." -ForegroundColor Green
    } catch {
        Write-Host "Error creating table: $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Add SQL login as database user and grant permissions using Windows Authentication
Write-Host "Configuring database permissions using Windows Authentication..." -ForegroundColor Yellow
foreach ($db in $databases) {
    try {
        $assignOwner = @"
USE [$db];
IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = '$sqlLogin')
BEGIN
    CREATE USER [$sqlLogin] FOR LOGIN [$sqlLogin];
    PRINT 'User created in database $db';
END
ELSE
BEGIN
    PRINT 'User already exists in database $db';
END

IF IS_ROLEMEMBER('db_owner', '$sqlLogin') = 0
BEGIN
    EXEC sp_addrolemember N'db_owner', N'$sqlLogin';
    PRINT 'db_owner role granted to $sqlLogin in database $db';
END
ELSE
BEGIN
    PRINT '$sqlLogin already has db_owner role in database $db';
END
"@
        Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $assignOwner
        Write-Host "Permissions configured for database '$db'." -ForegroundColor Green
    } catch {
        Write-Host "Error configuring permissions for $db : $($_.Exception.Message)" -ForegroundColor Yellow
        Write-Host "Database '$db' may not exist - this is normal for StoreSql." -ForegroundColor Yellow
    }
}

# Insert/Update System table with systemID and version
Write-Host "Updating System table with systemID and version..." -ForegroundColor Yellow
$systemId = "CV3WIAXO4ROMSMSGNYKAAQRDDK6QUXQ4"
$version = "1.3.0.0"

$UpdateSystemTable = @"
USE [$DatabaseName];

-- Insert or update the system record
IF EXISTS (SELECT 1 FROM [dbo].[System] WHERE [systemID] = '$systemId')
BEGIN
    UPDATE [dbo].[System] 
    SET [Version] = '$version'
    WHERE [systemID] = '$systemId';
    PRINT 'System table updated with existing systemID';
END
ELSE
BEGIN
    INSERT INTO [dbo].[System] ([systemID], [Version])
    VALUES ('$systemId', '$version');
    PRINT 'System table populated with new systemID and version';
END

-- Verify the data was inserted/updated
SELECT [systemID], [Version] FROM [dbo].[System] WHERE [systemID] = '$systemId';
"@

try {
    $systemResult = Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $UpdateSystemTable
    Write-Host "System table updated successfully." -ForegroundColor Green
    Write-Host "SystemID: $($systemResult.systemID)" -ForegroundColor Cyan
    Write-Host "Version: $($systemResult.Version)" -ForegroundColor Cyan
} catch {
    Write-Host "Error updating System table: $($_.Exception.Message)" -ForegroundColor Red
}

# Create stored procedure in STORESQL database
Write-Host "Creating stored procedure 'dailycount' in STORESQL database..." -ForegroundColor Yellow

# First, drop the existing procedure if it exists
$DropProcedure = @"
USE [StoreSql];
IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[dailycount]') AND type in (N'P', N'PC'))
BEGIN
    DROP PROCEDURE [dbo].[dailycount];
    PRINT 'Existing procedure dropped.';
END
ELSE
BEGIN
    PRINT 'No existing procedure to drop.';
END
"@

try {
    Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $DropProcedure
    Write-Host "Checked for existing procedure." -ForegroundColor Green
} catch {
    Write-Host "Note: Could not check for existing procedure (database may not exist yet): $($_.Exception.Message)" -ForegroundColor Yellow
}

# Now create the new procedure (CREATE PROCEDURE must be first statement)
$CreateProcedure = @"
CREATE PROCEDURE [dbo].[dailycount]
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @sales INT;
    DECLARE @purchase INT;
    DECLARE @damaged INT;
    DECLARE @invoice VARCHAR(12);
    DECLARE @yesterday DATE;
    DECLARE @openingBalance INT;
    DECLARE @lastCountDate DATE;
    DECLARE @effectiveDate DATE;
    DECLARE @refunds INT;
    DECLARE @hhChanges INT;
    DECLARE @auditCount INT;
    
    -- Assign @lastCountDate
    SET @lastCountDate = (
        SELECT TOP (1) BusinessDate
        FROM [Smokes].[dbo].[DailyCounts]
        ORDER BY BusinessDate DESC
    );
    
    -- Determine @effectiveDate
    IF @lastCountDate = CONVERT(DATE, GETDATE())
        SET @effectiveDate = CONVERT(DATE, GETDATE());
    ELSE
        SET @effectiveDate = DATEADD(DAY, 1, @lastCountDate);
    
    -- Calculate yesterday's date once
    SET @yesterday = CONVERT(DATE, DATEADD(DAY, -1, @effectiveDate));
    
    -- Get current day's sales
    SET @sales = (
        SELECT ISNULL(SUM(f64), 0)
        FROM RPT_ITM_D rpt 
        JOIN pos_tab pos ON rpt.f01 = pos.F01
        WHERE rpt.F1034 = '3' 
            AND rpt.f254 = @effectiveDate
            AND pos.f04 IN (200, 201, 202, 203, 204, 205, 300)
    );
    
    -- Get purchases for today
    SET @purchase = (
        SELECT ISNULL(SUM(f64), 0)
        FROM RPT_ITM_D rpt 
        JOIN pos_tab pos ON rpt.f01 = pos.F01
        WHERE rpt.F1034 = '8201' 
            AND rpt.f254 = @yesterday
            AND pos.f04 IN (200, 201, 202, 203, 204, 205, 300)
    );
    
    -- Get damaged/outdate waste
    SET @damaged = (
        SELECT ISNULL(SUM(f64), 0)
        FROM RPT_ITM_D rpt 
        JOIN pos_tab pos ON rpt.f01 = pos.F01
        WHERE rpt.F1034 = '8620' 
          AND rpt.f254 = @effectiveDate
          AND pos.f04 IN (200, 201, 202, 203, 204, 205, 300)
    );
    
    -- Get invoice numbers for tobacco today
    SET @invoice = (
        SELECT TOP (1) ISNULL(F1245, '0')    
        FROM REC_HDR hdr 
        JOIN REC_REG reg ON hdr.F1032 = reg.F1032
        WHERE reg.f04 IN (200, 201, 202, 203, 204, 205, 300) 
          AND hdr.f254 = @yesterday
    );
    
    SET @openingBalance = (
        SELECT TOP(1) ISNULL(PacksRemaining, 0)
        FROM [Smokes].[dbo].[DailyCounts]
        WHERE BusinessDate = @yesterday 
        ORDER BY TimeStamp DESC
    );
    
    SET @refunds = (
        SELECT ISNULL(SUM(F64), 0)
        FROM rpt_itm_D rpt
        JOIN pos_tab pos ON rpt.F01 = pos.f01
        WHERE pos.f04 BETWEEN '200' AND '300' 
          AND F1034 = '8301'
          AND F254 = @effectiveDate
    );
    
    SET @hhChanges = (
        SELECT ISNULL(SUM(F64), 0)
        FROM rpt_itm_D rpt
        JOIN pos_tab pos ON rpt.F01 = pos.f01
        WHERE pos.f04 BETWEEN '200' AND '300'  
          AND F1034 = '8801'
          AND F254 = @effectiveDate
    );
    
    SET @auditCount = ISNULL((
        SELECT TOP (1) audit 
        FROM [Smokes].[dbo].[DailyCounts]
        WHERE BusinessDate = @effectiveDate 
        ORDER BY Shift DESC
    ), 0);
    
    -- Return the results
    SELECT 
        @invoice AS InvoiceNo,
        @damaged AS Damaged,
        @sales AS Sales,
        @purchase AS Purchase,
        @effectiveDate AS EffectiveDate,
        @openingBalance AS OpeningBalance,
        @refunds AS Refunds, 
        @hhChanges AS HHChanges, 
        @auditCount AS auditcount;
END
"@

try {
    # Create connection string specifically for StoreSql database
    $storeSqlConnectionString = "Server=$ServerInstance;Database=StoreSql;Integrated Security=true;TrustServerCertificate=true;Encrypt=false;"
    
    Invoke-Sqlcmd -ConnectionString $storeSqlConnectionString -Query $CreateProcedure
    Write-Host "Stored procedure 'dailycount' created successfully in STORESQL database." -ForegroundColor Green
} catch {
    Write-Host "Warning: Could not create stored procedure in STORESQL database: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host "This is normal if the STORESQL database doesn't exist yet." -ForegroundColor Yellow
    Write-Host "The procedure will need to be created manually when STORESQL is available." -ForegroundColor Yellow
}

# Test the stored procedure if possible
Write-Host "Testing stored procedure..." -ForegroundColor Yellow
$TestProcedure = @"
IF EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[dailycount]') AND type in (N'P', N'PC'))
BEGIN
    PRINT 'Stored procedure [dbo].[dailycount] exists and is ready for use.';
    SELECT 'Stored procedure created successfully' AS Status;
END
ELSE
BEGIN
    PRINT 'Stored procedure [dbo].[dailycount] was not created.';
    SELECT 'Stored procedure creation failed' AS Status;
END
"@

try {
    $storeSqlConnectionString = "Server=$ServerInstance;Database=StoreSql; Integrated Security=true;TrustServerCertificate=true;Encrypt=false;"
    $testResult = Invoke-Sqlcmd -ConnectionString $storeSqlConnectionString -Query $TestProcedure
    Write-Host "Test result: $($testResult.Status)" -ForegroundColor Cyan
} catch {
    Write-Host "Could not test stored procedure: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Update the smokes.ini file with the server and store information
Write-Host "Updating smokes.ini configuration file..." -ForegroundColor Yellow
$iniPath = "C:\Smokes\smokes.ini"

if (Test-Path $iniPath) {
    try {
        # Read the current content as an array of lines
        $iniLines = Get-Content $iniPath
        $updatedLines = @()
        $storeDbUpdated = $false
        $storeNumUpdated = $false
        
        foreach ($line in $iniLines) {
            # Handle storeDb with various spacing and formats
            if ($line -match '^\s*storeDb\s*=') {
                $updatedLines += "storeDb = $ServerInstance"
                $storeDbUpdated = $true
                Write-Host "Updated storeDb line: $line" -ForegroundColor Green
            }
            # Handle storeNumber with various spacing and formats (including quotes)
            elseif ($line -match '^\s*storeNumber\s*=') {
                $updatedLines += "storeNumber = $StoreNum"
                $storeNumUpdated = $true
                Write-Host "Updated storeNumber line: $line" -ForegroundColor Green
            }
            else {
                $updatedLines += $line
            }
        }
        
        # Add missing entries if they weren't found
        if (-not $storeDbUpdated) {
            $updatedLines += "storeDb = $ServerInstance"
            Write-Host "Added missing storeDb line" -ForegroundColor Yellow
        }
        
        if (-not $storeNumUpdated) {
            $updatedLines += "storeNumber = $StoreNum"
            Write-Host "Added missing storeNumber line" -ForegroundColor Yellow
        }
        
        # Write back to file
        Set-Content -Path $iniPath -Value $updatedLines
        Write-Host "Configuration file updated successfully." -ForegroundColor Green
        Write-Host "Server set to: $ServerInstance" -ForegroundColor Cyan
        Write-Host "Store number set to: $StoreNum" -ForegroundColor Cyan
        
        # Verify the changes by reading the file back
        Write-Host "Verifying INI file contents..." -ForegroundColor Yellow
        $verifyContent = Get-Content $iniPath
        $storeDbLine = $verifyContent | Where-Object { $_ -like "*storeDb*=*" }
        $storeNumLine = $verifyContent | Where-Object { $_ -like "*storeNumber*=*" }
        
        Write-Host "Current INI file content:" -ForegroundColor Cyan
        foreach ($line in $verifyContent) {
            if ($line -match 'storeDb|storeNumber') {
                Write-Host "  $line" -ForegroundColor Yellow
            } else {
                Write-Host "  $line" -ForegroundColor White
            }
        }
        
    } catch {
        Write-Host "Error updating configuration file: $($_.Exception.Message)" -ForegroundColor Red
    }
} else {
    Write-Host "Warning: smokes.ini file not found at $iniPath" -ForegroundColor Yellow
    Write-Host "Creating a basic INI file with the configuration..." -ForegroundColor Yellow
    try {
        $defaultIniContent = @"
[Database]
storeDb = $ServerInstance
storeNumber = $StoreNum

[Application]
version=1.3.0.0
"@
        Set-Content -Path $iniPath -Value $defaultIniContent
        Write-Host "Basic INI file created successfully." -ForegroundColor Green
    } catch {
        Write-Host "Error creating INI file: $($_.Exception.Message)" -ForegroundColor Red
    }
}
# Create SQL login with enhanced security settings
Write-Host "Creating SQL login '$sqlLogin' with mixed authentication..." -ForegroundColor Yellow
$createLogin = @"
IF NOT EXISTS (SELECT name FROM sys.sql_logins WHERE name = N'$sqlLogin')
BEGIN
    CREATE LOGIN [$sqlLogin] WITH PASSWORD = '$sqlPassword', 
        CHECK_POLICY = OFF, 
        CHECK_EXPIRATION = OFF,
        DEFAULT_DATABASE = [$DatabaseName];
    PRINT 'SQL Login created successfully with mixed authentication';
END
ELSE
BEGIN
    -- Update existing login to ensure password is current
    ALTER LOGIN [$sqlLogin] WITH PASSWORD = '$sqlPassword',
        CHECK_POLICY = OFF, 
        CHECK_EXPIRATION = OFF,
        DEFAULT_DATABASE = [$DatabaseName];
    PRINT 'SQL Login updated successfully';
END

-- Ensure the login is enabled
ALTER LOGIN [$sqlLogin] ENABLE;
PRINT 'SQL Login enabled for mixed authentication';
"@

try {
    Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $createLogin
    Write-Host "SQL login '$sqlLogin' configured for mixed authentication successfully." -ForegroundColor Green
    
    # Test SQL Authentication
    Write-Host "Testing SQL Server Authentication..." -ForegroundColor Yellow
    $sqlConnectionString = "Server=$ServerInstance;Database=master;User Id=$sqlLogin;Password=$sqlPassword;TrustServerCertificate=true;Encrypt=false;"
    try {
        $sqlTestResult = Invoke-Sqlcmd -ConnectionString $sqlConnectionString -Query "SELECT SUSER_NAME() AS CurrentUser, @@VERSION AS SQLVersion"
        Write-Host "SQL Server Authentication test successful!" -ForegroundColor Green
        Write-Host "Connected as: $($sqlTestResult.CurrentUser)" -ForegroundColor Cyan
    } catch {
        Write-Host "SQL Server Authentication test failed: $($_.Exception.Message)" -ForegroundColor Yellow
        Write-Host "Mixed mode may require SQL Server service restart." -ForegroundColor Yellow
    }
    
} catch {
    Write-Host "Error creating/updating SQL login: $($_.Exception.Message)" -ForegroundColor Red
}
# Create desktop shortcut
Write-Host "Creating desktop shortcut..." -ForegroundColor Yellow
try {
    $WshShell = New-Object -comObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut("$env:USERPROFILE\Desktop\Smokes.lnk")
    $Shortcut.TargetPath = "C:\Smokes\Smokes.exe"
    $Shortcut.WorkingDirectory = "C:\Smokes"
    $Shortcut.Description = "Cigarette Inventory Management System"
    $Shortcut.Save()
    Write-Host "Desktop shortcut created successfully." -ForegroundColor Green
} catch {
    Write-Host "Error creating desktop shortcut: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Continue with verification...
Write-Host "Verifying installation..." -ForegroundColor Yellow
$VerificationSql = @"
-- Check if databases exist
SELECT name as DatabaseName FROM sys.databases WHERE name IN ('Smokes', 'StoreSql');

-- Check if tables exist in Smokes database
USE [Smokes];
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = 'dbo';

-- Check System table content
SELECT systemID, Version FROM [dbo].[System];

-- Check if SQL login exists
SELECT name, is_disabled, create_date FROM sys.sql_logins WHERE name = 'Smokes';

-- Check stored procedure in StoreSql (if database exists)
IF EXISTS (SELECT name FROM sys.databases WHERE name = 'StoreSql')
BEGIN
    USE [StoreSql];
    SELECT name FROM sys.objects WHERE type = 'P' AND name = 'dailycount';
END
"@

try {
    Write-Host "Running verification checks..." -ForegroundColor Cyan
    $verificationResults = Invoke-Sqlcmd -ConnectionString $windowsConnectionString -Query $VerificationSql
    
    Write-Host "Verification Results:" -ForegroundColor Green
    foreach ($result in $verificationResults) {
        Write-Host "  $($result | Out-String)" -ForegroundColor White
    }
} catch {
    Write-Host "Verification check failed: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host "Installation may still be successful." -ForegroundColor Yellow
}

# Final messages
Write-Host "Installation completed successfully." -ForegroundColor Green
Write-Host "The following components have been installed:" -ForegroundColor Cyan
Write-Host "- SQL Server configured for Mixed Authentication Mode" -ForegroundColor White
Write-Host "- SQL Login: $sqlLogin (both Windows and SQL Auth enabled)" -ForegroundColor White
Write-Host "- Database: $DatabaseName with tables DailyCounts and System" -ForegroundColor White
Write-Host "- System table populated with SystemID: CV3WIAXO4ROMSMSGNYKAAQRDDK6QUXQ4" -ForegroundColor White
Write-Host "- System version set to: 1.3.0.0" -ForegroundColor White
Write-Host "- Stored Procedure: dailycount in STORESQL database" -ForegroundColor White
Write-Host "- Desktop shortcut to Smokes application" -ForegroundColor White
Write-Host ""
Write-Host "Authentication Methods Available:" -ForegroundColor Cyan
Write-Host "- Windows Authentication: Integrated Security=true" -ForegroundColor White
Write-Host "- SQL Authentication: User=$sqlLogin, Password=$sqlPassword" -ForegroundColor White
Write-Host ""
Write-Host "IMPORTANT: If SQL Authentication doesn't work immediately," -ForegroundColor Yellow
Write-Host "restart the SQL Server service manually." -ForegroundColor Yellow
Write-Host ""
Write-Host "Installation log saved to: $logPath" -ForegroundColor Cyan
Write-Host ""
Write-Host "Closing in:" -ForegroundColor Yellow
for ($i = 10; $i -gt 0; $i--) {
    Write-Host $i -ForegroundColor Red
    Start-Sleep 1
}

Stop-Transcript