# 🔑 Setting Up YouTube API Key

This guide explains how to get and set up your YouTube API key to enable real-time trending video fetching.

## 📋 Step-by-Step Instructions

### **Step 1: Create Google Cloud Project**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" dropdown (top left)
3. Click "New Project"
4. Enter project name: `youtube-trending-analyzer`
5. Click "Create"

### **Step 2: Enable YouTube Data API**

1. In the left sidebar, click "APIs & Services" → "Library"
2. Search for "YouTube Data API v3"
3. Click on "YouTube Data API v3" in search results
4. Click "Enable" button

### **Step 3: Create API Credentials**

1. Click "Create Credentials" at the top
2. Select "API Key"
3. Copy your API key (shown in popup)
4. Click "Close"

### **Step 4: Set Environment Variable**

#### **Windows Command Prompt:**
```cmd
set YOUTUBE_API_KEY=your_actual_api_key_here
```

#### **Windows PowerShell:**
```powershell
$env:YOUTUBE_API_KEY="your_actual_api_key_here"
```

#### **Linux/Mac Terminal:**
```bash
export YOUTUBE_API_KEY=your_actual_api_key_here
```

### **Step 5: Verify Setup**

Test your API key by running:
```cmd
python spark_jobs\youtube_api_client.py
```

## 🛡️ Security Best Practices

### **Restrict API Key Usage**
1. Go to "APIs & Services" → "Credentials"
2. Click the pencil icon next to your API key
3. Under "Application restrictions", select "HTTP referrers"
4. Add your domain or localhost for development
5. Under "API restrictions", select "YouTube Data API v3"
6. Click "Save"

### **Keep API Key Secret**
- Never commit API keys to version control
- Use environment variables (as shown above)
- Rotate keys periodically

## 🧪 Testing Your API Key

Create a simple test file `test_api.py`:
```python
import os
from spark_jobs.youtube_api_client import get_youtube_client, fetch_trending_videos

api_key = os.environ.get('YOUTUBE_API_KEY')
if not api_key:
    print("❌ API key not found!")
    print("Set YOUTUBE_API_KEY environment variable")
else:
    print("✅ API key found!")
    try:
        youtube = get_youtube_client(api_key)
        videos = fetch_trending_videos(youtube, "US", 5)
        print(f"✅ Successfully fetched {len(videos)} videos")
    except Exception as e:
        print(f"❌ Error: {e}")
```

Run the test:
```cmd
python test_api.py
```

## 🚨 Common Issues & Solutions

### **Issue: "API key not valid"**
**Solution:** 
- Verify you copied the key correctly
- Ensure the key is enabled for YouTube Data API v3
- Check if the key has been restricted

### **Issue: "Quota exceeded"**
**Solution:**
- Wait 24 hours for quota reset
- Create a new project with fresh quota
- Implement rate limiting in your code

### **Issue: "Access Not Configured"**
**Solution:**
- Make sure YouTube Data API v3 is enabled
- Check that you're using the correct project

### **Issue: Environment Variable Not Found**
**Solution:**
- Restart your terminal/command prompt after setting
- Verify the variable name is exactly `YOUTUBE_API_KEY`
- Check for typos in the key value

## 📊 API Quotas & Limits

### **Free Quota**
- **Daily Limit**: 10,000 units
- **Per Request**: 1 unit (for trending videos)
- **Maximum Videos**: 50 per request

### **Usage Examples**
- Fetch 50 videos from 1 country: 1 unit
- Fetch 50 videos from 10 countries: 10 units
- Daily runs: ~1,000 fetch operations possible

### **Monitoring Usage**
1. Go to "APIs & Services" → "Dashboard"
2. Select "YouTube Data API v3"
3. View quotas and usage statistics

## 🔄 Making API Key Permanent

### **Windows (System-wide)**
1. Press `Win + R`, type `sysdm.cpl`, press Enter
2. Go to "Advanced" tab
3. Click "Environment Variables"
4. Under "System Variables", click "New"
5. Variable name: `YOUTUBE_API_KEY`
6. Variable value: `your_actual_api_key_here`
7. Click "OK" on all dialogs
8. Restart your computer

### **Linux/Mac (Persistent)**
Add to your shell profile:
```bash
# For bash users (~/.bashrc or ~/.bash_profile)
echo 'export YOUTUBE_API_KEY=your_actual_api_key_here' >> ~/.bashrc
source ~/.bashrc

# For zsh users (~/.zshrc)
echo 'export YOUTUBE_API_KEY=your_actual_api_key_here' >> ~/.zshrc
source ~/.zshrc
```

## 🎯 Quick Start Commands

After setting up your API key:

```cmd
# Fetch current trending videos
python spark_jobs\youtube_api_client.py

# Set up database with current data
python spark_jobs\database_setup.py

# Start automated scheduler
python spark_jobs\scheduler.py

# Launch enhanced dashboard
streamlit run dashboard\app.py
```

## 📞 Need Help?

### **Official Documentation**
- [YouTube Data API Overview](https://developers.google.com/youtube/v3)
- [API Quota Information](https://developers.google.com/youtube/v3/getting-started#quota)
- [Authentication Guide](https://developers.google.com/youtube/v3/guides/authentication)

### **Support Resources**
- Google Cloud Console Help
- Stack Overflow (tag: youtube-api)
- YouTube API Developer Forum

---

**You're now ready to fetch real-time YouTube trending videos!** 🚀