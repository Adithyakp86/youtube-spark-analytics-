"""
Database setup for storing YouTube trending videos
This script creates and manages a SQLite database for both historical and live data
"""

import sqlite3
import pandas as pd
import os
from datetime import datetime


def create_database(db_path="youtube_trending.db"):
    """Create SQLite database with tables for YouTube trending videos"""
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create table for trending videos
    create_table_query = """
    CREATE TABLE IF NOT EXISTS trending_videos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        video_id TEXT NOT NULL,
        trending_date TEXT,
        title TEXT,
        channel_title TEXT,
        category_id TEXT,
        publish_time TEXT,
        tags TEXT,
        views INTEGER,
        likes INTEGER,
        dislikes INTEGER,
        comment_count INTEGER,
        thumbnail_link TEXT,
        comments_disabled BOOLEAN,
        ratings_disabled BOOLEAN,
        video_error_or_removed BOOLEAN,
        description TEXT,
        country TEXT,
        duration TEXT,
        definition TEXT,
        caption TEXT,
        engagement_score REAL,
        fetch_timestamp TEXT,
        data_source TEXT  -- 'historical' or 'live'
    );
    """
    
    cursor.execute(create_table_query)
    
    # Create indexes for better query performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_video_id ON trending_videos(video_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_country ON trending_videos(country);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_category ON trending_videos(category_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_trending_date ON trending_videos(trending_date);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_views ON trending_videos(views);")
    
    conn.commit()
    conn.close()
    
    print(f"✓ Database created at: {db_path}")
    return db_path


def load_historical_data_to_db(db_path, csv_directory="dataset"):
    """Load historical CSV data into the database"""
    
    conn = sqlite3.connect(db_path)
    
    # Find all CSV files in the dataset directory
    csv_files = []
    if os.path.exists(csv_directory):
        for file in os.listdir(csv_directory):
            if file.endswith("videos.csv"):
                csv_files.append(os.path.join(csv_directory, file))
    
    print(f"Found {len(csv_files)} historical CSV files")
    
    total_records = 0
    
    for csv_file in csv_files:
        try:
            # Read CSV file
            df = pd.read_csv(csv_file)
            
            # Add missing columns that might not be in historical data
            required_columns = [
                'duration', 'definition', 'caption', 'engagement_score', 
                'fetch_timestamp', 'data_source'
            ]
            
            for col in required_columns:
                if col not in df.columns:
                    df[col] = None
            
            # Set data source
            df['data_source'] = 'historical'
            df['fetch_timestamp'] = datetime.now().isoformat()
            
            # Calculate engagement score if not present
            if 'engagement_score' not in df.columns:
                df['engagement_score'] = (df['likes'] + df['comment_count']) / df['views']
                # Replace inf and NaN values
                df['engagement_score'] = df['engagement_score'].replace([float('inf'), -float('inf')], 0)
                df['engagement_score'] = df['engagement_score'].fillna(0)
            
            # Insert data into database
            df.to_sql('trending_videos', conn, if_exists='append', index=False)
            total_records += len(df)
            print(f"  ✓ Loaded {len(df)} records from {os.path.basename(csv_file)}")
            
        except Exception as e:
            print(f"  ✗ Error loading {csv_file}: {str(e)}")
    
    conn.commit()
    conn.close()
    
    print(f"Total historical records loaded: {total_records}")
    return total_records


def load_live_data_to_db(db_path, csv_file="current_trending_videos.csv"):
    """Load live data from CSV into the database"""
    
    if not os.path.exists(csv_file):
        print(f"Live data file not found: {csv_file}")
        return 0
    
    conn = sqlite3.connect(db_path)
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_file)
        
        # Add missing columns
        required_columns = [
            'engagement_score', 'fetch_timestamp', 'data_source'
        ]
        
        for col in required_columns:
            if col not in df.columns:
                df[col] = None
        
        # Set data source and timestamp
        df['data_source'] = 'live'
        df['fetch_timestamp'] = datetime.now().isoformat()
        
        # Calculate engagement score
        if 'engagement_score' not in df.columns:
            df['engagement_score'] = (df['likes'] + df['comment_count']) / df['views']
            # Replace inf and NaN values
            df['engagement_score'] = df['engagement_score'].replace([float('inf'), -float('inf')], 0)
            df['engagement_score'] = df['engagement_score'].fillna(0)
        
        # Insert data into database
        df.to_sql('trending_videos', conn, if_exists='append', index=False)
        
        print(f"✓ Loaded {len(df)} live records from {csv_file}")
        conn.commit()
        conn.close()
        return len(df)
        
    except Exception as e:
        print(f"✗ Error loading live data: {str(e)}")
        conn.close()
        return 0


def get_database_stats(db_path="youtube_trending.db"):
    """Get statistics about the database"""
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Total records
    cursor.execute("SELECT COUNT(*) FROM trending_videos")
    total_records = cursor.fetchone()[0]
    
    # Historical vs Live records
    cursor.execute("SELECT COUNT(*) FROM trending_videos WHERE data_source = 'historical'")
    historical_records = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM trending_videos WHERE data_source = 'live'")
    live_records = cursor.fetchone()[0]
    
    # Records by country
    cursor.execute("SELECT country, COUNT(*) FROM trending_videos GROUP BY country")
    country_stats = cursor.fetchall()
    
    # Records by category
    cursor.execute("SELECT category_id, COUNT(*) FROM trending_videos GROUP BY category_id ORDER BY COUNT(*) DESC LIMIT 10")
    category_stats = cursor.fetchall()
    
    conn.close()
    
    print("\n" + "=" * 50)
    print("DATABASE STATISTICS")
    print("=" * 50)
    print(f"Total Records: {total_records:,}")
    print(f"Historical Records: {historical_records:,}")
    print(f"Live Records: {live_records:,}")
    print("\nRecords by Country:")
    for country, count in country_stats:
        print(f"  {country}: {count:,}")
    print("\nTop 10 Categories:")
    for category, count in category_stats:
        print(f"  Category {category}: {count:,}")
    
    return {
        'total_records': total_records,
        'historical_records': historical_records,
        'live_records': live_records,
        'country_stats': country_stats,
        'category_stats': category_stats
    }


def query_trending_videos(db_path="youtube_trending.db", limit=100, data_source=None, country=None):
    """Query trending videos from database"""
    
    conn = sqlite3.connect(db_path)
    
    # Build query
    query = "SELECT * FROM trending_videos WHERE 1=1"
    params = []
    
    if data_source:
        query += " AND data_source = ?"
        params.append(data_source)
    
    if country:
        query += " AND country = ?"
        params.append(country)
    
    query += " ORDER BY views DESC LIMIT ?"
    params.append(limit)
    
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    
    return df


def main():
    """Main function to set up database and load data"""
    print("\n")
    print("╔" + "=" * 48 + "╗")
    print("║" + " " * 10 + "YouTube Database Setup" + " " * 18 + "║")
    print("╚" + "=" * 48 + "╝")
    print()
    
    # Create database
    db_path = create_database()
    
    # Load historical data
    print("Loading historical data...")
    load_historical_data_to_db(db_path)
    
    # Load live data (if available)
    print("Loading live data...")
    load_live_data_to_db(db_path)
    
    # Show statistics
    get_database_stats(db_path)
    
    print("\n" + "=" * 50)
    print("DATABASE SETUP COMPLETED SUCCESSFULLY! ✓")
    print("=" * 50)
    print(f"Database location: {db_path}")
    print("You can now query trending videos using the database!")


if __name__ == "__main__":
    main()