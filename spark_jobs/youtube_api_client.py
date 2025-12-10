"""
YouTube API Client for fetching current trending videos
This script fetches real-time trending videos from YouTube using the official API
"""

import googleapiclient.discovery
import pandas as pd
import time
import os
from datetime import datetime
import json


def get_youtube_client(api_key):
    """Initialize YouTube API client"""
    youtube = googleapiclient.discovery.build(
        "youtube", 
        "v3", 
        developerKey=api_key
    )
    return youtube


def fetch_trending_videos(youtube, region_code="US", max_results=50):
    """Fetch trending videos for a specific region"""
    try:
        request = youtube.videos().list(
            part="snippet,statistics,contentDetails",
            chart="mostPopular",
            regionCode=region_code,
            maxResults=max_results
        )
        
        response = request.execute()
        return response['items']
    except Exception as e:
        print(f"Error fetching trending videos for {region_code}: {str(e)}")
        return []


def process_video_data(videos, region_code):
    """Process raw YouTube API data into structured format"""
    processed_videos = []
    
    for video in videos:
        try:
            # Extract basic information
            video_id = video['id']
            snippet = video['snippet']
            stats = video.get('statistics', {})
            content_details = video.get('contentDetails', {})
            
            # Process data
            title = snippet.get('title', '')
            channel_title = snippet.get('channelTitle', '')
            category_id = snippet.get('categoryId', '')
            published_at = snippet.get('publishedAt', '')
            
            # Statistics (with defaults for missing data)
            views = int(stats.get('viewCount', 0))
            likes = int(stats.get('likeCount', 0)) if stats.get('likeCount') else 0
            dislikes = int(stats.get('dislikeCount', 0)) if stats.get('dislikeCount') else 0
            favorites = int(stats.get('favoriteCount', 0)) if stats.get('favoriteCount') else 0
            comments = int(stats.get('commentCount', 0)) if stats.get('commentCount') else 0
            
            # Content details
            duration = content_details.get('duration', '')
            definition = content_details.get('definition', '')
            caption = content_details.get('caption', 'false')
            
            # Tags (if available)
            tags = '|'.join(snippet.get('tags', [])) if snippet.get('tags') else ''
            
            # Thumbnails
            thumbnails = snippet.get('thumbnails', {})
            thumbnail_url = thumbnails.get('high', {}).get('url', '') if thumbnails.get('high') else ''
            
            # Processed video data
            processed_video = {
                'video_id': video_id,
                'trending_date': datetime.now().strftime('%y.%d.%m'),
                'title': title,
                'channel_title': channel_title,
                'category_id': category_id,
                'publish_time': published_at,
                'tags': tags,
                'views': views,
                'likes': likes,
                'dislikes': dislikes,
                'comment_count': comments,
                'thumbnail_link': thumbnail_url,
                'comments_disabled': comments == 0,
                'ratings_disabled': likes == 0 and dislikes == 0,
                'video_error_or_removed': False,  # We'll assume it's available since it's trending
                'description': snippet.get('description', '')[:500],  # Limit description length
                'country': region_code,
                'duration': duration,
                'definition': definition,
                'caption': caption
            }
            
            processed_videos.append(processed_video)
            
        except Exception as e:
            print(f"Error processing video {video.get('id', 'unknown')}: {str(e)}")
            continue
    
    return processed_videos


def get_supported_regions():
    """Return list of supported region codes"""
    return [
        "US", "IN", "GB", "CA", "AU", "DE", "FR", "JP", "KR", 
        "MX", "RU", "BR", "IT", "NL", "ES", "SE", "CH", "PL"
    ]


def fetch_all_regions_trending(api_key, regions=None, max_results_per_region=50):
    """Fetch trending videos from all supported regions"""
    youtube = get_youtube_client(api_key)
    
    if regions is None:
        regions = get_supported_regions()
    
    all_videos = []
    
    print("=" * 60)
    print("FETCHING CURRENT TRENDING VIDEOS FROM YOUTUBE API")
    print("=" * 60)
    
    for region in regions:
        print(f"Fetching trending videos for {region}...")
        videos = fetch_trending_videos(youtube, region, max_results_per_region)
        
        if videos:
            processed_videos = process_video_data(videos, region)
            all_videos.extend(processed_videos)
            print(f"  ✓ Fetched {len(processed_videos)} videos from {region}")
        else:
            print(f"  ✗ No videos fetched for {region}")
    
    print(f"\nTotal videos fetched: {len(all_videos)}")
    return all_videos


def save_to_csv(videos, filename):
    """Save videos to CSV file"""
    if not videos:
        print("No videos to save")
        return
    
    df = pd.DataFrame(videos)
    df.to_csv(filename, index=False)
    print(f"Saved {len(videos)} videos to {filename}")


def main():
    """Main function to fetch and save current trending videos"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "YouTube Current Trending Videos Fetcher" + " " * 11 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    # Get API key from environment variable or user input
    api_key = os.environ.get('YOUTUBE_API_KEY')
    
    if not api_key:
        print("❌ YOUTUBE_API_KEY environment variable not set!")
        print("Please set your YouTube API key:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project and enable YouTube Data API v3")
        print("3. Create credentials (API Key)")
        print("4. Set environment variable: YOUTUBE_API_KEY=your_api_key")
        print()
        print("For Windows (Command Prompt):")
        print("set YOUTUBE_API_KEY=your_actual_api_key_here")
        print()
        print("For Windows (PowerShell):")
        print("$env:YOUTUBE_API_KEY='your_actual_api_key_here'")
        print()
        print("For Linux/Mac:")
        print("export YOUTUBE_API_KEY=your_actual_api_key_here")
        return
    
    try:
        # Fetch current trending videos
        current_videos = fetch_all_regions_trending(api_key)
        
        if current_videos:
            # Save to file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"current_trending_videos_{timestamp}.csv"
            save_to_csv(current_videos, filename)
            
            # Also save to a fixed name for easy access
            save_to_csv(current_videos, "current_trending_videos.csv")
            
            print("\n" + "=" * 60)
            print("CURRENT TRENDING VIDEOS FETCHED SUCCESSFULLY! ✓")
            print("=" * 60)
            print(f"Files created:")
            print(f"  - {filename}")
            print(f"  - current_trending_videos.csv")
            print()
            print("Next steps:")
            print("1. Move the CSV file to dataset/ folder to include in analysis")
            print("2. Run ETL job to process the new data")
            print("3. Launch dashboard to see current trends")
        else:
            print("\n❌ No videos were fetched. Please check your API key and internet connection.")
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()