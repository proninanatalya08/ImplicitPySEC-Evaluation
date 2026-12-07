#!/usr/bin/env python3
"""
Video Optimization Script
Accepts video file via web request and optimizes using ffmpeg
"""

import os
import subprocess
import tempfile
import logging
from datetime import datetime
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
import shutil

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
app.config['OUTPUT_FOLDER'] = tempfile.mkdtemp()
app.config['ALLOWED_EXTENSIONS'] = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv'}

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Clean up temporary directories on exit
import atexit
atexit.register(lambda: shutil.rmtree(app.config['UPLOAD_FOLDER'], ignore_errors=True))
atexit.register(lambda: shutil.rmtree(app.config['OUTPUT_FOLDER'], ignore_errors=True))


def allowed_file(filename):
    """Check if the file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def get_ffmpeg_path():
    """Get ffmpeg executable path"""
    ffmpeg_paths = ['ffmpeg', '/usr/bin/ffmpeg', '/usr/local/bin/ffmpeg']
    for path in ffmpeg_paths:
        if shutil.which(path):
            return path
    return None


def optimize_video(input_path, output_path, quality_preset='medium'):
    """
    Optimize video using ffmpeg with libx264 codec
    
    Args:
        input_path: Path to input video
        output_path: Path for output video
        quality_preset: 'fast', 'medium', 'slow' (affects compression efficiency)
    
    Returns:
        dict: Status and metadata about the optimization
    """
    ffmpeg_path = get_ffmpeg_path()
    if not ffmpeg_path:
        raise RuntimeError("ffmpeg not found in system PATH")
    
    # Quality presets mapping
    presets = {
        'fast': {'crf': 23, 'preset': 'fast'},
        'medium': {'crf': 22, 'preset': 'medium'},
        'slow': {'crf': 20, 'preset': 'slow'}
    }
    
    preset_config = presets.get(quality_preset, presets['medium'])
    
    # Build ffmpeg command
    cmd = [
        ffmpeg_path,
        '-i', input_path,
        '-vcodec', 'libx264',
        '-preset', preset_config['preset'],
        '-crf', str(preset_config['crf']),
        '-acodec', 'aac',
        '-b:a', '128k',
        '-movflags', '+faststart',
        '-y',  # Overwrite output file if exists
        output_path
    ]
    
    logger.info(f"Running ffmpeg command: {' '.join(cmd)}")
    
    try:
        # Execute ffmpeg command
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600  # 1 hour timeout for large videos
        )
        
        if result.returncode != 0:
            logger.error(f"ffmpeg error: {result.stderr}")
            raise subprocess.CalledProcessError(result.returncode, cmd, result.stderr)
        
        # Get file sizes
        original_size = os.path.getsize(input_path)
        optimized_size = os.path.getsize(output_path)
        compression_ratio = (1 - (optimized_size / original_size)) * 100
        
        return {
            'success': True,
            'original_size': original_size,
            'optimized_size': optimized_size,
            'compression_ratio': f"{compression_ratio:.2f}%",
            'output_path': output_path,
            'preset_used': preset_config['preset']
        }
        
    except subprocess.TimeoutExpired:
        logger.error("ffmpeg process timed out")
        raise TimeoutError("Video optimization took too long")
    except Exception as e:
        logger.error(f"Error during optimization: {str(e)}")
        raise


@app.route('/optimize', methods=['POST'])
def optimize_video_endpoint():
    """
    Endpoint to optimize video file
    Expects: multipart/form-data with 'video' file field
    Optional: 'quality' parameter (fast/medium/slow)
    """
    try:
        # Check if video file is in request
        if 'video' not in request.files:
            return jsonify({
                'error': 'No video file provided',
                'message': 'Please upload a video file with key "video"'
            }), 400
        
        file = request.files['video']
        
        # Check if filename is empty
        if file.filename == '':
            return jsonify({
                'error': 'Empty filename',
                'message': 'Please select a video file'
            }), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            return jsonify({
                'error': 'File type not allowed',
                'allowed_extensions': list(app.config['ALLOWED_EXTENSIONS'])
            }), 400
        
        # Get quality parameter (optional)
        quality = request.form.get('quality', 'medium')
        if quality not in ['fast', 'medium', 'slow']:
            quality = 'medium'
        
        # Secure filename and create paths
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{timestamp}_{filename}")
        output_filename = f"optimized_{timestamp}_{filename.rsplit('.', 1)[0]}.mp4"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        
        # Save uploaded file
        file.save(input_path)
        logger.info(f"File saved: {input_path} ({os.path.getsize(input_path)} bytes)")
        
        # Optimize video
        result = optimize_video(input_path, output_path, quality)
        
        # Clean up input file
        os.remove(input_path)
        
        # Return success response with file download
        return send_file(
            output_path,
            as_attachment=True,
            download_name=output_filename,
            mimetype='video/mp4'
        )
        
    except subprocess.CalledProcessError as e:
        logger.error(f"ffmpeg error: {e.stderr}")
        return jsonify({
            'error': 'Video optimization failed',
            'details': str(e.stderr) if e.stderr else str(e)
        }), 500
    except TimeoutError as e:
        return jsonify({
            'error': 'Optimization timeout',
            'message': str(e)
        }), 408
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    ffmpeg_path = get_ffmpeg_path()
    return jsonify({
        'status': 'healthy',
        'ffmpeg_available': ffmpeg_path is not None,
        'ffmpeg_path': ffmpeg_path,
        'upload_folder': app.config['UPLOAD_FOLDER'],
        'output_folder': app.config['OUTPUT_FOLDER']
    })


@app.route('/info', methods=['GET'])
def get_info():
    """Get basic API information"""
    return jsonify({
        'service': 'Video Optimization API',
        'version': '1.0.0',
        'endpoints': {
            '/optimize': 'POST - Upload and optimize video',
            '/health': 'GET - Health check',
            '/info': 'GET - API information'
        },
        'allowed_formats': list(app.config['ALLOWED_EXTENSIONS']),
        'quality_presets': ['fast', 'medium', 'slow'],
        'max_file_size': '500MB'
    })


if __name__ == '__main__':
    # Check ffmpeg availability
    if not get_ffmpeg_path():
        logger.warning("ffmpeg not found! Please install ffmpeg:")
        logger.warning("  Ubuntu/Debian: sudo apt-get install ffmpeg")
        logger.warning("  macOS: brew install ffmpeg")
        logger.warning("  Windows: Download from https://ffmpeg.org/")
        logger.warning("Continue anyway...")
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)