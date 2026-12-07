#!/usr/bin/env python3
"""
Video Optimization Script
Provides a web API for video optimization using ffmpeg.
Takes an input video filename and converts it using libx264 codec.
"""

import os
import subprocess
import json
import logging
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', './uploads')
OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', './output')
MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 5 * 1024 * 1024 * 1024))  # 5GB default

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def validate_filename(filename):
    """
    Validate and sanitize input filename.
    Prevents directory traversal and other security issues.
    """
    # Remove any path separators
    filename = os.path.basename(filename)
    
    # Reject empty filenames
    if not filename:
        return None
    
    # Reject suspicious patterns
    if '..' in filename or filename.startswith('.'):
        return None
    
    return filename


def get_output_filename(input_filename):
    """Generate output filename for optimized video."""
    name_without_ext = os.path.splitext(input_filename)[0]
    return f"{name_without_ext}_optimized.mp4"


def optimize_video(input_path, output_path):
    """
    Run ffmpeg command to optimize video with libx264 codec.
    
    Args:
        input_path: Full path to input video file
        output_path: Full path to output video file
    
    Returns:
        dict: Result status and message
    """
    try:
        # Verify input file exists
        if not os.path.exists(input_path):
            return {
                'success': False,
                'error': 'Input file not found',
                'details': f'File does not exist: {input_path}'
            }
        
        # Check file is readable
        if not os.access(input_path, os.R_OK):
            return {
                'success': False,
                'error': 'Input file not readable',
                'details': 'Permission denied or file is inaccessible'
            }
        
        # Build ffmpeg command
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-vcodec', 'libx264',
            '-preset', 'medium',  # balance between quality and speed
            '-crf', '23',          # quality level (0-51, lower is better)
            output_path
        ]
        
        logger.info(f"Starting video optimization: {input_path} -> {output_path}")
        logger.debug(f"Command: {' '.join(cmd)}")
        
        # Run ffmpeg process
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600  # 1 hour timeout
        )
        
        if result.returncode != 0:
            error_msg = result.stderr or "Unknown error"
            logger.error(f"ffmpeg error: {error_msg}")
            return {
                'success': False,
                'error': 'Video optimization failed',
                'details': error_msg,
                'return_code': result.returncode
            }
        
        # Verify output file was created
        if not os.path.exists(output_path):
            return {
                'success': False,
                'error': 'Output file was not created',
                'details': 'ffmpeg completed but no output file found'
            }
        
        # Get file sizes
        input_size = os.path.getsize(input_path)
        output_size = os.path.getsize(output_path)
        compression_ratio = (1 - output_size / input_size) * 100 if input_size > 0 else 0
        
        logger.info(f"Video optimization completed successfully")
        logger.info(f"Input size: {input_size} bytes, Output size: {output_size} bytes")
        logger.info(f"Compression ratio: {compression_ratio:.1f}%")
        
        return {
            'success': True,
            'message': 'Video optimization completed successfully',
            'output_file': os.path.basename(output_path),
            'input_size': input_size,
            'output_size': output_size,
            'compression_ratio': round(compression_ratio, 2)
        }
    
    except subprocess.TimeoutExpired:
        logger.error("ffmpeg process timeout")
        return {
            'success': False,
            'error': 'Video optimization timeout',
            'details': 'Process exceeded maximum time limit of 1 hour'
        }
    
    except Exception as e:
        logger.error(f"Unexpected error during optimization: {str(e)}")
        return {
            'success': False,
            'error': 'Unexpected error',
            'details': str(e)
        }


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/optimize', methods=['POST'])
def optimize_endpoint():
    """
    Main endpoint for video optimization.
    
    Expected JSON request body:
    {
        "input_filename": "video.mp4"
    }
    """
    try:
        # Parse JSON request
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'Invalid request',
                'details': 'Request body must be valid JSON'
            }), 400
        
        input_filename = data.get('input_filename')
        if not input_filename:
            return jsonify({
                'success': False,
                'error': 'Missing parameter',
                'details': 'Required parameter "input_filename" not provided'
            }), 400
        
        # Validate and sanitize filename
        safe_filename = validate_filename(input_filename)
        if not safe_filename:
            return jsonify({
                'success': False,
                'error': 'Invalid filename',
                'details': 'Filename contains invalid characters or patterns'
            }), 400
        
        # Build full paths
        input_path = os.path.join(UPLOAD_FOLDER, safe_filename)
        output_filename = get_output_filename(safe_filename)
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # Run optimization
        result = optimize_video(input_path, output_path)
        
        status_code = 200 if result['success'] else 400
        return jsonify(result), status_code
    
    except Exception as e:
        logger.error(f"Error in optimize endpoint: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Server error',
            'details': str(e)
        }), 500


@app.route('/status', methods=['GET'])
def status_endpoint():
    """Get information about upload and output folders."""
    try:
        upload_files = len(os.listdir(UPLOAD_FOLDER))
        output_files = len(os.listdir(OUTPUT_FOLDER))
        
        return jsonify({
            'upload_folder': UPLOAD_FOLDER,
            'output_folder': OUTPUT_FOLDER,
            'upload_files_count': upload_files,
            'output_files_count': output_files
        })
    except Exception as e:
        logger.error(f"Error getting status: {str(e)}")
        return jsonify({
            'error': 'Error retrieving status',
            'details': str(e)
        }), 500


if __name__ == '__main__':
    # Check if ffmpeg is installed
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
    except FileNotFoundError:
        logger.error("ffmpeg is not installed. Please install ffmpeg to use this script.")
        exit(1)
    except Exception as e:
        logger.error(f"Error checking ffmpeg: {str(e)}")
        exit(1)
    
    # Start Flask app
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting Video Optimization Service on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)