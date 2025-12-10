"""
YouTube Trending Video ETL Job using PySpark
Loads multiple country CSV files, merges, cleans, and transforms data
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, year, month, dayofmonth, when
from pyspark.sql.types import DoubleType
import os
import glob


def create_spark_session():
    """Create and return a Spark session"""
    import os
    os.environ['PYSPARK_PYTHON'] = 'python'
    os.environ['PYSPARK_DRIVER_PYTHON'] = 'python'
    
    spark = SparkSession.builder \
        .appName("YouTube Trending ETL") \
        .config("spark.driver.memory", "2g") \
        .config("spark.executor.memory", "2g") \
        .config("spark.driver.extraJavaOptions", "-Djava.security.manager=allow") \
        .config("spark.executor.extraJavaOptions", "-Djava.security.manager=allow") \
        .master("local[*]") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def load_csv_files(spark, dataset_path):
    """Load all CSV files from the dataset folder"""
    print("=" * 60)
    print("STEP 1: Loading CSV files from dataset folder")
    print("=" * 60)
    
    # Find all CSV files in dataset folder
    csv_files = glob.glob(os.path.join(dataset_path, "*videos.csv"))
    
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {dataset_path}")
    
    print(f"Found {len(csv_files)} CSV files:")
    for file in csv_files:
        print(f"  - {os.path.basename(file)}")
    
    # Load and merge all CSV files
    dataframes = []
    for csv_file in csv_files:
        try:
            # Extract country code from filename (e.g., USvideos.csv -> US)
            country_code = os.path.basename(csv_file)[:2]
            
            # Read CSV with proper schema
            df = spark.read.csv(csv_file, header=True, inferSchema=True, escape='"')
            
            # Add country column using lit function
            from pyspark.sql.functions import lit
            df = df.withColumn("country", lit(country_code))
            
            dataframes.append(df)
            print(f"  ✓ Loaded {csv_file}: {df.count()} records")
        except Exception as e:
            print(f"  ✗ Error loading {csv_file}: {str(e)}")
    
    # Union all dataframes
    if dataframes:
        combined_df = dataframes[0]
        for df in dataframes[1:]:
            combined_df = combined_df.union(df)
        
        print(f"\nTotal records after merging: {combined_df.count()}")
        return combined_df
    else:
        raise ValueError("No dataframes were successfully loaded")


def clean_data(df):
    """Remove nulls and duplicates"""
    print("\n" + "=" * 60)
    print("STEP 2: Cleaning Data")
    print("=" * 60)
    
    initial_count = df.count()
    print(f"Initial record count: {initial_count}")
    
    # Remove rows with null values in critical columns
    critical_columns = ["video_id", "title", "channel_title", "category_id", 
                       "views", "likes", "dislikes", "comment_count"]
    
    df_cleaned = df.dropna(subset=critical_columns)
    
    after_null_removal = df_cleaned.count()
    print(f"After removing nulls: {after_null_removal} (removed {initial_count - after_null_removal})")
    
    # Remove duplicates based on video_id and country
    df_cleaned = df_cleaned.dropDuplicates(["video_id", "country"])
    
    final_count = df_cleaned.count()
    print(f"After removing duplicates: {final_count} (removed {after_null_removal - final_count})")
    
    return df_cleaned


def transform_data(df):
    """Transform data: convert timestamps, extract date parts, create engagement_score"""
    print("\n" + "=" * 60)
    print("STEP 3: Transforming Data")
    print("=" * 60)
    
    # Convert publish_time to timestamp
    df_transformed = df.withColumn(
        "publish_time_ts",
        to_timestamp(col("publish_time"), "yyyy-MM-dd'T'HH:mm:ss.SSS'Z'")
    )
    
    # Handle alternative timestamp formats
    df_transformed = df_transformed.withColumn(
        "publish_time_ts",
        when(col("publish_time_ts").isNull(), 
             to_timestamp(col("publish_time"), "yyyy-MM-dd HH:mm:ss"))
        .otherwise(col("publish_time_ts"))
    )
    
    # Extract date components
    df_transformed = df_transformed \
        .withColumn("publish_year", year(col("publish_time_ts"))) \
        .withColumn("publish_month", month(col("publish_time_ts"))) \
        .withColumn("publish_day", dayofmonth(col("publish_time_ts")))
    
    print("  ✓ Converted publish_time to timestamp")
    print("  ✓ Extracted year, month, and day")
    
    # Create engagement_score = (likes + comment_count) / views
    df_transformed = df_transformed.withColumn(
        "engagement_score",
        ((col("likes") + col("comment_count")) / col("views")).cast(DoubleType())
    )
    
    # Replace null or infinite engagement scores with 0
    df_transformed = df_transformed.withColumn(
        "engagement_score",
        when(col("engagement_score").isNull() | col("engagement_score").isNaN(), 0.0)
        .otherwise(col("engagement_score"))
    )
    
    print("  ✓ Created engagement_score column")
    
    # Select relevant columns for final output
    final_columns = [
        "video_id", "trending_date", "title", "channel_title", "category_id",
        "publish_time_ts", "publish_year", "publish_month", "publish_day",
        "tags", "views", "likes", "dislikes", "comment_count",
        "thumbnail_link", "comments_disabled", "ratings_disabled",
        "video_error_or_removed", "country", "engagement_score"
    ]
    
    # Only select columns that exist in the dataframe
    available_columns = [c for c in final_columns if c in df_transformed.columns]
    df_final = df_transformed.select(available_columns)
    
    print(f"  ✓ Final schema contains {len(available_columns)} columns")
    
    return df_final


def save_cleaned_data(df, output_path):
    """Save cleaned data to CSV format"""
    print("\n" + "=" * 60)
    print("STEP 4: Saving Cleaned Data")
    print("=" * 60)
    
    # Create output directory if it doesn't exist
    import os
    os.makedirs(output_path, exist_ok=True)
    
    # Convert to Pandas and save as CSV (avoids Hadoop issues on Windows)
    pandas_df = df.toPandas()
    output_file = os.path.join(output_path, "cleaned_youtube_data.csv")
    pandas_df.to_csv(output_file, index=False)
    print(f"  ✓ Saved cleaned data to: {output_file}")
    
    print(f"\nFinal record count: {len(pandas_df)}")
    print("\nSample data (first 5 rows):")
    print(df.limit(5).toPandas().to_string())
    
    # Show statistics
    print("\nData Statistics:")
    df.select("views", "likes", "dislikes", "comment_count", "engagement_score") \
        .describe() \
        .show()


def main():
    """Main ETL pipeline"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "YouTube Trending Video ETL Pipeline" + " " * 13 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    # Initialize Spark
    spark = create_spark_session()
    
    try:
        # Define paths
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        dataset_path = os.path.join(base_path, "dataset")
        output_path = os.path.join(base_path, "cleaned_data")
        
        # ETL Pipeline
        df_raw = load_csv_files(spark, dataset_path)
        df_cleaned = clean_data(df_raw)
        df_transformed = transform_data(df_cleaned)
        save_cleaned_data(df_transformed, output_path)
        
        print("\n" + "=" * 60)
        print("ETL PIPELINE COMPLETED SUCCESSFULLY! ✓")
        print("=" * 60)
        print()
        
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
