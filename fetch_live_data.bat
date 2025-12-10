@echo off
echo ========================================
echo YouTube Trending Video - Live Data Fetcher
echo ========================================
echo.

echo This will fetch current trending videos from YouTube API
echo and update the database with real-time data.
echo.

echo Checking for YouTube API key...
if "%YOUTUBE_API_KEY%"=="" (
    echo ERROR: YOUTUBE_API_KEY environment variable not set!
    echo.
    echo Please set your YouTube API key:
    echo 1. Go to https://console.cloud.google.com/
    echo 2. Create a project and enable YouTube Data API v3
    echo 3. Create credentials (API Key)
    echo 4. Set environment variable: YOUTUBE_API_KEY=your_api_key
    echo.
    echo For Windows Command Prompt:
    echo   set YOUTUBE_API_KEY=your_actual_api_key_here
    echo.
    echo For Windows PowerShell:
    echo   $env:YOUTUBE_API_KEY="your_actual_api_key_here"
    echo.
    pause
    exit /b 1
)

echo Starting live data collection...
echo.

python spark_jobs\youtube_api_client.py

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Failed to fetch live data!
    echo Please check the error message above.
    pause
    exit /b 1
)

echo.
echo ========================================
echo Live Data Collection Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Run the database setup: python spark_jobs\database_setup.py
echo 2. Launch dashboard to see current trends: run_dashboard.bat
echo.
pause