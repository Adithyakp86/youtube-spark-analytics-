"""
Scheduler for automated YouTube trending video data collection
This script schedules regular fetching of current trending videos
"""

import schedule
import time
import os
import subprocess
import sys
from datetime import datetime
import threading


def fetch_current_trending_videos():
    """Fetch current trending videos using the YouTube API client"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Fetching current trending videos...")
    
    try:
        # Run the YouTube API client script
        result = subprocess.run([
            sys.executable, 
            os.path.join(os.path.dirname(__file__), 'youtube_api_client.py')
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✓ Successfully fetched trending videos")
            # Load the new data into database
            load_new_data_to_db()
        else:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✗ Error fetching videos:")
            print(result.stderr)
            
    except Exception as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✗ Exception in fetch: {str(e)}")


def load_new_data_to_db():
    """Load newly fetched data into the database"""
    try:
        # Run the database setup script to load new data
        result = subprocess.run([
            sys.executable,
            os.path.join(os.path.dirname(__file__), 'database_setup.py')
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✓ Successfully loaded data to database")
        else:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✗ Error loading data to database:")
            print(result.stderr)
            
    except Exception as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✗ Exception in database load: {str(e)}")


def setup_schedules():
    """Set up all scheduled jobs"""
    
    # Schedule to run every 6 hours
    schedule.every(6).hours.do(fetch_current_trending_videos)
    
    # Schedule to run daily at specific times
    schedule.every().day.at("09:00").do(fetch_current_trending_videos)
    schedule.every().day.at("15:00").do(fetch_current_trending_videos)
    schedule.every().day.at("21:00").do(fetch_current_trending_videos)
    
    # Schedule weekly cleanup
    schedule.every().sunday.at("02:00").do(perform_cleanup)
    
    print("Scheduler set up with the following jobs:")
    print("  - Every 6 hours")
    print("  - Daily at 09:00, 15:00, 21:00")
    print("  - Weekly cleanup on Sunday at 02:00")


def perform_cleanup():
    """Perform database cleanup and maintenance"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Performing database cleanup...")
    # This could include removing old records, optimizing database, etc.
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Cleanup completed")


def run_scheduler():
    """Run the scheduler indefinitely"""
    print("=" * 60)
    print("YOUTUBE TRENDING VIDEOS SCHEDULER STARTED")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Scheduler is now running. Press Ctrl+C to stop.")
    print()
    
    setup_schedules()
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\nScheduler stopped by user.")
    except Exception as e:
        print(f"Scheduler error: {str(e)}")


def run_once():
    """Run the data collection once (for testing)"""
    print("=" * 60)
    print("RUNNING YOUTUBE TRENDING DATA COLLECTION ONCE")
    print("=" * 60)
    fetch_current_trending_videos()


def main():
    """Main function"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "YouTube Data Collection Scheduler" + " " * 15 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    # Check if we should run once or start scheduler
    if len(sys.argv) > 1 and sys.argv[1] == "once":
        run_once()
    else:
        print("Usage:")
        print("  python scheduler.py          # Start scheduler")
        print("  python scheduler.py once     # Run data collection once")
        print()
        
        choice = input("Start scheduler? (y/n): ").lower().strip()
        if choice == 'y' or choice == 'yes':
            run_scheduler()
        else:
            print("Exiting...")


if __name__ == "__main__":
    main()