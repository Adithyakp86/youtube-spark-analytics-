@echo off
echo ========================================
echo Sample Data Generator
echo ========================================
echo.
echo This will generate sample YouTube trending data for testing
echo You can use this if you don't have the actual Kaggle dataset
echo.
echo Sample data will be created for:
echo   - United States (2000 videos)
echo   - India (1500 videos)
echo   - Great Britain (1000 videos)
echo   - Canada (800 videos)
echo.
echo Total: ~5300 sample videos
echo.

pause

echo.
echo Generating sample data...
echo.

python spark_jobs\generate_sample_data.py

echo.
echo ========================================
echo Sample Data Generation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Run ETL: run_etl.bat
echo 2. Launch dashboard: run_dashboard.bat
echo.
echo Note: This is sample data for testing only.
echo For real analysis, download the actual Kaggle dataset.
echo.
pause
