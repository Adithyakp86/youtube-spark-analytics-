@echo off
echo ========================================
echo YouTube Trending Video - ETL Pipeline
echo ========================================
echo.

echo Checking Java installation...
java -version
if %errorlevel% neq 0 (
    echo ERROR: Java is not installed or not in PATH
    echo Please install Java 8 or 11 and set JAVA_HOME
    pause
    exit /b 1
)
echo.

echo Starting ETL Job...
echo This will load, clean, and transform the YouTube dataset
echo.

python spark_jobs\etl_job.py

echo.
echo ========================================
echo ETL Job Completed!
echo ========================================
echo.
echo Next steps:
echo 1. Run analytics: run_analytics.bat
echo 2. Launch dashboard: run_dashboard.bat
echo.
pause
