@echo off
cd /d "%~dp0"
echo ============================================================================
echo   LifeLink Database Setup (MariaDB 13.1 / MySQL 8.0)
echo ============================================================================
echo.

set "DB_CLI=C:\Program Files\MariaDB 13.1\bin\mariadb.exe"
if not exist "%DB_CLI%" (
    where mysql >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Neither MariaDB 13.1 nor mysql CLI was found.
        echo Please run sql\lifelink_database.sql in MySQL Workbench or HeidiSQL.
        pause
        exit /b 1
    )
    set "DB_CLI=mysql"
)

echo Using client: %DB_CLI%
echo.
echo Importing sql\lifelink_database.sql into localhost:3306 ...
echo (Enter your MariaDB/MySQL root password when prompted.)
echo.

"%DB_CLI%" -h localhost -P 3306 -u root -p < "sql\lifelink_database.sql"
if errorlevel 1 (
    echo.
    echo [ERROR] Database import failed. See the error message above.
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo   SUCCESS! lifelink_db has been created and seeded.
echo ============================================================================
echo.
echo In the LifeLink login window, connect using:
echo   Host:     localhost
echo   Port:     3306
echo   Database: lifelink_db
echo   User:     ll_admin
echo   Password: Admin@1234
echo.
pause
