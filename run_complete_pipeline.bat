@echo off
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                                                               ║
echo ║     YouTube Trending Video Analysis - Complete Pipeline      ║
echo ║                                                               ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

echo This will run the complete analysis pipeline:
echo   1. ETL Job (data cleaning and transformation)
echo   2. Analytics Job (Spark SQL analytics)
echo   3. Dashboard Launch (interactive visualization)
echo.

pause

echo.
echo ═══════════════════════════════════════════════════════════════
echo STEP 1: Running ETL Pipeline
echo ═══════════════════════════════════════════════════════════════
echo.

python spark_jobs\etl_job.py

if %errorlevel% neq 0 (
    echo.
    echo ERROR: ETL job failed!
    echo Please check the error message above.
    pause
    exit /b 1
)

echo.
echo ═══════════════════════════════════════════════════════════════
echo STEP 2: Running Analytics Job
echo ═══════════════════════════════════════════════════════════════
echo.

python spark_jobs\analysis_job.py

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Analytics job failed!
    echo Please check the error message above.
    pause
    exit /b 1
)

echo.
echo ═══════════════════════════════════════════════════════════════
echo STEP 3: Launching Dashboard
echo ═══════════════════════════════════════════════════════════════
echo.
echo The dashboard will open in your browser at http://localhost:8501
echo Press Ctrl+C in this window to stop the dashboard
echo.

streamlit run dashboard\app.py

echo.
echo Dashboard stopped.
pause
