"""
YouTube Trending Video Analysis Job using Spark SQL
Performs comprehensive analytics on cleaned trending video data
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum, avg, desc, when
import os


def create_spark_session():
    """Create and return a Spark session"""
    import os
    os.environ['PYSPARK_PYTHON'] = 'python'
    os.environ['PYSPARK_DRIVER_PYTHON'] = 'python'
    
    spark = SparkSession.builder \
        .appName("YouTube Trending Analysis") \
        .config("spark.driver.memory", "2g") \
        .config("spark.executor.memory", "2g") \
        .config("spark.driver.extraJavaOptions", "-Djava.security.manager=allow") \
        .config("spark.executor.extraJavaOptions", "-Djava.security.manager=allow") \
        .master("local[*]") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def load_cleaned_data(spark, data_path):
    """Load cleaned data from CSV"""
    print("=" * 70)
    print("Loading Cleaned Data")
    print("=" * 70)
    
    import os
    data_file = os.path.join(data_path, "cleaned_youtube_data.csv")
    df = spark.read.csv(data_file, header=True, inferSchema=True)
    
    # Register as temporary SQL table
    df.createOrReplaceTempView("youtube_trending")
    
    print(f"✓ Loaded {df.count()} records")
    print(f"✓ Registered as SQL table: youtube_trending")
    print()
    
    return df


def analyze_trending_categories(spark):
    """Find most trending categories"""
    print("=" * 70)
    print("ANALYSIS 1: Most Trending Categories")
    print("=" * 70)
    
    query = """
    SELECT 
        category_id,
        COUNT(DISTINCT video_id) as trending_video_count,
        SUM(views) as total_views,
        AVG(engagement_score) as avg_engagement,
        SUM(likes) as total_likes,
        SUM(comment_count) as total_comments
    FROM youtube_trending
    GROUP BY category_id
    ORDER BY trending_video_count DESC
    LIMIT 10
    """
    
    result = spark.sql(query)
    result.show(10, truncate=False)
    
    # Save result
    return result


def analyze_top_channels(spark):
    """Find top channels with most trending videos"""
    print("=" * 70)
    print("ANALYSIS 2: Top Channels with Most Trending Videos")
    print("=" * 70)
    
    query = """
    SELECT 
        channel_title,
        COUNT(DISTINCT video_id) as trending_video_count,
        SUM(views) as total_views,
        AVG(views) as avg_views_per_video,
        SUM(likes) as total_likes,
        AVG(engagement_score) as avg_engagement
    FROM youtube_trending
    GROUP BY channel_title
    ORDER BY trending_video_count DESC
    LIMIT 15
    """
    
    result = spark.sql(query)
    result.show(15, truncate=False)
    
    return result


def analyze_top_viewed_videos(spark):
    """Find top viewed videos"""
    print("=" * 70)
    print("ANALYSIS 3: Top Viewed Videos")
    print("=" * 70)
    
    query = """
    SELECT 
        title,
        channel_title,
        views,
        likes,
        dislikes,
        comment_count,
        engagement_score,
        country
    FROM youtube_trending
    ORDER BY views DESC
    LIMIT 20
    """
    
    result = spark.sql(query)
    result.show(20, truncate=False)
    
    return result


def analyze_highest_engagement(spark):
    """Calculate videos with highest engagement score"""
    print("=" * 70)
    print("ANALYSIS 4: Videos with Highest Engagement Score")
    print("=" * 70)
    
    query = """
    SELECT 
        title,
        channel_title,
        views,
        likes,
        comment_count,
        engagement_score,
        country,
        category_id
    FROM youtube_trending
    WHERE views > 10000
    ORDER BY engagement_score DESC
    LIMIT 20
    """
    
    result = spark.sql(query)
    result.show(20, truncate=False)
    
    return result


def analyze_like_dislike_ratio(spark):
    """Calculate like-to-dislike ratio"""
    print("=" * 70)
    print("ANALYSIS 5: Videos with Best Like-to-Dislike Ratio")
    print("=" * 70)
    
    query = """
    SELECT 
        title,
        channel_title,
        likes,
        dislikes,
        CASE 
            WHEN dislikes > 0 THEN ROUND(likes / dislikes, 2)
            ELSE likes
        END as like_dislike_ratio,
        views,
        engagement_score,
        country
    FROM youtube_trending
    WHERE likes > 1000 AND views > 10000
    ORDER BY like_dislike_ratio DESC
    LIMIT 20
    """
    
    result = spark.sql(query)
    result.show(20, truncate=False)
    
    return result


def analyze_trending_by_month(spark):
    """Analyze which month has more trending videos"""
    print("=" * 70)
    print("ANALYSIS 6: Trending Videos by Month")
    print("=" * 70)
    
    query = """
    SELECT 
        publish_month,
        CASE publish_month
            WHEN 1 THEN 'January'
            WHEN 2 THEN 'February'
            WHEN 3 THEN 'March'
            WHEN 4 THEN 'April'
            WHEN 5 THEN 'May'
            WHEN 6 THEN 'June'
            WHEN 7 THEN 'July'
            WHEN 8 THEN 'August'
            WHEN 9 THEN 'September'
            WHEN 10 THEN 'October'
            WHEN 11 THEN 'November'
            WHEN 12 THEN 'December'
        END as month_name,
        COUNT(DISTINCT video_id) as trending_video_count,
        SUM(views) as total_views,
        AVG(views) as avg_views,
        AVG(engagement_score) as avg_engagement
    FROM youtube_trending
    WHERE publish_month IS NOT NULL
    GROUP BY publish_month
    ORDER BY publish_month
    """
    
    result = spark.sql(query)
    result.show(12, truncate=False)
    
    return result


def analyze_country_statistics(spark):
    """Analyze statistics by country"""
    print("=" * 70)
    print("ANALYSIS 7: Statistics by Country")
    print("=" * 70)
    
    query = """
    SELECT 
        country,
        COUNT(DISTINCT video_id) as trending_video_count,
        SUM(views) as total_views,
        AVG(views) as avg_views,
        AVG(likes) as avg_likes,
        AVG(engagement_score) as avg_engagement
    FROM youtube_trending
    GROUP BY country
    ORDER BY trending_video_count DESC
    """
    
    result = spark.sql(query)
    result.show(truncate=False)
    
    return result


def save_analysis_results(results_dict, output_path):
    """Save all analysis results to CSV files"""
    print("=" * 70)
    print("Saving Analysis Results")
    print("=" * 70)
    
    for name, df in results_dict.items():
        output_file = os.path.join(output_path, name)
        df.coalesce(1).write.mode("overwrite").option("header", "true").csv(output_file)
        print(f"  ✓ Saved: {name}")
    
    print()


def main():
    """Main analysis pipeline"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "YouTube Trending Video Analysis" + " " * 22 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    
    # Initialize Spark
    spark = create_spark_session()
    
    try:
        # Define paths
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_path = os.path.join(base_path, "cleaned_data")
        results_path = os.path.join(base_path, "analysis_results")
        
        # Create results directory
        os.makedirs(results_path, exist_ok=True)
        
        # Load data
        df = load_cleaned_data(spark, data_path)
        
        # Perform all analyses
        results = {}
        
        results['trending_categories'] = analyze_trending_categories(spark)
        results['top_channels'] = analyze_top_channels(spark)
        results['top_viewed_videos'] = analyze_top_viewed_videos(spark)
        results['highest_engagement'] = analyze_highest_engagement(spark)
        results['like_dislike_ratio'] = analyze_like_dislike_ratio(spark)
        results['trending_by_month'] = analyze_trending_by_month(spark)
        results['country_statistics'] = analyze_country_statistics(spark)
        
        # Save all results
        save_analysis_results(results, results_path)
        
        print("=" * 70)
        print("ANALYSIS COMPLETED SUCCESSFULLY! ✓")
        print("=" * 70)
        print(f"Results saved to: {results_path}")
        print()
        
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
