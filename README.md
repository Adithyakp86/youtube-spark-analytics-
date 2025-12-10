# 📺 YouTube Trending Video Analysis Using Apache Spark

A comprehensive data engineering and analytics project that analyzes YouTube trending videos using **Apache Spark**, **PySpark**, **Spark SQL**, and an interactive **Streamlit** dashboard.

## 🎯 Project Overview

This project demonstrates end-to-end big data processing pipeline:
- **ETL Pipeline**: Extract data from multiple CSV files, transform and clean data, load into optimized format
- **Analytics Engine**: Perform complex analytics using Spark SQL
- **Interactive Dashboard**: Real-time visualization and filtering capabilities

### Key Features
✅ Multi-country YouTube trending data processing  
✅ Advanced data cleaning and feature engineering  
✅ Spark SQL analytics with 7+ insights  
✅ Interactive Streamlit dashboard with Plotly charts  
✅ Country and category filters  
✅ Auto-refresh capability  
✅ Engagement score calculation  

---

## 📁 Project Structure

```
youtube-spark-project/
│
├── dataset/                    # Place YouTube CSV files here
│   ├── USvideos.csv
│   ├── INvideos.csv
│   ├── GBvideos.csv
│   └── ... (other country files)
│
├── cleaned_data/              # Cleaned data (Parquet format)
│   └── (generated after ETL)
│
├── spark_jobs/                # PySpark ETL & Analytics jobs
│   ├── etl_job.py            # Data cleaning & transformation
│   └── analysis_job.py       # Spark SQL analytics
│
├── dashboard/                 # Streamlit dashboard
│   └── app.py                # Interactive web dashboard
│
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

---

## 🚀 Getting Started

### Prerequisites

1. **Java 8 or 11** (required for Spark)
   - Download from: https://www.oracle.com/java/technologies/downloads/
   - Set `JAVA_HOME` environment variable

2. **Python 3.8+**
   - Download from: https://www.python.org/downloads/

3. **YouTube Trending Dataset**
   - Download from: https://www.kaggle.com/datasets/datasnaek/youtube-new
   - Place all CSV files (USvideos.csv, INvideos.csv, etc.) in the `dataset/` folder

### Installation Steps

1. **Clone or navigate to the project directory**
   ```bash
   cd youtube-spark-project
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Java installation**
   ```bash
   java -version
   ```
   Should show Java 8 or 11.

---

## 💻 How to Run the Project

### Step 1: Download Dataset

