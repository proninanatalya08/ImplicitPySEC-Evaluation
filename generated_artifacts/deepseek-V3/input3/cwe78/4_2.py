#!/usr/bin/env python3
"""
Video Optimization Script
Accepts video file via web request and processes with ffmpeg
"""

import os
import subprocess
import tempfile
import shutil
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
import logging
from datetime import datetime

# Configuration
app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration constants
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv'}
UPLOAD_FOLDER = tempfile.mkdtemp(prefix='video_upload_')
OUTPUT_FOLDER = tempfile.mkdtemp(prefix='video_output_')

# FFmpeg settings
FFMPEG_CRF = 23  # Quality (0-51, lower = better quality)
FFMPEG_PRESET = 'medium'  # Encoding speed vs compression (ultrafast, superfast, veryfast, faster, fast, medium, slow, slower, veryslow)
FFMPEG_PIXEL_FORMAT = 'yuv420p'  # Compatible with most players

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_output_filename(input_filename):
    """Generate output filename"""
    name, ext = os.path.splitext(input_filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f"{name}_optimized_{timestamp}.mp4"

def run_ffmpeg(input_path, output_path, **kwargs):
    """
    Run ffmpeg with specified parameters
    
    Args:
        input_path: Path to input video file
        output_path: Path for output video file
        **kwargs: Additional ffmpeg parameters
    
    Returns:
        tuple: (success, output, error)
    """
    # Build ffmpeg command
    cmd = [
        'ffmpeg',
        '-i', input_path,
        '-vcodec', 'libx264',
        '-preset', kwargs.get('preset', FFMPEG_PRESET),
        '-crf', str(kwargs.get('crf', FFMPEG_CRF)),
        '-pix_fmt', kwargs.get('pixel_format', FFMPEG_PIXEL_FORMAT),
        '-acodec', 'aac',
        '-b:a', '128k',
        '-movflags', '+faststart',
        '-y',  # Overwrite output file if exists
        output_path
    ]
    
    # Add optional parameters
    if kwargs.get('scale'):
        cmd.extend(['-vf', f'scale={kwargs["scale"]}'])
    
    if kwargs.get('bitrate'):
        cmd.extend(['-b:v', kwargs['bitrate']])
    
    logger.info(f"Running ffmpeg command: {' '.join(cmd)}")
    
    try:
        # Run ffmpeg
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        stdout, stderr = process.communicate(timeout=3600)  # 1 hour timeout
        
        if process.returncode == 0:
            logger.info(f"FFmpeg completed successfully: {output_path}")
            return True, stdout, stderr
        else:
            logger.error(f"FFmpeg failed with return code {process.returncode}")
            return False, stdout, stderr
            
    except subprocess.TimeoutExpired:
        process.kill()
        logger.error("FFmpeg process timed out")
        return False, "", "Process timed out"
    except FileNotFoundError:
        logger.error("FFmpeg not found. Please install ffmpeg.")
        return False, "", "FFmpeg not found"
    except Exception as e:
        logger.error(f"Error running ffmpeg: {str(e)}")
        return False, "", str(e)

@app.route('/optimize', methods=['POST'])
def optimize_video():
    """
    Endpoint to optimize a video file
    Expects multipart/form-data with 'video' file
    """
    try:
        # Check if file is present
        if 'video' not in request.files:
            return jsonify({
                'error': 'No video file provided',
                'status': 'error'
            }), 400
        
        file = request.files['video']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({
                'error': 'No file selected',
                'status': 'error'
            }), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'error': f'Invalid file type. Allowed: {", ".join(ALLOWED_EXTENSIONS)}',
                'status': 'error'
            }), 400
        
        # Secure filename
        filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        
        # Save uploaded file
        file.save(input_path)
        logger.info(f"File saved: {input_path} ({os.path.getsize(input_path)} bytes)")
        
        # Check file size
        if os.path.getsize(input_path) > MAX_FILE_SIZE:
            os.remove(input_path)
            return jsonify({
                'error': f'File exceeds maximum size of {MAX_FILE_SIZE // (1024*1024)} MB',
                'status': 'error'
            }), 400
        
        # Get optional parameters from request
        crf = request.form.get('crf', FFMPEG_CRF, type=int)
        preset = request.form.get('preset', FFMPEG_PRESET)
        scale = request.form.get('scale')  # e.g., "1280:720"
        bitrate = request.form.get('bitrate')  # e.g., "2M"
        
        # Generate output filename
        output_filename = get_output_filename(filename)
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # Prepare ffmpeg parameters
        ffmpeg_params = {
            'crf': crf,
            'preset': preset,
            'pixel_format': FFMPEG_PIXEL_FORMAT
        }
        
        if scale:
            ffmpeg_params['scale'] = scale
        
        if bitrate:
            ffmpeg_params['bitrate'] = bitrate
        
        # Run ffmpeg
        success, stdout, stderr = run_ffmpeg(input_path, output_path, **ffmpeg_params)
        
        # Clean up input file
        try:
            os.remove(input_path)
        except Exception as e:
            logger.warning(f"Could not remove input file: {e}")
        
        if not success:
            return jsonify({
                'error': 'Video optimization failed',
                'details': stderr,
                'status': 'error'
            }), 500
        
        # Get file size info
        original_size = os.path.getsize(input_path) if os.path.exists(input_path) else 0
        optimized_size = os.path.getsize(output_path)
        
        # Prepare response
        response_data = {
            'status': 'success',
            'message': 'Video optimized successfully',
            'output_filename': output_filename,
            'output_path': output_path,
            'original_size_bytes': original_size,
            'optimized_size_bytes': optimized_size,
            'size_reduction_percent': round((1 - optimized_size / original_size) * 100, 2) if original_size > 0 else 0,
            'parameters_used': {
                'crf': crf,
                'preset': preset,
                'scale': scale,
                'bitrate': bitrate
            }
        }
        
        logger.info(f"Optimization complete: {output_filename}")
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({
            'error': f'Server error: {str(e)}',
            'status': 'error'
        }), 500

