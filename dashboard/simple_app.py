"""
Simple YouTube Trending Video Dashboard
A simplified version that doesn't require Spark
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import os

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

def load_sample_data():
    """Load sample data for testing"""
    # Create sample data
    sample_data = {
        'video_id': [f'VID{i:06d}' for i in range(1, 101)],
        'title': [f'Video Title {i}' for i in range(1, 101)],
        'channel_title': [f'Channel {i%10+1}' for i in range(1, 101)],
        'category_id': [i%10+1 for i in range(1, 101)],
        'views': [1000000 + i*50000 for i in range(1, 101)],
        'likes': [50000 + i*2000 for i in range(1, 101)],
        'comment_count': [2000 + i*100 for i in range(1, 101)],
        'engagement_score': [0.01 + i*0.001 for i in range(1, 101)],
        'country': ['US', 'CA', 'GB', 'IN'] * 25,
        'publish_month': [i%12+1 for i in range(1, 101)]
    }
    return pd.DataFrame(sample_data)

def get_category_name(category_id):
    """Map category ID to category name"""
    category_mapping = {
        1: "Film & Animation",
        2: "Autos & Vehicles",
        3: "Music",
        4: "Pets & Animals",
        5: "Sports",
        6: "Travel & Events",
        7: "Gaming",
        8: "People & Blogs",
        9: "Comedy",
        10: "Entertainment"
    }
    return category_mapping.get(int(category_id), f"Category {category_id}")

def filter_data(df, country_filter, category_filter):
    """Apply filters to the dataframe"""
    if country_filter != "All":
        df = df[df["country"] == country_filter]
    
    if category_filter != "All":
        df = df[df["category_id"] == int(category_filter)]
    
    return df

def show_statistics(df):
    """Display key statistics"""
    total_videos = len(df)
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

def show_top_videos(df):
    """Display top 10 videos by views"""
    st.subheader("🔥 Top 10 Most Viewed Videos")
    
    # Get top videos using Pandas
    top_videos = df[["title", "channel_title", "views", "likes", 
                     "engagement_score", "country", "category_id"]].sort_values("views", ascending=False).head(10)
    
    # Add category names
    top_videos['category'] = top_videos['category_id'].apply(get_category_name)
    
    # Display as table
    st.dataframe(top_videos, use_container_width=True)

def main():
    """Main dashboard function"""
    # Header
    st.markdown('<h1 class="main-header">📺 YouTube Trending Video Analysis Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Load data
    with st.spinner("Loading sample data..."):
        df = load_sample_data()
    
    # Sidebar
    st.sidebar.title("⚙️ Dashboard Controls")
    st.sidebar.markdown("---")
    
    # Filters
    st.sidebar.subheader("🔍 Filters")
    
    # Get available countries
    countries = ["All"] + sorted(df["country"].unique().tolist())
    country_filter = st.sidebar.selectbox("Select Country", countries)
    
    # Get available categories
    categories_data = df["category_id"].unique().tolist()
    category_options = ["All"] + sorted([str(int(c)) for c in categories_data])
    
    category_filter = st.sidebar.selectbox(
        "Select Category",
        category_options,
        format_func=lambda x: get_category_name(int(x)) if x != "All" else "All"
    )
    
    # Apply filters
    filtered_df = filter_data(df, country_filter, category_filter)
    
    # About section
    st.sidebar.markdown("---")
    st.sidebar.subheader("ℹ️ About")
    st.sidebar.info(
        "This is a simplified version of the YouTube Trending Video Analysis Dashboard. "
        "It uses sample data instead of real YouTube data."
    )
    
    # Main content
    st.markdown("---")
    
    # Statistics
    show_statistics(filtered_df)
    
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
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "YouTube Trending Analysis Dashboard (Sample Version) | Built with ❤️ using Streamlit & Plotly"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()