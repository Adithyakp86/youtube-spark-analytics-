@echo off
echo ========================================
echo YouTube Trending Video - Analytics
echo ========================================
echo.

echo Starting Analytics Job...
echo This will perform Spark SQL analytics on the cleaned data
echo.

python spark_jobs\analysis_job.py

echo.
echo ========================================
echo Analytics Job Completed!
echo ========================================
echo.
echo Results saved to: analysis_results\
echo.
echo Next step:
echo Launch dashboard: run_dashboard.bat
echo.
pause