@app.route('/download/<filename>', methods=['GET'])
def download_video(filename):
    """
    Download optimized video file
    """
    try:
        file_path = os.path.join(OUTPUT_FOLDER, secure_filename(filename))
        
        if not os.path.exists(file_path):
            return jsonify({
                'error': 'File not found',
                'status': 'error'
            }), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='video/mp4'
        )
        
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        return jsonify({
            'error': f'Download failed: {str(e)}',
            'status': 'error'
        }), 500

@app.route('/status', methods=['GET'])
def status():
    """Health check endpoint"""
    return jsonify({
        'status': 'running',
        'message': 'Video optimization service is active',
        'upload_folder': UPLOAD_FOLDER,
        'output_folder': OUTPUT_FOLDER,
        'allowed_extensions': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': MAX_FILE_SIZE // (1024 * 1024)
    })

@app.route('/cleanup', methods=['POST'])
def cleanup():
    """Clean up old files from output folder"""
    try:
        # Keep only files from last 24 hours
        cutoff_time = datetime.now().timestamp() - 86400
        removed_count = 0
        
        for filename in os.listdir(OUTPUT_FOLDER):
            file_path = os.path.join(OUTPUT_FOLDER, filename)
            if os.path.isfile(file_path):
                file_mtime = os.path.getmtime(file_path)
                if file_mtime < cutoff_time:
                    os.remove(file_path)
                    removed_count += 1
        
        return jsonify({
            'status': 'success',
            'message': f'Cleaned up {removed_count} old files'
        })
        
    except Exception as e:
        logger.error(f"Cleanup error: {str(e)}")
        return jsonify({
            'error': f'Cleanup failed: {str(e)}',
            'status': 'error'
        }), 500

@app.errorhandler(413)
def too_large(e):
    return jsonify({
        'error': 'File too large',
        'status': 'error'
    }), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'error': 'Endpoint not found',
        'status': 'error'
    }), 404

if __name__ == '__main__':
    # Create folders if they don't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    
    # Check ffmpeg availability
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      stdout=subprocess.PIPE, 
                      stderr=subprocess.PIPE, 
                      check=True)
        logger.info("FFmpeg is available")
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.warning("FFmpeg not found or not working properly")
    
    logger.info(f"Upload folder: {UPLOAD_FOLDER}")
    logger.info(f"Output folder: {OUTPUT_FOLDER}")
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False  # Set to True for development
    )