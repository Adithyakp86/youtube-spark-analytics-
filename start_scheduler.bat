@echo off
echo ========================================
echo YouTube Trending Video - Data Scheduler
echo ========================================
echo.

echo This will start the automated scheduler for fetching
echo current trending videos from YouTube API.
echo.
echo The scheduler will:
echo   - Fetch trending videos every 6 hours
echo   - Fetch at 09:00, 15:00, 21:00 daily
echo   - Perform weekly cleanup on Sundays
echo.
echo Press Ctrl+C to stop the scheduler.
echo.

python spark_jobs\scheduler.py

echo.
echo Scheduler stopped.
pause