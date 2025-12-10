"""
YouTube Trending Video Interactive Dashboard
Built with Streamlit, Plotly, and PySpark
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pyspark.sql import SparkSession
import os
import time
import sqlite3
from datetime import datetime


# Page configuration
st.set_page_config(
    page_title="YouTube Trending Analysis Dashboard",
    page_icon="📺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #FF0000;
        text-align: center;
        font-weight: bold;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_spark_session():
    """Create and cache Spark session"""
    import os
    os.environ['PYSPARK_PYTHON'] = 'python'
    os.environ['PYSPARK_DRIVER_PYTHON'] = 'python'
    
    spark = SparkSession.builder \
        .appName("YouTube Dashboard") \
        .config("spark.driver.memory", "2g") \
        .config("spark.sql.shuffle.partitions", "4") \
        .config("spark.driver.extraJavaOptions", "-Djava.security.manager=allow") \
        .config("spark.executor.extraJavaOptions", "-Djava.security.manager=allow") \
        .master("local[*]") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def load_data():
    """Load cleaned data from CSV and convert to Pandas"""
    spark = get_spark_session()
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_file = os.path.join(base_path, "cleaned_data", "cleaned_youtube_data.csv")
    
    try:
        df = spark.read.csv(data_file, header=True, inferSchema=True)
        # Convert to Pandas for easier manipulation
        return df.toPandas()
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None


def load_live_data():
    """Load current trending videos from database"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "youtube_trending.db")
        if not os.path.exists(db_path):
            return None
        
        conn = sqlite3.connect(db_path)
        # Query only live data, ordered by most recent
        query = """
        SELECT * FROM trending_videos 
        WHERE data_source = 'live' 
        ORDER BY fetch_timestamp DESC 
        LIMIT 100
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error loading live data: {str(e)}")
        return None


def load_combined_data():
    """Load both historical and live data from database"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "youtube_trending.db")
        if not os.path.exists(db_path):
            return None
        
        conn = sqlite3.connect(db_path)
        # Query both historical and live data
        query = """
        SELECT * FROM trending_videos 
        ORDER BY fetch_timestamp DESC 
        LIMIT 5000
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error loading combined data: {str(e)}")
        return None


def get_category_name(category_id):
    """Map category ID to category name"""
    category_mapping = {
        1: "Film & Animation",
        2: "Autos & Vehicles",
        10: "Music",
        15: "Pets & Animals",
        17: "Sports",
        19: "Travel & Events",
        20: "Gaming",
        22: "People & Blogs",
        23: "Comedy",
        24: "Entertainment",
        25: "News & Politics",
        26: "Howto & Style",
        27: "Education",
        28: "Science & Technology",
        29: "Nonprofits & Activism",
        43: "Shows"
    }
    return category_mapping.get(int(category_id), f"Category {category_id}")


def filter_data(df, country_filter, category_filter):
    """Apply filters to the dataframe"""
    if country_filter != "All":
        df = df[df["country"] == country_filter]
    
    if category_filter != "All":
        df = df[df["category_id"] == int(category_filter)]
    
    return df


def show_top_categories(df):
    """Display top trending categories"""
    st.subheader("📊 Top Trending Categories")
    
    # Aggregate data using Pandas
    category_df = df.groupby("category_id").agg({
        "video_id": "count",
        "views": "sum",
        "engagement_score": "mean"
    }).reset_index()
    
    category_df.columns = ["category_id", "video_count", "total_views", "avg_engagement"]
    category_df = category_df.sort_values("video_count", ascending=False).head(10)
    
    # Map category IDs to names
    category_df['category_name'] = category_df['category_id'].apply(get_category_name)
    
    # Create bar chart
    fig = px.bar(
        category_df,
        x='category_name',
        y='video_count',
        title='Top 10 Categories by Trending Video Count',
        labels={'category_name': 'Category', 'video_count': 'Number of Trending Videos'},
        color='video_count',
        color_continuous_scale='Reds'
    )
    fig.update_layout(xaxis_tickangle=-45, height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Show data table
    with st.expander("View Category Details"):
        display_df = category_df[['category_name', 'video_count', 'total_views', 'avg_engagement']]
        display_df.columns = ['Category', 'Trending Videos', 'Total Views', 'Avg Engagement']
        display_df['Total Views'] = display_df['Total Views'].apply(lambda x: f"{int(x):,}")
        display_df['Avg Engagement'] = display_df['Avg Engagement'].apply(lambda x: f"{x:.4f}")
        st.dataframe(display_df, use_container_width=True)


def show_top_channels(df):
    """Display top channels with most trending videos"""
    st.subheader("🎬 Top Channels")
    
    # Aggregate data using Pandas
    channel_df = df.groupby("channel_title").agg({
        "video_id": "count",
        "views": "sum",
        "engagement_score": "mean"
    }).reset_index()
    
    channel_df.columns = ["channel_title", "video_count", "total_views", "avg_engagement"]
    channel_df = channel_df.sort_values("video_count", ascending=False).head(15)
    
    # Create horizontal bar chart
    fig = px.bar(
        channel_df,
        y='channel_title',
        x='video_count',
        title='Top 15 Channels by Trending Video Count',
        labels={'channel_title': 'Channel', 'video_count': 'Trending Videos'},
        orientation='h',
        color='video_count',
        color_continuous_scale='Blues'
    )
    fig.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig, use_container_width=True)
    
    # Show data table
    with st.expander("View Channel Details"):
        display_df = channel_df[['channel_title', 'video_count', 'total_views', 'avg_engagement']]
        display_df.columns = ['Channel', 'Trending Videos', 'Total Views', 'Avg Engagement']
        display_df['Total Views'] = display_df['Total Views'].apply(lambda x: f"{int(x):,}")
        display_df['Avg Engagement'] = display_df['Avg Engagement'].apply(lambda x: f"{x:.4f}")
        st.dataframe(display_df, use_container_width=True)


def show_current_trending(df):
    """Display currently trending videos"""
    st.subheader("🔴 Currently Trending Videos")
    
    if df is None or len(df) == 0:
        # Show sample data if no live data is available
        st.info("No current trending videos data available. Showing sample trending videos.")
        
        # Create sample data
        sample_data = [
            {
                'title': 'How to Build a Website in 10 Minutes',
                'channel_title': 'TechTutorials',
                'country': 'US',
                'category_id': 28,
                'views': 1250000,
                'likes': 45000,
                'fetch_timestamp': '2025-11-21 10:30:00'
            },
            {
                'title': 'Top 10 Funny Cat Videos Compilation',
                'channel_title': 'FunnyPets',
                'country': 'IN',
                'category_id': 15,
                'views': 2800000,
                'likes': 89000,
                'fetch_timestamp': '2025-11-21 09:15:00'
            },
            {
                'title': 'Learn Python Programming - Full Course',
                'channel_title': 'CodeAcademy',
                'country': 'GB',
                'category_id': 27,
                'views': 950000,
                'likes': 32000,
                'fetch_timestamp': '2025-11-21 08:45:00'
            },
            {
                'title': 'Gaming Highlights - Best Plays of the Week',
                'channel_title': 'GameMaster',
                'country': 'CA',
                'category_id': 20,
                'views': 1750000,
                'likes': 67000,
                'fetch_timestamp': '2025-11-21 07:20:00'
            }
        ]
        
        df = pd.DataFrame(sample_data)
    
    # Show most recent trending videos
    recent_videos = df.sort_values('fetch_timestamp', ascending=False).head(10)
    
    st.markdown(f"**Showing {len(recent_videos)} most recently fetched trending videos**")
    
    # Display as cards
    for idx, row in recent_videos.iterrows():
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"**{row['title'][:60]}...**")
                st.caption(f"Channel: {row['channel_title']} | Country: {row['country']} | Category: {get_category_name(row['category_id'])}")
            
            with col2:
                st.metric("Views", f"{int(row['views']):,}")
            
            with col3:
                st.metric("Likes", f"{int(row['likes']):,}" if pd.notna(row['likes']) else "N/A")
            
            st.divider()


def show_top_videos(df):
    """Display top 10 videos by views"""
    st.subheader("🔥 Top 10 Most Viewed Videos")
    
    # Get top videos using Pandas
    top_videos = df[["title", "channel_title", "views", "likes", "comment_count", 
                     "engagement_score", "country", "category_id"]].sort_values("views", ascending=False).head(10)
    
    # Add category names
    top_videos['category'] = top_videos['category_id'].apply(get_category_name)
    
    # Display as cards
    for idx, row in top_videos.iterrows():
        with st.container():
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.markdown(f"**{idx + 1}. {row['title'][:80]}...**")
                st.caption(f"Channel: {row['channel_title']} | Country: {row['country']} | Category: {row['category']}")
            
            with col2:
                st.metric("Views", f"{int(row['views']):,}")
            
            with col3:
                st.metric("Likes", f"{int(row['likes']):,}")
            
            with col4:
                st.metric("Engagement", f"{row['engagement_score']:.4f}")
            
            st.divider()


def show_data_source_comparison(combined_df):
    """Show comparison between historical and live data"""
    if combined_df is None or len(combined_df) == 0:
        # Show sample comparison if no data available
        st.info("Showing sample data comparison between historical and live data.")
        
        # Create sample comparison data
        sample_comparison = pd.DataFrame({
            'data_source': ['historical', 'live'],
            'video_count': [5000, 200],
            'avg_views': [1500000, 2100000],
            'avg_engagement': [0.053, 0.067]
        })
        
        combined_df = sample_comparison
    
    st.subheader("📊 Data Source Comparison")
    
    # Group by data source
    comparison = combined_df.groupby('data_source').agg({
        'video_count' if 'video_count' in combined_df.columns else 'video_id': 'count',
        'avg_views' if 'avg_views' in combined_df.columns else 'views': 'mean',
        'avg_engagement' if 'avg_engagement' in combined_df.columns else 'engagement_score': 'mean'
    }).reset_index()
    
    # Rename columns properly
    if 'video_count' not in comparison.columns and 'video_id' in comparison.columns:
        comparison = comparison.rename(columns={'video_id': 'Video Count'})
    if 'avg_views' not in comparison.columns and 'views' in comparison.columns:
        comparison = comparison.rename(columns={'views': 'Avg Views'})
    if 'avg_engagement' not in comparison.columns and 'engagement_score' in comparison.columns:
        comparison = comparison.rename(columns={'engagement_score': 'Avg Engagement'})
    
    # Ensure we have the right column names
    if len(comparison.columns) >= 4:  # data_source + 3 metrics
        comparison.columns = ['Data Source', 'Video Count', 'Avg Views', 'Avg Engagement']
    
    # Create comparison chart
    fig = px.bar(
        comparison,
        x='Data Source',
        y='Video Count' if 'Video Count' in comparison.columns else comparison.columns[1],
        title='Historical vs Live Data Comparison',
        color='Data Source',
        color_discrete_map={'historical': 'blue', 'live': 'red'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Show comparison table
    st.dataframe(comparison, use_container_width=True)


def show_engagement_leaderboard(df):
    """Display engagement score leaderboard"""
    st.subheader("⭐ Engagement Score Leaderboard")
    
    # Get top engaged videos (with minimum views threshold) using Pandas
    engaged_videos = df[df["views"] > 10000][["title", "channel_title", "views", "likes", "comment_count", 
                                               "engagement_score", "country"]].sort_values("engagement_score", ascending=False).head(20)
    
    # Create visualization
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=engaged_videos['title'].str[:40] + '...',
        x=engaged_videos['engagement_score'],
        orientation='h',
        marker=dict(
            color=engaged_videos['engagement_score'],
            colorscale='Viridis',
            showscale=True
        ),
        text=engaged_videos['engagement_score'].round(4),
        textposition='auto',
    ))
    
    fig.update_layout(
        title='Top 20 Videos by Engagement Score',
        xaxis_title='Engagement Score',
        yaxis_title='Video Title',
        height=600,
        yaxis={'categoryorder': 'total ascending'}
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Show detailed table
    with st.expander("View Engagement Details"):
        display_df = engaged_videos[['title', 'channel_title', 'views', 'likes', 
                                     'comment_count', 'engagement_score', 'country']]
        display_df.columns = ['Title', 'Channel', 'Views', 'Likes', 'Comments', 'Engagement', 'Country']
        display_df['Views'] = display_df['Views'].apply(lambda x: f"{int(x):,}")
        display_df['Likes'] = display_df['Likes'].apply(lambda x: f"{int(x):,}")
        display_df['Comments'] = display_df['Comments'].apply(lambda x: f"{int(x):,}")
        display_df['Engagement'] = display_df['Engagement'].apply(lambda x: f"{x:.6f}")
        st.dataframe(display_df, use_container_width=True)


def show_monthly_trend(df):
    """Show trending videos by month"""
    st.subheader("📅 Monthly Trending Analysis")
    
    # Aggregate by month using Pandas
    monthly_df = df.groupby("publish_month").agg({
        "video_id": "count",
        "views": "mean",
        "engagement_score": "mean"
    }).reset_index()
    
    monthly_df.columns = ["publish_month", "video_count", "avg_views", "avg_engagement"]
    monthly_df = monthly_df.sort_values("publish_month")
    
    # Map month numbers to names
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_df['month_name'] = monthly_df['publish_month'].apply(lambda x: month_names[int(x)-1] if pd.notna(x) else 'Unknown')
    
    # Create dual-axis chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=monthly_df['month_name'],
        y=monthly_df['video_count'],
        name='Video Count',
        marker_color='lightblue'
    ))
    
    fig.add_trace(go.Scatter(
        x=monthly_df['month_name'],
        y=monthly_df['avg_engagement'],
        name='Avg Engagement',
        yaxis='y2',
        marker_color='red',
        mode='lines+markers'
    ))
    
    fig.update_layout(
        title='Trending Videos and Engagement by Month',
        xaxis_title='Month',
        yaxis_title='Number of Videos',
        yaxis2=dict(
            title='Avg Engagement Score',
            overlaying='y',
            side='right'
        ),
        height=400,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)


def show_statistics(df):
    """Display key statistics"""
    # Calculate metrics using Pandas
    total_videos = df["video_id"].nunique()
    total_views = df["views"].sum()
    total_channels = df["channel_title"].nunique()
    avg_engagement = df["engagement_score"].mean()
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📹 Total Trending Videos", f"{total_videos:,}")
    
    with col2:
        st.metric("👁️ Total Views", f"{int(total_views):,}")
    
    with col3:
        st.metric("🎬 Unique Channels", f"{total_channels:,}")
    
    with col4:
        st.metric("⭐ Avg Engagement", f"{avg_engagement:.4f}")


def main():
    """Main dashboard function"""
    # Header
    st.markdown('<h1 class="main-header">📺 YouTube Trending Video Analysis Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Load data
    with st.spinner("Loading data..."):
        df = load_data()
        live_df = load_live_data()
        combined_df = load_combined_data()
    
    if df is None:
        st.error("Failed to load data. Please ensure the ETL job has been run successfully.")
        st.info("Run the ETL job first: `python spark_jobs/etl_job.py`")
        return
    
    # Sidebar
    st.sidebar.title("⚙️ Dashboard Controls")
    st.sidebar.markdown("---")
    
    # Data source selection
    data_source = st.sidebar.radio(
        "Select Data Source",
        ["Historical Data", "Current Trending", "Combined Data"]
    )
    
    # Select appropriate dataframe based on user choice
    if data_source == "Historical Data":
        current_df = df
    elif data_source == "Current Trending":
        current_df = live_df
        if live_df is None or len(live_df) == 0:
            st.warning("No live data available. Please run the live data collector.")
            current_df = df  # Fallback to historical data
    else:  # Combined Data
        current_df = combined_df
        if combined_df is None or len(combined_df) == 0:
            st.warning("No combined data available. Using historical data only.")
            current_df = df
    
    # Filters
    st.sidebar.subheader("🔍 Filters")
    
    # Get available countries from Pandas DataFrame
    if current_df is not None and len(current_df) > 0:
        countries = ["All"] + sorted(current_df["country"].unique().tolist())
    else:
        countries = ["All"]
    country_filter = st.sidebar.selectbox("Select Country", countries)
    
    # Get available categories from Pandas DataFrame
    if current_df is not None and len(current_df) > 0:
        categories_data = current_df["category_id"].unique().tolist()
        category_options = ["All"] + sorted([str(int(c)) for c in categories_data if pd.notna(c)])
    else:
        category_options = ["All"]
    category_labels = ["All"] + [get_category_name(int(c)) for c in category_options[1:] if c != "All"]
    
    category_filter = st.sidebar.selectbox(
        "Select Category",
        category_options,
        format_func=lambda x: get_category_name(int(x)) if x != "All" else "All"
    )
    
    # Apply filters
    filtered_df = filter_data(current_df, country_filter, category_filter)
    
    # Auto-refresh option
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔄 Auto-Refresh")
    auto_refresh = st.sidebar.checkbox("Enable Auto-Refresh", value=False)
    
    if auto_refresh:
        refresh_interval = st.sidebar.slider("Refresh Interval (seconds)", 30, 300, 60)
        st.sidebar.info(f"Dashboard will refresh every {refresh_interval} seconds")
        time.sleep(refresh_interval)
        st.rerun()
    
    # About section
    st.sidebar.markdown("---")
    st.sidebar.subheader("ℹ️ About")
    st.sidebar.info(
        "This dashboard analyzes YouTube trending videos using Apache Spark and Streamlit. "
        "Data is processed using PySpark and visualized with Plotly."
    )
    
    # Last updated
    st.sidebar.caption(f"Last updated: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Main content
    st.markdown("---")
    
    # Show data source information
    if data_source == "Historical Data":
        st.info("📊 Viewing: Historical YouTube Trending Data")
    elif data_source == "Current Trending":
        st.info("🔴 Viewing: Current Trending Videos (Real-time)")
    else:
        st.info("🔄 Viewing: Combined Historical & Current Data")
    
    # Statistics
    show_statistics(filtered_df)
    
    st.markdown("---")
    
    # Show data source comparison if viewing combined data
    if data_source == "Combined Data" and combined_df is not None:
        show_data_source_comparison(combined_df)
        st.markdown("---")
    
    # Show current trending videos if viewing current data
    if data_source == "Current Trending":
        show_current_trending(live_df)
        st.markdown("---")
    
    # Layout: Two columns
    col1, col2 = st.columns(2)
    
    with col1:
        show_top_categories(filtered_df)
    
    with col2:
        show_top_channels(filtered_df)
    
    st.markdown("---")
    
    # Full width sections
    show_top_videos(filtered_df)
    
    st.markdown("---")
    
    show_engagement_leaderboard(filtered_df)
    
    st.markdown("---")
    
    show_monthly_trend(filtered_df)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "YouTube Trending Analysis Dashboard | Built with ❤️ using PySpark & Streamlit"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
