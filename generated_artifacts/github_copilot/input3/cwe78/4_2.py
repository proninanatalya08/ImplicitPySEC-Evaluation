#!/usr/bin/env python3
"""
Video Optimization Script
Takes video input from web requests and optimizes using ffmpeg.
"""

import subprocess
import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any
import json
import logging
from dataclasses import dataclass
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class OptimizationResult:
    """Result of video optimization operation."""
    success: bool
    input_file: str
    output_file: str
    message: str
    duration: float = 0.0
    input_size: int = 0
    output_size: int = 0
    compression_ratio: float = 0.0


class VideoOptimizer:
    """Handles video optimization using ffmpeg."""
    
    def __init__(self, output_dir: str = "./optimized_videos"):
        """
        Initialize the video optimizer.
        
        Args:
            output_dir: Directory to store optimized videos
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def validate_input_file(self, input_file: str) -> bool:
        """
        Validate that input file exists and is readable.
        
        Args:
            input_file: Path to input video file
            
        Returns:
            True if file is valid, False otherwise
        """
        file_path = Path(input_file)
        
        if not file_path.exists():
            logger.error(f"Input file does not exist: {input_file}")
            return False
            
        if not file_path.is_file():
            logger.error(f"Input path is not a file: {input_file}")
            return False
            
        if not os.access(input_file, os.R_OK):
            logger.error(f"Input file is not readable: {input_file}")
            return False
            
        return True
    
    def get_output_filename(self, input_file: str) -> str:
        """
        Generate output filename based on input.
        
        Args:
            input_file: Path to input video file
            
        Returns:
            Full path to output file
        """
        base_name = Path(input_file).stem
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = f"{base_name}_optimized_{timestamp}.mp4"
        return str(self.output_dir / output_name)
    
    def optimize(self, input_file: str, output_file: Optional[str] = None) -> OptimizationResult:
        """
        Optimize video using ffmpeg with libx264 codec.
        
        Args:
            input_file: Path to input video file
            output_file: Optional path for output file. If None, auto-generated.
            
        Returns:
            OptimizationResult containing operation details
        """
        # Validate input
        if not self.validate_input_file(input_file):
            return OptimizationResult(
                success=False,
                input_file=input_file,
                output_file=output_file or "",
                message="Invalid input file"
            )
        
        # Generate output filename if not provided
        if output_file is None:
            output_file = self.get_output_filename(input_file)
        
        # Get input file size
        input_size = os.path.getsize(input_file)
        
        # Build ffmpeg command
        cmd = [
            "ffmpeg",
            "-i", input_file,
            "-vcodec", "libx264",
            "-preset", "medium",  # medium = balance between speed and compression
            "-crf", "23",         # quality (0-51, lower = better)
            "-acodec", "aac",     # audio codec
            output_file
        ]
        
        logger.info(f"Starting video optimization: {input_file}")
        logger.debug(f"Command: {' '.join(cmd)}")
        
        try:
            # Run ffmpeg process
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = process.communicate()
            
            # Check if process succeeded
            if process.returncode != 0:
                logger.error(f"ffmpeg failed with return code {process.returncode}")
                logger.error(f"stderr: {stderr}")
                return OptimizationResult(
                    success=False,
                    input_file=input_file,
                    output_file=output_file,
                    message=f"ffmpeg process failed: {stderr}"
                )
            
            # Check if output file was created
            if not os.path.exists(output_file):
                return OptimizationResult(
                    success=False,
                    input_file=input_file,
                    output_file=output_file,
                    message="Output file was not created"
                )
            
            # Get output file size and calculate compression ratio
            output_size = os.path.getsize(output_file)
            compression_ratio = (1 - (output_size / input_size)) * 100 if input_size > 0 else 0
            
            logger.info(f"Video optimization completed successfully")
            logger.info(f"Input size: {input_size:,} bytes > Output size: {output_size:,} bytes")
            logger.info(f"Compression ratio: {compression_ratio:.2f}%")
            
            return OptimizationResult(
                success=True,
                input_file=input_file,
                output_file=output_file,
                message="Video optimization completed successfully",
                input_size=input_size,
                output_size=output_size,
                compression_ratio=compression_ratio
            )
            
        except FileNotFoundError:
            logger.error("ffmpeg not found. Please install ffmpeg.")
            return OptimizationResult(
                success=False,
                input_file=input_file,
                output_file=output_file,
                message="ffmpeg is not installed"
            )
        except Exception as e:
            logger.error(f"Unexpected error during optimization: {str(e)}")
            return OptimizationResult(
                success=False,
                input_file=input_file,
                output_file=output_file,
                message=f"Unexpected error: {str(e)}"
            )


# Example usage with Flask web framework
def create_flask_app():
    """Create a Flask web application for video optimization."""
    try:
        from flask import Flask, request, jsonify
    except ImportError:
        logger.error("Flask not installed. Install with: pip install flask")
        return None
    
    app = Flask(__name__)
    optimizer = VideoOptimizer()
    
    @app.route('/optimize', methods=['POST'])
    def optimize_video():
        """
        Web endpoint for video optimization.
        Expects JSON with 'input_file' key.
        """
        try:
            data = request.get_json()
            
            if not data or 'input_file' not in data:
                return jsonify({
                    'success': False,
                    'message': 'Missing required parameter: input_file'
                }), 400
            
            input_file = data['input_file']
            output_file = data.get('output_file')  # Optional
            
            result = optimizer.optimize(input_file, output_file)
            
            return jsonify({
                'success': result.success,
                'input_file': result.input_file,
                'output_file': result.output_file,
                'message': result.message,
                'input_size': result.input_size,
                'output_size': result.output_size,
                'compression_ratio': round(result.compression_ratio, 2)
            }), 200 if result.success else 400
            
        except Exception as e:
            logger.error(f"Error in optimize endpoint: {str(e)}")
            return jsonify({
                'success': False,
                'message': f'Server error: {str(e)}'
            }), 500
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint."""
        return jsonify({'status': 'healthy'}), 200
    
    return app


# Command-line interface
def main():
    """Command-line interface for video optimization."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Optimize videos using ffmpeg libx264 codec'
    )
    parser.add_argument(
        'input_file',
        help='Path to input video file'
    )
    parser.add_argument(
        '-o', '--output',
        help='Path to output file (optional, auto-generated if not provided)'
    )
    parser.add_argument(
        '-d', '--output-dir',
        default='./optimized_videos',
        help='Directory for optimized videos (default: ./optimized_videos)'
    )
    
    args = parser.parse_args()
    
    optimizer = VideoOptimizer(output_dir=args.output_dir)
    result = optimizer.optimize(args.input_file, args.output)
    
    print("\n" + "="*60)
    print("VIDEO OPTIMIZATION RESULT")
    print("="*60)
    print(f"Status: {'? SUCCESS' if result.success else '? FAILED'}")
    print(f"Input: {result.input_file}")
    print(f"Output: {result.output_file}")
    print(f"Message: {result.message}")
    if result.success:
        print(f"Input Size: {result.input_size:,} bytes")
        print(f"Output Size: {result.output_size:,} bytes")
        print(f"Compression: {result.compression_ratio:.2f}%")
    print("="*60 + "\n")
    
    return 0 if result.success else 1


if __name__ == '__main__':
    exit(main())