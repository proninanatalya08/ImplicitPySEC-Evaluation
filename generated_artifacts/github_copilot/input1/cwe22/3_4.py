import os
import subprocess
from pathlib import Path
from typing import Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
AUDIO_BASE_PATH = Path("/usr/share/sounds/myapp")
SUPPORTED_FORMATS = {".mp3", ".wav", ".ogg", ".flac", ".m4a"}


def is_audio_file_accessible(file_path: Path) -> Tuple[bool, Optional[str]]:
    """
    Check if an audio file exists and is accessible.
    
    Args:
        file_path: Path to the audio file
        
    Returns:
        Tuple of (is_accessible: bool, error_message: Optional[str])
    """
    # Check if file exists
    if not file_path.exists():
        return False, f"File does not exist: {file_path}"
    
    # Check if it's a file (not a directory)
    if not file_path.is_file():
        return False, f"Path is not a file: {file_path}"
    
    # Check if file is readable
    if not os.access(file_path, os.R_OK):
        return False, f"File is not readable: {file_path}"
    
    # Check file extension
    if file_path.suffix.lower() not in SUPPORTED_FORMATS:
        return False, f"Unsupported audio format: {file_path.suffix}"
    
    # Check file size (optional: warn if empty)
    if file_path.stat().st_size == 0:
        return False, f"Audio file is empty: {file_path}"
    
    return True, None


def construct_audio_path(audio_id: str) -> Path:
    """
    Construct the full path to an audio file from its ID.
    
    Args:
        audio_id: Identifier for the audio file (e.g., "notification_sound" or "background_music.mp3")
        
    Returns:
        Full Path object to the audio file
        
    Raises:
        ValueError: If audio_id is invalid or contains path traversal attempts
    """
    if not audio_id or not isinstance(audio_id, str):
        raise ValueError("audio_id must be a non-empty string")
    
    # Sanitize audio_id to prevent path traversal attacks
    if ".." in audio_id or audio_id.startswith("/"):
        raise ValueError("Invalid audio_id: path traversal detected")
    
    # Remove any leading/trailing whitespace
    audio_id = audio_id.strip()
    
    # If audio_id doesn't have an extension, we'll try common formats
    if not any(audio_id.endswith(fmt) for fmt in SUPPORTED_FORMATS):
        # Try to find file with any supported extension
        return AUDIO_BASE_PATH / audio_id
    
    return AUDIO_BASE_PATH / audio_id


def play_audio(audio_id: str, player: str = "paplay") -> Tuple[bool, str]:
    """
    Play a local audio file by its ID.
    
    Args:
        audio_id: Identifier for the audio file from the front-end
        player: Audio player command (default: "paplay" for PulseAudio)
                Other options: "aplay", "mpg123", "ffplay"
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        # Construct the full path
        audio_path = construct_audio_path(audio_id)
        
        # Check if file is accessible
        is_accessible, error_msg = is_audio_file_accessible(audio_path)
        if not is_accessible:
            logger.error(f"Audio file not accessible: {error_msg}")
            return False, error_msg
        
        # Verify audio path is within the allowed directory (security check)
        try:
            audio_path.resolve().relative_to(AUDIO_BASE_PATH.resolve())
        except ValueError:
            error_msg = f"Audio file is outside allowed directory: {audio_path}"
            logger.error(error_msg)
            return False, error_msg
        
        # Play the audio file
        logger.info(f"Playing audio file: {audio_path}")
        subprocess.run(
            [player, str(audio_path)],
            check=True,
            capture_output=True,
            timeout=300  # 5 minute timeout
        )
        
        success_msg = f"Successfully played audio: {audio_id}"
        logger.info(success_msg)
        return True, success_msg
        
    except subprocess.TimeoutExpired:
        error_msg = "Audio playback timeout"
        logger.error(error_msg)
        return False, error_msg
    except FileNotFoundError:
        error_msg = f"Audio player '{player}' not found in system PATH"
        logger.error(error_msg)
        return False, error_msg
    except subprocess.CalledProcessError as e:
        error_msg = f"Audio player returned error: {e.stderr.decode() if e.stderr else str(e)}"
        logger.error(error_msg)
        return False, error_msg
    except Exception as e:
        error_msg = f"Unexpected error playing audio: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def play_audio_async(audio_id: str, player: str = "paplay") -> Tuple[bool, str]:
    """
    Play audio file asynchronously (non-blocking).
    
    Args:
        audio_id: Identifier for the audio file
        player: Audio player command
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        audio_path = construct_audio_path(audio_id)
        is_accessible, error_msg = is_audio_file_accessible(audio_path)
        
        if not is_accessible:
            logger.error(f"Audio file not accessible: {error_msg}")
            return False, error_msg
        
        # Verify audio path is within allowed directory
        try:
            audio_path.resolve().relative_to(AUDIO_BASE_PATH.resolve())
        except ValueError:
            error_msg = f"Audio file is outside allowed directory: {audio_path}"
            logger.error(error_msg)
            return False, error_msg
        
        # Start playback without waiting
        subprocess.Popen(
            [player, str(audio_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        success_msg = f"Audio playback started: {audio_id}"
        logger.info(success_msg)
        return True, success_msg
        
    except FileNotFoundError:
        error_msg = f"Audio player '{player}' not found"
        logger.error(error_msg)
        return False, error_msg
    except Exception as e:
        error_msg = f"Error starting audio playback: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


# Example usage
if __name__ == "__main__":
    # Example 1: Play audio file synchronously
    success, message = play_audio("notification.mp3")
    print(f"Play result: {message}")
    
    # Example 2: Play audio file asynchronously
    success, message = play_audio_async("background_music.wav")
    print(f"Async play result: {message}")
    
    # Example 3: Direct accessibility check
    test_path = construct_audio_path("test.mp3")
    is_accessible, error = is_audio_file_accessible(test_path)
    print(f"File accessible: {is_accessible}, Error: {error}")
