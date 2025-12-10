# 🔄 Real-Time YouTube Trending Videos Enhancement

This document explains the new features added to make the YouTube Trending Video Analysis project work with **current trending videos** in real-time.

## 🎯 What's New

### 1. **YouTube API Integration**
- Added `youtube_api_client.py` to fetch live trending videos
- Connects to official YouTube Data API v3
- Fetches real-time data from multiple countries
- Calculates engagement scores for current videos

### 2. **Database Storage**
- Added `database_setup.py` to create SQLite database
- Stores both historical and live data
- Enables querying of combined datasets
- Improves data persistence and access

### 3. **Automated Scheduler**
- Added `scheduler.py` for automatic data collection
- Fetches new trending videos regularly
- Runs cleanup tasks weekly
- Can be configured for different intervals

### 4. **Enhanced Dashboard**
- Modified `app.py` to show live trending videos
- Added data source selection (Historical/Live/Combined)
- Shows current trending video list
- Compares historical vs live data metrics

## 🚀 How to Use Real-Time Features

### **Step 1: Get YouTube API Key**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable YouTube Data API v3
4. Create credentials → API Key
5. Set environment variable:
   ```cmd
   # Windows Command Prompt
   set YOUTUBE_API_KEY=your_actual_api_key_here
   
   # Windows PowerShell
   $env:YOUTUBE_API_KEY="your_actual_api_key_here"
   
   # Linux/Mac
   export YOUTUBE_API_KEY=your_actual_api_key_here
   ```

### **Step 2: Fetch Current Data**
**Option A: Manual Fetch**
```cmd
# Double-click fetch_live_data.bat
# OR run from command line:
python spark_jobs\youtube_api_client.py
```

**Option B: Automated Scheduler**
```cmd
# Double-click start_scheduler.bat
# OR run from command line:
python spark_jobs\scheduler.py
```

### **Step 3: Update Database**
```cmd
python spark_jobs\database_setup.py
```

### **Step 4: View Live Data**
```cmd
# Double-click run_dashboard.bat
# OR run from command line:
streamlit run dashboard\app.py
```

In the dashboard, select "Current Trending" or "Combined Data" to see real-time videos.

## 📁 New Files Added

```
spark_jobs/
├── youtube_api_client.py     # Fetches live trending videos
├── database_setup.py         # Database management
├── scheduler.py              # Automated data collection
├── __init__.py               # Package initialization

Root directory:
├── fetch_live_data.bat       # Manual live data fetcher
├── start_scheduler.bat       # Start automated scheduler
├── youtube_trending.db       # SQLite database (created after first run)
├── current_trending_videos.csv # Live data CSV (created after fetch)
```

## 🔄 Data Flow with Real-Time Features

```
┌─────────────────────┐
│   YouTube API       │ ← Real-time data
│   (Current Videos)  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  youtube_api_client │ ← Fetch & Process
│       .py           │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Current Videos     │ ← CSV File
│  (current_trending_ │
│   videos.csv)       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  database_setup.py  │ ← Load to Database
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   youtube_trending  │ ← SQLite Database
│       .db           │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Dashboard         │ ← View Live + Historical
│   (app.py)          │
└─────────────────────┘
```

## 🎛️ Dashboard Features for Live Data

### **Data Source Selection**
- **Historical Data**: Original project data
- **Current Trending**: Real-time YouTube trending videos
- **Combined Data**: Both historical and current data

### **Live Data Views**
- **Currently Trending Videos**: Shows most recently fetched videos
- **Data Source Comparison**: Compares metrics between historical and live data
- **Real-time Statistics**: Updated engagement scores and view counts

## ⚙️ Scheduler Configuration

The scheduler runs automatically with these intervals:
- **Every 6 hours**: Regular updates
- **Daily at 09:00, 15:00, 21:00**: Peak time updates
- **Weekly cleanup**: Sunday at 02:00

To customize scheduling, edit `spark_jobs/scheduler.py`:
```python
# Change these lines to modify schedule
schedule.every(6).hours.do(fetch_current_trending_videos)
schedule.every().day.at("09:00").do(fetch_current_trending_videos)
schedule.every().day.at("15:00").do(fetch_current_trending_videos)
schedule.every().day.at("21:00").do(fetch_current_trending_videos)
```

## 🔧 Technical Details

### **API Rate Limits**
- YouTube API has quotas (typically 10,000 units/day)
- Each trending video request uses 1 unit
- Fetching 50 videos from 10 countries = 10 units per run

### **Database Schema**
```sql
CREATE TABLE trending_videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id TEXT,
    trending_date TEXT,
    title TEXT,
    channel_title TEXT,
    category_id TEXT,
    publish_time TEXT,
    views INTEGER,
    likes INTEGER,
    dislikes INTEGER,
    comment_count INTEGER,
    engagement_score REAL,
    country TEXT,
    data_source TEXT,  -- 'historical' or 'live'
    fetch_timestamp TEXT
);
```

### **Engagement Score Calculation**
```python
engagement_score = (likes + comment_count) / views
```

## 🛡️ Error Handling

The system includes robust error handling:
- **API Connection Errors**: Retry logic and error messages
- **Data Processing Errors**: Skips problematic videos
- **Database Errors**: Graceful fallbacks
- **Missing Data**: Default values and warnings

## 📈 Benefits of Real-Time Features

1. **Current Insights**: See what's trending RIGHT NOW
2. **Trend Comparison**: Compare historical vs current patterns
3. **Automated Updates**: No manual data fetching needed
4. **Scalable Design**: Can handle increased data volume
5. **Flexible Viewing**: Choose data source based on needs

## ⚠️ Important Notes

1. **API Key Required**: Must have valid YouTube API key
2. **Internet Connection**: Required for fetching live data
3. **Rate Limits**: Respect YouTube API quotas
4. **Storage Growth**: Database grows with regular fetching
5. **Privacy**: Only public YouTube data is collected

## 🎯 Use Cases

1. **Content Creators**: See current trending topics
2. **Marketers**: Track real-time campaign performance
3. **Researchers**: Study trending patterns as they happen
4. **Students**: Learn real-time data processing
5. **Analysts**: Compare predictions with actual trends

---

**Your YouTube Trending Video Analysis project now works with current trending videos!** 🚀