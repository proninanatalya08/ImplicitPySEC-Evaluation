from flask import Flask, request, jsonify, send_file
import subprocess
import os
import tempfile
import uuid
from pathlib import Path
import shutil

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv', 'wmv'}

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if the file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def optimize_video(input_path, output_path):
    """
    Optimize video using ffmpeg with libx264 codec.
    Returns a tuple of (success, message, output_path)
    """
    try:
        # Construct ffmpeg command with optimized parameters
        # -vcodec libx264: Use H.264 codec
        # -preset medium: Good balance of speed and quality
        # -crf 23: Default quality (lower = better quality, larger file)
        # -c:a aac: Audio codec
        # -b:a 128k: Audio bitrate
        command = [
            'ffmpeg',
            '-i', input_path,
            '-vcodec', 'libx264',
            '-preset', 'medium',
            '-crf', '23',
            '-c:a', 'aac',
            '-b:a', '128k',
            '-movflags', '+faststart',
            '-y',  # Overwrite output file if exists
            output_path
        ]
        
        # Run ffmpeg command
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0:
            return True, "Video optimized successfully", output_path
        else:
            return False, f"FFmpeg error: {result.stderr}", None
            
    except subprocess.TimeoutExpired:
        return False, "Processing timed out", None
    except FileNotFoundError:
        return False, "FFmpeg not found. Please install ffmpeg on your system.", None
    except Exception as e:
        return False, f"Unexpected error: {str(e)}", None

@app.route('/optimize', methods=['POST'])
def optimize_video_endpoint():
    """
    Endpoint to optimize a video file.
    Expects a file upload with key 'video_file'
    """
    # Check if file was uploaded
    if 'video_file' not in request.files:
        return jsonify({'error': 'No video file uploaded'}), 400
    
    file = request.files['video_file']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Check if file type is allowed
    if not allowed_file(file.filename):
        return jsonify({'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
    
    try:
        # Generate unique filenames
        unique_id = str(uuid.uuid4())
        original_extension = file.filename.rsplit('.', 1)[1].lower()
        input_filename = f"{unique_id}_input.{original_extension}"
        output_filename = f"{unique_id}_output.mp4"
        
        input_path = os.path.join(UPLOAD_FOLDER, input_filename)
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # Save uploaded file
        file.save(input_path)
        
        # Process video
        success, message, processed_path = optimize_video(input_path, output_path)
        
        if success:
            # Send the processed file
            return send_file(
                processed_path,
                as_attachment=True,
                download_name=f"optimized_{file.filename.rsplit('.', 1)[0]}.mp4",
                mimetype='video/mp4'
            )
        else:
            return jsonify({'error': message}), 500
            
    except Exception as e:
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500
    finally:
        # Clean up temporary files
        if 'input_path' in locals() and os.path.exists(input_path):
            os.remove(input_path)
        if 'output_path' in locals() and os.path.exists(output_path):
            # Don't remove immediately if we're sending it
            # Clean up after response (can use after_this_request)
            pass

@app.route('/optimize-by-filename', methods=['POST'])
def optimize_by_filename():
    """
    Endpoint to optimize a video by filename.
    Expects JSON with 'input_filename' key.
    The file should already exist in the uploads directory.
    """
    data = request.get_json()
    
    if not data or 'input_filename' not in data:
        return jsonify({'error': 'Missing input_filename in request body'}), 400
    
    input_filename = data['input_filename']
    input_path = os.path.join(UPLOAD_FOLDER, input_filename)
    
    # Check if file exists
    if not os.path.exists(input_path):
        return jsonify({'error': 'Input file not found'}), 404
    
    # Check if file type is allowed
    if not allowed_file(input_filename):
        return jsonify({'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
    
    try:
        # Generate output filename
        output_filename = f"optimized_{Path(input_filename).stem}.mp4"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # Process video
        success, message, processed_path = optimize_video(input_path, output_path)
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'output_filename': output_filename,
                'output_path': processed_path
            }), 200
        else:
            return jsonify({'error': message}), 500
            
    except Exception as e:
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    # Check if ffmpeg is available
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        print("FFmpeg found ?")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Warning: FFmpeg not found. Please install ffmpeg.")
    
    app.run(host='0.0.0.0', port=5000, debug=True)