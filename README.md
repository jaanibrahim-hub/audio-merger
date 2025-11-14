# 🎵 Audio URL Merger Web App

A professional web application that merges multiple audio files from URLs into a single audio file. Built with Flask and FFmpeg.

**Created by:** Usman Yousaf - ByteSpace.ai  
**Contact:** usman@bytespace.ai | [@usmanjaanii](https://twitter.com/usmanjaanii)

## ✨ Features

- 🌐 **URL-based merging** - No file uploads needed
- 📊 **Support up to 100 tracks** - Merge large playlists
- 🎧 **Multiple formats** - MP3, WAV, M4A, OGG, FLAC, AAC, WMA, OPUS
- 🚀 **Fast processing** - Optimized FFmpeg operations
- 📱 **Responsive design** - Works on mobile and desktop
- 🔒 **Secure** - Input validation and rate limiting
- 💾 **Auto cleanup** - Temporary files removed after 1 hour

## 🚀 Quick Deploy to Render.com (FREE)

### Option 1: Deploy with GitHub (Recommended)

1. **Create GitHub Account** (if you don't have one)
   - Go to [github.com](https://github.com) and sign up

2. **Upload Code to GitHub**
   ```bash
   # Create new repository on GitHub named "audio-merger"
   
   # Then run these commands in your terminal:
   cd audio-merger-app
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/audio-merger.git
   git push -u origin main
   ```

3. **Deploy on Render.com**
   - Go to [render.com](https://render.com) and sign up (free)
   - Click "New +" → "Web Service"
   - Connect your GitHub account
   - Select your `audio-merger` repository
   - Render will auto-detect the settings from `render.yaml`
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment
   - Your app will be live at: `https://your-app-name.onrender.com`

### Option 2: Deploy with Git URL

1. **Go to [render.com](https://render.com)** and sign up (free)
2. Click "New +" → "Web Service"
3. Choose "Public Git repository"
4. Enter your repo URL
5. Configure:
   - **Name:** `audio-merger` (or any name)
   - **Region:** Oregon (Free)
   - **Branch:** `main`
   - **Build Command:** `pip install -r requirements.txt && apt-get update && apt-get install -y ffmpeg`
   - **Start Command:** `gunicorn app:app`
   - **Plan:** Free
6. Click "Create Web Service"
7. Wait 5-10 minutes for deployment

### Option 3: Deploy to Railway.app

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway auto-detects Python and installs dependencies
6. Add this environment variable in Settings:
   - `PORT` = `5000`
7. Done! Your app is live

### Option 4: Deploy to Replit

1. Go to [replit.com](https://replit.com)
2. Click "Create Repl"
3. Import from GitHub or upload files
4. Click "Run"
5. Your app is instantly live with a public URL

## 🛠️ Local Development

### Prerequisites

- Python 3.11+
- FFmpeg installed

### Installation

```bash
# Clone or download the code
cd audio-merger-app

# Install Python dependencies
pip install -r requirements.txt

# Install FFmpeg
# macOS:
brew install ffmpeg

# Ubuntu/Debian:
sudo apt-get update && sudo apt-get install -y ffmpeg

# Windows:
# Download from https://ffmpeg.org/download.html
```

### Run Locally

```bash
python app.py
```

Visit `http://localhost:5000` in your browser.

## 📖 Usage

1. **Add Audio URLs**
   - Click "Add Audio URL" button
   - Paste audio file URLs (direct links to MP3, WAV, etc.)
   - Add up to 100 tracks

2. **Configure Output**
   - Enter desired output filename
   - Click "Merge Audio Files"

3. **Download**
   - Wait for processing (may take a few minutes)
   - Click "Download Merged Audio" when ready

## 🔧 API Documentation

### POST `/api/merge`

Merge audio files from URLs.

**Request:**
```json
{
  "urls": [
    "https://example.com/audio1.mp3",
    "https://example.com/audio2.mp3"
  ],
  "filename": "my_merged_audio.mp3"
}
```

**Response:**
```json
{
  "success": true,
  "download_id": "uuid_merged_audio.mp3",
  "filename": "merged_audio.mp3",
  "file_size": 12345678,
  "tracks_merged": 2,
  "errors": null
}
```

### GET `/api/download/<download_id>`

Download the merged audio file.

### GET `/api/health`

Health check endpoint.

## 🎨 Customization

### Change Branding

Edit `templates/index.html`:
- Line 153: Change title
- Line 155: Change subtitle
- Line 203-211: Update footer links

### Modify Limits

Edit `app.py`:
- `MAX_TRACKS = 100` - Maximum number of tracks
- `MAX_FILE_SIZE = 500 * 1024 * 1024` - Max file size per track

### Change Color Scheme

Edit `templates/index.html` CSS:
- `#667eea` and `#764ba2` - Main gradient colors

## 🐛 Troubleshooting

### FFmpeg Not Found
```bash
# Install FFmpeg
sudo apt-get install ffmpeg  # Linux
brew install ffmpeg          # macOS
```

### Port Already in Use
```bash
# Change port in app.py or set environment variable
export PORT=8000
python app.py
```

### Files Not Downloading
- Check URL is a direct link to audio file
- Verify file format is supported
- Check file size is under 500MB

## 📝 License

MIT License - Free to use and modify

## 🤝 Support

- **Email:** usman@bytespace.ai
- **Twitter:** [@usmanjaanii](https://twitter.com/usmanjaanii)
- **LinkedIn:** [linkedin.com/in/usman9999](https://linkedin.com/in/usman9999)
- **YouTube:** [@rpatools](https://youtube.com/@rpatools)

## 🌟 Credits

Created by **Usman Yousaf** - AI Implementation Engineer & Solution Architect at ByteSpace.ai

Specializing in:
- Custom AI Agents & LLMs
- Intelligent Process Automation
- Computer Vision Solutions
- Multi-Agent Systems

---

**Built with ❤️ using Flask + FFmpeg**