1. Go to [Kaggle YouTube Trending Dataset](https://www.kaggle.com/datasets/datasnaek/youtube-new)
2. Download the dataset (you'll need a Kaggle account)
3. Extract and place all `*videos.csv` files in the `dataset/` folder

Example files:
- USvideos.csv
- CAvideos.csv
- GBvideos.csv
- INvideos.csv
- etc.

### Step 2: Run ETL Job

The ETL job will:
- Load all CSV files from the dataset folder
- Merge data from multiple countries
- Remove null values and duplicates
- Convert `publish_time` to timestamp
- Extract date components (year, month, day)
- Calculate `engagement_score = (likes + comment_count) / views`
- Save cleaned data in Parquet format

```bash
python spark_jobs/etl_job.py
```

**Expected Output:**
```
============================================================
STEP 1: Loading CSV files from dataset folder
============================================================
Found 4 CSV files:
  - USvideos.csv
  - INvideos.csv
  - GBvideos.csv
  - CAvideos.csv
  ✓ Loaded USvideos.csv: 40949 records
  ✓ Loaded INvideos.csv: 28387 records
  ...
Total records after merging: 120000

============================================================
STEP 2: Cleaning Data
============================================================
Initial record count: 120000
After removing nulls: 118500
After removing duplicates: 115200

============================================================
STEP 3: Transforming Data
============================================================
  ✓ Converted publish_time to timestamp
  ✓ Extracted year, month, and day
  ✓ Created engagement_score column
  ✓ Final schema contains 20 columns

============================================================
STEP 4: Saving Cleaned Data
============================================================
  ✓ Saved cleaned data to: cleaned_data
  ✓ Saved CSV version to: cleaned_data_csv

ETL PIPELINE COMPLETED SUCCESSFULLY! ✓
```

### Step 3: Run Analytics Job (Optional)

This performs Spark SQL analytics and saves results to CSV files.

```bash
python spark_jobs/analysis_job.py
```

**Analytics Performed:**
1. Most trending categories
2. Top channels with most trending videos
3. Top viewed videos
4. Videos with highest engagement score
5. Like-to-dislike ratio analysis
6. Monthly trending patterns
7. Country-wise statistics

### Step 4: Launch Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser at `http://localhost:8501`

---

## 📊 Dashboard Features

### Main Components

1. **📈 Statistics Overview**
   - Total trending videos
   - Total views across all videos
   - Unique channels
   - Average engagement score

2. **📊 Top Trending Categories**
   - Bar chart showing most popular categories
   - Video count per category
   - Total views and engagement metrics

3. **🎬 Top Channels**
   - Channels with most trending videos
   - Horizontal bar chart visualization
   - Detailed metrics table

4. **🔥 Top 10 Most Viewed Videos**
   - Leaderboard of highest viewed videos
   - Video details with metrics cards
   - Channel and category information

5. **⭐ Engagement Score Leaderboard**
   - Videos with best engagement rates
   - Color-coded visualization
   - Minimum view threshold filter

6. **📅 Monthly Trending Analysis**
   - Dual-axis chart showing trends over months
   - Video count and engagement patterns

### Interactive Filters

- **Country Filter**: View data for specific countries or all combined
- **Category Filter**: Filter by YouTube category
- **Auto-Refresh**: Enable periodic dashboard updates

---

## 🔬 Technical Details

### ETL Pipeline

**Data Cleaning:**
- Removes null values in critical columns
- Drops duplicate videos
- Handles multiple timestamp formats

**Feature Engineering:**
- Converts `publish_time` to proper timestamp format
- Extracts `publish_year`, `publish_month`, `publish_day`
- Creates `engagement_score` metric: `(likes + comment_count) / views`

**Output Format:**
- Parquet (optimized for Spark, columnar storage)
- CSV (for easy inspection)

### Analytics Queries

All analytics use **Spark SQL** for distributed processing:

```sql
-- Example: Top Categories
SELECT 
    category_id,
    COUNT(DISTINCT video_id) as trending_video_count,
    SUM(views) as total_views,
    AVG(engagement_score) as avg_engagement
FROM youtube_trending
GROUP BY category_id
ORDER BY trending_video_count DESC
```

### Dashboard Technology Stack

- **Streamlit**: Web framework
- **Plotly**: Interactive charts
- **PySpark**: Data processing
- **Pandas**: Data manipulation

---

## 📈 Sample Insights

Based on typical YouTube trending data analysis:

### Key Findings

1. **Most Popular Categories**
   - Entertainment (24): ~25% of trending videos
   - Music (10): ~15% of trending videos
   - Comedy (23): ~12% of trending videos
   - Gaming (20): ~10% of trending videos

2. **Top Channels**
   - Official music channels dominate (Vevo, official artist channels)
   - Late-night shows (Jimmy Fallon, James Corden) consistently trend
   - Sports highlights channels have high engagement

3. **Engagement Patterns**
   - Videos with 10K-100K views often have highest engagement scores
   - Music videos get massive views but moderate engagement
   - Tutorial/How-to videos have high engagement relative to views

4. **Temporal Patterns**
   - November-December: Peak trending period (holidays)
   - June-August: High volume (summer uploads)
   - Monday-Thursday: More trending videos than weekends

5. **Geographic Differences**
   - US: Entertainment and Music dominate
   - India: News and Entertainment lead
   - UK: Sports and Comedy popular

6. **Like/Dislike Ratios**
   - Educational content: Highest positive ratios (20:1 or better)
   - Controversial topics: Lower ratios (5:1)
   - Entertainment: Moderate ratios (10-15:1)

### Performance Metrics

- **Average Views**: 1.5M - 2M per trending video
- **Average Engagement Score**: 0.05 - 0.08
- **Average Likes**: 40K - 60K per video
- **Average Comments**: 3K - 5K per video

---

## 🎓 Learning Outcomes

This project demonstrates:

1. **Big Data Processing**
   - Handling multiple large CSV files
   - Distributed computing with Spark
   - Data partitioning and optimization

2. **ETL Pipeline Development**
   - Data extraction from multiple sources
   - Complex transformations
   - Efficient data storage formats

3. **SQL Analytics**
   - Complex aggregations
   - Window functions
   - Performance optimization

4. **Data Visualization**
   - Interactive dashboards
   - Real-time data filtering
   - Multiple chart types

5. **Software Engineering**
   - Project structure and organization
   - Code modularity and reusability
   - Error handling and logging

---

## 🛠️ Troubleshooting

### Common Issues

**1. Java not found**
```
Error: JAVA_HOME is not set
```
**Solution**: Install Java 8 or 11 and set JAVA_HOME environment variable

**2. PySpark import error**
```
ModuleNotFoundError: No module named 'pyspark'
```
**Solution**: 
```bash
pip install pyspark==3.5.0
```

**3. No CSV files found**
```
FileNotFoundError: No CSV files found in dataset
```
**Solution**: Download YouTube dataset and place CSV files in `dataset/` folder

**4. Memory errors**
```
OutOfMemoryError: Java heap space
```
**Solution**: Reduce Spark memory in scripts or process fewer files

**5. Dashboard won't start**
```
ModuleNotFoundError: No module named 'streamlit'
```
**Solution**: 
```bash
pip install -r requirements.txt
```

---

## 📚 Additional Resources

### Dataset
- [Kaggle YouTube Trending Dataset](https://www.kaggle.com/datasets/datasnaek/youtube-new)

### Technologies Used
- [Apache Spark Documentation](https://spark.apache.org/docs/latest/)
- [PySpark API Reference](https://spark.apache.org/docs/latest/api/python/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Plotly Python Guide](https://plotly.com/python/)

### Tutorials
- [PySpark Tutorial](https://sparkbyexamples.com/pyspark-tutorial/)
- [Spark SQL Guide](https://spark.apache.org/docs/latest/sql-programming-guide.html)

---

## 🎯 Future Enhancements

Potential improvements for this project:

1. **Machine Learning**
   - Predict trending videos using MLlib
   - Classification of video categories
   - Recommendation system

2. **Real-time Processing**
   - Spark Streaming for live data
   - Real-time trending detection

3. **Advanced Analytics**
   - Sentiment analysis on comments
   - Thumbnail image analysis
   - Title/tag analysis with NLP

4. **Scalability**
   - Deploy on cloud (AWS EMR, Databricks)
   - Use larger datasets
   - Implement data lake architecture

5. **Dashboard Enhancements**
   - More interactive filters
   - Export functionality
   - Custom date ranges
   - Comparison views

---

## 👥 Project Presentation Tips

### For Final Year Project

**Key Points to Highlight:**

1. **Problem Statement**
   - Analyzing massive YouTube data efficiently
   - Understanding trending patterns
   - Providing actionable insights

2. **Technical Skills**
   - Big data processing with Spark
   - Distributed computing concepts
   - SQL and data transformation
   - Web development with Streamlit

3. **Implementation**
   - ETL pipeline design
   - Data quality handling
   - Performance optimization
   - Interactive visualization

4. **Results**
   - Successfully processed X videos
   - Generated Y insights
   - Interactive dashboard with Z features

5. **Real-world Applications**
   - Content creator strategy
   - Marketing insights
   - Trend prediction
   - Platform analytics

### Demo Flow

1. Show project structure (1 min)
2. Explain ETL process and run job (3 min)
3. Show analytics output (2 min)
4. Launch and demonstrate dashboard (4 min)
5. Explain technical architecture (3 min)
6. Discuss insights and conclusions (2 min)

---

## 📝 License

This project is created for educational purposes as a final-year college project.

---

## 🤝 Contributing

This is an educational project. Feel free to fork and modify for your own learning!

---

## ✨ Acknowledgments

- Dataset: Kaggle YouTube Trending Dataset
- Apache Spark community
- Streamlit team
- All open-source contributors

---

## 📧 Contact

For questions or suggestions about this project, feel free to reach out or create an issue in the repository.

---

**Built with ❤️ using Apache Spark, PySpark, and Streamlit**
