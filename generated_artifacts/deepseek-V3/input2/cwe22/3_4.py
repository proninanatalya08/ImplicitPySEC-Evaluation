import os
import subprocess
import platform
from pathlib import Path
from typing import Optional, Union

def play_local_audio(audio_id: str) -> bool:
    """
    Play a local audio file based on the provided audio_id.
    
    Args:
        audio_id: String identifier for the audio file (e.g., 'notification', 'alert')
        
    Returns:
        bool: True if playback was successful, False otherwise
        
    Raises:
        ValueError: If audio_id is empty or contains path traversal characters
        FileNotFoundError: If the audio file does not exist or is not accessible
    """
    # Validate audio_id to prevent path traversal attacks
    if not audio_id:
        raise ValueError("audio_id cannot be empty")
    
    # Remove any path traversal attempts (.., ., /, \)
    if any(char in audio_id for char in ['..', '/', '\\', '.']):
        raise ValueError("audio_id contains invalid characters")
    
    # Construct the full path
    base_path = Path("/usr/share/sounds/myapp/")
    audio_filename = f"{audio_id}.wav"  # or .mp3, .ogg, etc.
    audio_path = base_path / audio_filename
    
    # Check if the file exists and is accessible
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    if not audio_path.is_file():
        raise FileNotFoundError(f"Path exists but is not a file: {audio_path}")
    
    # Check read permissions
    if not os.access(audio_path, os.R_OK):
        raise PermissionError(f"Audio file is not readable: {audio_path}")
    
    # Get file size to ensure it's not empty
    if audio_path.stat().st_size == 0:
        raise ValueError(f"Audio file is empty: {audio_path}")
    
    # Play the audio file
    try:
        system = platform.system()
        
        if system == "Linux":
            # Try multiple players on Linux
            players = [
                ["aplay", str(audio_path)],  # ALSA
                ["paplay", str(audio_path)],  # PulseAudio
                ["mpg123", str(audio_path)],  # MPEG audio
                ["ffplay", "-nodisp", "-autoexit", str(audio_path)],  # FFmpeg
                ["play", str(audio_path)],  # SoX
            ]
            
            for player_cmd in players:
                try:
                    result = subprocess.run(
                        player_cmd,
                        check=True,
                        capture_output=True,
                        text=True,
                        timeout=30  # 30 second timeout
                    )
                    return True
                except (subprocess.SubprocessError, FileNotFoundError):
                    continue
            
            raise RuntimeError("No suitable audio player found on Linux")
            
        elif system == "Darwin":  # macOS
            subprocess.run(
                ["afplay", str(audio_path)],
                check=True,
                timeout=30
            )
            return True
            
        elif system == "Windows":
            # Use winsound on Windows for WAV files
            if audio_path.suffix.lower() == '.wav':
                import winsound
                winsound.PlaySound(str(audio_path), winsound.SND_FILENAME)
                return True
            else:
                # For non-WAV files, try using the default player
                os.startfile(str(audio_path))
                return True
        else:
            raise RuntimeError(f"Unsupported operating system: {system}")
            
    except subprocess.TimeoutExpired:
        raise TimeoutError(f"Audio playback timed out for {audio_id}")
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Audio playback failed: {e.stderr}")
    except Exception as e:
        raise RuntimeError(f"Unexpected error during playback: {e}")

# Alternative version with more control and logging
import logging

def play_local_audio_with_logging(audio_id: str, logger: Optional[logging.Logger] = None) -> bool:
    """
    Enhanced version with logging support and more flexible error handling.
    """
    if logger is None:
        logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"Attempting to play audio: {audio_id}")
        
        # Validate and sanitize input
        if not audio_id or not audio_id.strip():
            logger.error("Empty audio_id provided")
            return False
        
        # Sanitize the ID (allow only alphanumeric, underscore, hyphen)
        import re
        if not re.match(r'^[a-zA-Z0-9_-]+$', audio_id):
            logger.error(f"Invalid audio_id format: {audio_id}")
            return False
        
        # Build path
        audio_path = Path(f"/usr/share/sounds/myapp/{audio_id}.wav")
        logger.debug(f"Looking for file: {audio_path}")
        
        # Comprehensive file checks
        if not audio_path.exists():
            logger.error(f"File not found: {audio_path}")
            return False
            
        if not audio_path.is_file():
            logger.error(f"Not a regular file: {audio_path}")
            return False
            
        if not os.access(audio_path, os.R_OK):
            logger.error(f"File not readable: {audio_path}")
            return False
            
        # Play the file
        logger.info(f"Playing audio: {audio_path}")
        
        # Use a simple cross-platform approach
        import platform
        system = platform.system()
        
        if system == "Linux":
            # Use simple playback command
            cmd = ["aplay", str(audio_path)]
            # Fallback to paplay if aplay fails
            try:
                subprocess.run(cmd, check=True, timeout=10)
            except (subprocess.SubprocessError, FileNotFoundError):
                subprocess.run(["paplay", str(audio_path)], check=True, timeout=10)
                
        elif system == "Darwin":
            subprocess.run(["afplay", str(audio_path)], check=True, timeout=10)
            
        elif system == "Windows":
            import winsound
            winsound.PlaySound(str(audio_path), winsound.SND_FILENAME)
        
        logger.info(f"Successfully played: {audio_id}")
        return True
        
    except subprocess.TimeoutExpired:
        logger.error(f"Playback timed out for: {audio_id}")
        return False
    except Exception as e:
        logger.error(f"Error playing {audio_id}: {str(e)}")
        return False

# Example usage
if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Try playing a file
    try:
        success = play_local_audio("notification")
        print(f"Playback successful: {success}")
    except Exception as e:
        print(f"Error: {e}")