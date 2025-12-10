"""
Generate Sample YouTube Trending Data for Testing
Run this if you want to test the project without downloading the full Kaggle dataset
"""

import csv
import random
import os
from datetime import datetime, timedelta


def generate_sample_data(num_videos=1000, country_code="US"):
    """Generate sample YouTube trending data"""
    
    # Sample data for realistic content
    categories = {
        1: "Film & Animation",
        10: "Music",
        15: "Pets & Animals",
        17: "Sports",
        20: "Gaming",
        22: "People & Blogs",
        23: "Comedy",
        24: "Entertainment",
        25: "News & Politics",
        26: "Howto & Style",
        28: "Science & Technology"
    }
    
    channels = [
        "TechReviews", "GamingPro", "MusicVEVO", "ComedyCentral", 
        "SportHighlights", "DIYChannel", "NewsNetwork", "FoodMasters",
        "TravelVlogs", "FitnessGuru", "MovieTrailers", "AnimalPlanet",
        "ScienceExplained", "DailyVlogs", "TutorialHub"
    ]
    
    video_titles = [
        "Amazing {} Compilation",
        "Top 10 {} Moments",
        "How to {} Like a Pro",
        "{} Tutorial for Beginners",
        "Best {} of 2024",
        "{} Gone Wrong",
        "Ultimate {} Guide",
        "{} You Won't Believe",
        "Incredible {} Caught on Camera",
        "{} Tips and Tricks"
    ]
    
    topics = [
        "Gaming", "Cooking", "Travel", "Technology", "Sports",
        "Music", "Comedy", "Science", "Fitness", "Fashion",
        "DIY", "Photography", "Dance", "Art", "Animals"
    ]
    
    # Generate data
    data = []
    base_date = datetime(2024, 1, 1)
    
    for i in range(num_videos):
        # Generate random video attributes
        video_id = f"VID{random.randint(100000, 999999)}"
        
        # Random trending date
        days_offset = random.randint(0, 365)
        trending_date = base_date + timedelta(days=days_offset)
        trending_date_str = trending_date.strftime("%y.%d.%m")
        
        # Random publish time (some days before trending)
        publish_offset = random.randint(1, 30)
        publish_time = trending_date - timedelta(days=publish_offset)
        publish_time_str = publish_time.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        
        # Random category and channel
        category_id = random.choice(list(categories.keys()))
        channel_title = random.choice(channels)
        
        # Random topic for title
        topic = random.choice(topics)
        title = random.choice(video_titles).format(topic)
        
        # Random tags
        tags = f"{topic}|trending|{category_id}|viral"
        
        # Random metrics with some correlation
        views = random.randint(10000, 50000000)
        like_rate = random.uniform(0.02, 0.08)  # 2-8% like rate
        likes = int(views * like_rate)
        
        dislike_rate = random.uniform(0.001, 0.01)  # 0.1-1% dislike rate
        dislikes = int(views * dislike_rate)
        
        comment_rate = random.uniform(0.001, 0.005)  # 0.1-0.5% comment rate
        comment_count = int(views * comment_rate)
        
        # Thumbnail link
        thumbnail_link = f"https://i.ytimg.com/vi/{video_id}/default.jpg"
        
        # Random boolean flags
        comments_disabled = random.choice([True, False, False, False])  # 25% disabled
        ratings_disabled = random.choice([True, False, False, False, False])  # 20% disabled
        video_error_or_removed = False  # Mostly false
        
        # Description
        description = f"This is a {topic} video from {channel_title}. " \
                     f"Check out our latest content about {topic}!"
        
        # Create row
        row = [
            video_id,
            trending_date_str,
            title,
            channel_title,
            category_id,
            publish_time_str,
            tags,
            views,
            likes,
            dislikes,
            comment_count,
            thumbnail_link,
            comments_disabled,
            ratings_disabled,
            video_error_or_removed,
            description
        ]
        
        data.append(row)
    
    return data


def save_to_csv(data, filename):
    """Save data to CSV file"""
    headers = [
        "video_id", "trending_date", "title", "channel_title", "category_id",
        "publish_time", "tags", "views", "likes", "dislikes", "comment_count",
        "thumbnail_link", "comments_disabled", "ratings_disabled",
        "video_error_or_removed", "description"
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data)
    
    print(f"✓ Generated {len(data)} sample videos in {filename}")


def main():
    """Generate sample data for multiple countries"""
    print("=" * 60)
    print("Sample Data Generator for YouTube Trending Analysis")
    print("=" * 60)
    print()
    
    # Get dataset folder path
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_path = os.path.join(base_path, "dataset")
    
    # Create dataset folder if it doesn't exist
    os.makedirs(dataset_path, exist_ok=True)
    
    # Generate data for multiple countries
    countries = [
        ("US", 2000),
        ("IN", 1500),
        ("GB", 1000),
        ("CA", 800)
    ]
    
    print("Generating sample data for testing...")
    print()
    
    for country, num_videos in countries:
        filename = os.path.join(dataset_path, f"{country}videos.csv")
        data = generate_sample_data(num_videos, country)
        save_to_csv(data, filename)
    
    print()
    print("=" * 60)
    print("Sample Data Generation Complete!")
    print("=" * 60)
    print()
    print(f"Generated files in: {dataset_path}")
    print()
    print("Next steps:")
    print("1. Run ETL job: python spark_jobs/etl_job.py")
    print("2. Launch dashboard: streamlit run dashboard/app.py")
    print()
    print("Note: This is sample data for testing only.")
    print("For real analysis, download the actual Kaggle dataset.")
    print()


if __name__ == "__main__":
    main()
