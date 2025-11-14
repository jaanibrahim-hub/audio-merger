"""
Audio URL Merger Web Application
Created by: Usman Yousaf - ByteSpace.ai
Email: usman@bytespace.ai
Twitter: @usmanjaanii
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import requests
import subprocess
import uuid
import time
from pathlib import Path
import shutil
from werkzeug.utils import secure_filename
import logging

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
UPLOAD_FOLDER = '/tmp/audio_temp'
OUTPUT_FOLDER = '/tmp/audio_output'
MAX_TRACKS = 100
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB per file
ALLOWED_EXTENSIONS = {'.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac', '.wma', '.opus'}

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def cleanup_old_files():
    """Clean up files older than 1 hour"""
    try:
        current_time = time.time()
        for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
            for item in os.listdir(folder):
                item_path = os.path.join(folder, item)
                if os.path.isfile(item_path):
                    if current_time - os.path.getmtime(item_path) > 3600:  # 1 hour
                        os.remove(item_path)
                elif os.path.isdir(item_path):
                    if current_time - os.path.getmtime(item_path) > 3600:
                        shutil.rmtree(item_path)
    except Exception as e:
        logger.error(f"Cleanup error: {str(e)}")

def get_file_extension(url, content_type):
    """Determine file extension from URL or content type"""
    # Try URL first
    url_lower = url.lower()
    for ext in ALLOWED_EXTENSIONS:
        if ext in url_lower:
            return ext
    
    # Try content-type
    content_map = {
        'audio/mpeg': '.mp3',
        'audio/mp3': '.mp3',
        'audio/wav': '.wav',
        'audio/wave': '.wav',
        'audio/x-wav': '.wav',
        'audio/m4a': '.m4a',
        'audio/mp4': '.m4a',
        'audio/x-m4a': '.m4a',
        'audio/ogg': '.ogg',
        'audio/flac': '.flac',
        'audio/aac': '.aac',
        'audio/x-aac': '.aac',
        'audio/wma': '.wma',
        'audio/opus': '.opus',
    }
    
    for key, value in content_map.items():
        if key in content_type.lower():
            return value
    
    return '.mp3'  # Default

def download_audio(url, session_id, index):
    """Download audio file from URL"""
    try:
        logger.info(f"Downloading audio {index + 1} from: {url[:100]}")
        
        # Create session folder
        session_folder = os.path.join(UPLOAD_FOLDER, session_id)
        os.makedirs(session_folder, exist_ok=True)
        
        # Download with timeout and size limit
        response = requests.get(
            url, 
            timeout=60, 
            stream=True,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        response.raise_for_status()
        
        # Check content length
        content_length = response.headers.get('content-length')
        if content_length and int(content_length) > MAX_FILE_SIZE:
            return None, f"File {index + 1} too large (max 500MB)"
        
        # Get file extension
        content_type = response.headers.get('content-type', '')
        ext = get_file_extension(url, content_type)
        
        filename = os.path.join(session_folder, f"audio_{index:03d}{ext}")
        
        # Download in chunks
        downloaded_size = 0
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    downloaded_size += len(chunk)
                    if downloaded_size > MAX_FILE_SIZE:
                        os.remove(filename)
                        return None, f"File {index + 1} too large (max 500MB)"
                    f.write(chunk)
        
        logger.info(f"Downloaded: {filename} ({downloaded_size} bytes)")
        return filename, None
        
    except requests.exceptions.Timeout:
        return None, f"Timeout downloading file {index + 1}"
    except requests.exceptions.RequestException as e:
        return None, f"Error downloading file {index + 1}: {str(e)}"
    except Exception as e:
        return None, f"Unexpected error with file {index + 1}: {str(e)}"

def merge_audio_files(audio_files, output_path):
    """Merge audio files using FFmpeg"""
    try:
        logger.info(f"Merging {len(audio_files)} audio files...")
        
        # Create file list for FFmpeg
        list_file = output_path.replace('.mp3', '_list.txt')
        with open(list_file, 'w', encoding='utf-8') as f:
            for audio_file in audio_files:
                # Escape single quotes for FFmpeg
                escaped_file = audio_file.replace("'", "'\\''")
                f.write(f"file '{escaped_file}'\n")
        
        # Try direct copy first (faster)
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-c', 'copy',
            '-y',
            output_path
        ]
        
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        # If copy fails, re-encode
        if result.returncode != 0:
            logger.info("Direct copy failed, re-encoding...")
            cmd = [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', list_file,
                '-acodec', 'libmp3lame',
                '-ab', '192k',
                '-ar', '44100',
                '-y',
                output_path
            ]
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True,
                timeout=600
            )
        
        # Cleanup list file
        try:
            os.remove(list_file)
        except:
            pass
        
        if result.returncode == 0:
            file_size = os.path.getsize(output_path)
            logger.info(f"Successfully merged! Output size: {file_size} bytes")
            return True, None
        else:
            logger.error(f"FFmpeg error: {result.stderr}")
            return False, f"FFmpeg error: {result.stderr[:200]}"
            
    except subprocess.TimeoutExpired:
        return False, "Merge operation timed out (10 min limit)"
    except Exception as e:
        logger.error(f"Merge error: {str(e)}")
        return False, f"Merge error: {str(e)}"

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/merge', methods=['POST'])
def merge_audio():
    """API endpoint to merge audio URLs"""
    try:
        cleanup_old_files()
        
        data = request.get_json()
        urls = data.get('urls', [])
        filename = data.get('filename', 'merged_audio.mp3')
        
        # Validate input
        if not urls:
            return jsonify({'error': 'No URLs provided'}), 400
        
        if len(urls) > MAX_TRACKS:
            return jsonify({'error': f'Maximum {MAX_TRACKS} tracks allowed'}), 400
        
        # Sanitize filename
        filename = secure_filename(filename)
        if not filename.endswith('.mp3'):
            filename += '.mp3'
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        logger.info(f"Starting merge job {session_id} with {len(urls)} tracks")
        
        # Download all files
        downloaded_files = []
        errors = []
        
        for i, url in enumerate(urls):
            if not url.strip():
                continue
                
            filepath, error = download_audio(url.strip(), session_id, i)
            if filepath:
                downloaded_files.append(filepath)
            else:
                errors.append(error)
        
        if not downloaded_files:
            return jsonify({
                'error': 'No files could be downloaded',
                'details': errors
            }), 400
        
        # Merge files
        output_path = os.path.join(OUTPUT_FOLDER, f"{session_id}_{filename}")
        success, error = merge_audio_files(downloaded_files, output_path)
        
        # Cleanup temp files
        try:
            session_folder = os.path.join(UPLOAD_FOLDER, session_id)
            if os.path.exists(session_folder):
                shutil.rmtree(session_folder)
        except Exception as e:
            logger.error(f"Cleanup error: {str(e)}")
        
        if success:
            file_size = os.path.getsize(output_path)
            return jsonify({
                'success': True,
                'download_id': f"{session_id}_{filename}",
                'filename': filename,
                'file_size': file_size,
                'tracks_merged': len(downloaded_files),
                'errors': errors if errors else None
            })
        else:
            return jsonify({
                'error': 'Failed to merge audio files',
                'details': error
            }), 500
            
    except Exception as e:
        logger.error(f"API error: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/download/<download_id>')
def download_file(download_id):
    """Download merged audio file"""
    try:
        # Sanitize download_id
        download_id = secure_filename(download_id)
        filepath = os.path.join(OUTPUT_FOLDER, download_id)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found or expired'}), 404
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=download_id.split('_', 1)[1] if '_' in download_id else download_id,
            mimetype='audio/mpeg'
        )
        
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        return jsonify({'error': 'Download failed'}), 500

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'max_tracks': MAX_TRACKS
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
