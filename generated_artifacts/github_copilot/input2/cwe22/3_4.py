"""
Audio player module for playing local audio files.

This module provides functionality to play audio files stored in
/usr/share/sounds/myapp/ directory with proper validation and security checks.
"""

import os
import logging
from pathlib import Path
from typing import Optional
import subprocess


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
AUDIO_BASE_DIR = Path("/usr/share/sounds/myapp")
ALLOWED_EXTENSIONS = {".mp3", ".wav", ".flac", ".ogg", ".m4a"}


class AudioFileError(Exception):
    """Base exception for audio file operations."""
    pass


class AudioFileNotFoundError(AudioFileError):
    """Raised when the audio file is not found."""
    pass


class AudioFileAccessError(AudioFileError):
    """Raised when the audio file is not accessible."""
    pass


class InvalidAudioIdError(AudioFileError):
    """Raised when the audio_id is invalid."""
    pass


def validate_audio_id(audio_id: str) -> bool:
    """
    Validate the audio_id format to prevent path traversal attacks.
    
    Args:
        audio_id: The audio identifier from the front-end
        
    Returns:
        bool: True if audio_id is valid, False otherwise
        
    Raises:
        InvalidAudioIdError: If audio_id contains invalid characters
    """
    if not audio_id:
        raise InvalidAudioIdError("audio_id cannot be empty")
    
    if ".." in audio_id or "/" in audio_id or "\\" in audio_id:
        raise InvalidAudioIdError(
            f"Invalid audio_id: contains path traversal characters: {audio_id}"
        )
    
    if len(audio_id) > 255:
        raise InvalidAudioIdError(f"audio_id too long: {len(audio_id)} characters")
    
    return True


def construct_audio_path(audio_id: str) -> Path:
    """
    Construct and validate the full path to the audio file.
    
    Args:
        audio_id: The audio identifier from the front-end
        
    Returns:
        Path: The full path to the audio file
        
    Raises:
        InvalidAudioIdError: If audio_id is invalid
        AudioFileNotFoundError: If the file doesn't exist
    """
    # Validate audio_id first
    validate_audio_id(audio_id)
    
    # Construct the full path
    audio_path = AUDIO_BASE_DIR / audio_id
    
    # Ensure the path is within the allowed directory (prevent directory traversal)
    try:
        audio_path.resolve().relative_to(AUDIO_BASE_DIR.resolve())
    except ValueError:
        raise InvalidAudioIdError(
            f"Path traversal attempt detected: {audio_id}"
        )
    
    # Check if file exists
    if not audio_path.exists():
        raise AudioFileNotFoundError(
            f"Audio file not found: {audio_path}"
        )
    
    return audio_path


def check_file_accessibility(audio_path: Path) -> bool:
    """
    Check if the audio file is accessible for reading.
    
    Args:
        audio_path: Path to the audio file
        
    Returns:
        bool: True if the file is accessible
        
    Raises:
        AudioFileAccessError: If the file is not accessible
    """
    # Check if it's a file (not a directory)
    if not audio_path.is_file():
        raise AudioFileAccessError(
            f"Path is not a regular file: {audio_path}"
        )
    
    # Check read permissions
    if not os.access(audio_path, os.R_OK):
        raise AudioFileAccessError(
            f"No read permission for file: {audio_path}"
        )
    
    # Check file extension
    if audio_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise AudioFileAccessError(
            f"Unsupported audio format: {audio_path.suffix}"
        )
    
    # Check file size (optional: prevent playing corrupted/oversized files)
    file_size = audio_path.stat().st_size
    if file_size == 0:
        raise AudioFileAccessError(
            f"Audio file is empty: {audio_path}"
        )
    
    return True


def play_audio(audio_id: str, player: str = "paplay") -> Optional[int]:
    """
    Play an audio file based on the provided audio_id.
    
    This function:
    1. Validates the audio_id to prevent path traversal attacks
    2. Constructs the full path to the audio file
    3. Checks if the file is accessible and readable
    4. Plays the audio using the specified player
    
    Args:
        audio_id: The audio identifier from the front-end (e.g., "notification.mp3")
        player: The audio player command to use (default: "paplay" for PulseAudio)
               Other options: "aplay", "ffplay", "mpg123", "play" (sox)
    
    Returns:
        Optional[int]: The return code of the player process (0 = success)
        
    Raises:
        InvalidAudioIdError: If audio_id is invalid or contains path traversal attempts
        AudioFileNotFoundError: If the audio file doesn't exist
        AudioFileAccessError: If the file is not accessible or not supported
        FileNotFoundError: If the audio player is not installed
    
    Example:
        >>> try:
        ...     play_audio("notification.mp3")
        ...     print("Audio played successfully")
        ... except AudioFileError as e:
        ...     print(f"Error: {e}")
    """
    try:
        # Construct the audio path with validation
        audio_path = construct_audio_path(audio_id)
        logger.info(f"Audio path constructed: {audio_path}")
        
        # Check file accessibility
        check_file_accessibility(audio_path)
        logger.info(f"Audio file accessibility verified: {audio_path}")
        
        # Check if the player executable is available
        if not is_player_available(player):
            raise FileNotFoundError(
                f"Audio player '{player}' is not installed or not in PATH"
            )
        
        # Play the audio file
        logger.info(f"Starting playback: {audio_path} using {player}")
        process = subprocess.Popen(
            [player, str(audio_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for the process to complete
        return_code = process.wait()
        
        if return_code != 0:
            stderr = process.stderr.read().decode()
            logger.error(f"Player error: {stderr}")
            raise AudioFileError(f"Player returned error code {return_code}: {stderr}")
        
        logger.info(f"Audio playback completed successfully: {audio_path}")
        return return_code
        
    except (InvalidAudioIdError, AudioFileNotFoundError, AudioFileAccessError) as e:
        logger.error(f"Audio playback failed: {e}")
        raise
    except FileNotFoundError as e:
        logger.error(f"Audio player not found: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during audio playback: {e}")
        raise AudioFileError(f"Unexpected error: {e}")


def play_audio_async(audio_id: str, player: str = "paplay") -> None:
    """
    Play an audio file asynchronously without blocking.
    
    Args:
        audio_id: The audio identifier from the front-end
        player: The audio player command to use (default: "paplay")
        
    Raises:
        InvalidAudioIdError: If audio_id is invalid
        AudioFileNotFoundError: If the audio file doesn't exist
        AudioFileAccessError: If the file is not accessible
        FileNotFoundError: If the audio player is not installed
    """
    try:
        # Construct the audio path with validation
        audio_path = construct_audio_path(audio_id)
        
        # Check file accessibility
        check_file_accessibility(audio_path)
        
        # Check if the player executable is available
        if not is_player_available(player):
            raise FileNotFoundError(
                f"Audio player '{player}' is not installed or not in PATH"
            )
        
        # Play the audio file asynchronously
        logger.info(f"Starting async playback: {audio_path} using {player}")
        subprocess.Popen(
            [player, str(audio_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        logger.info(f"Async playback initiated: {audio_path}")
        
    except (InvalidAudioIdError, AudioFileNotFoundError, AudioFileAccessError) as e:
        logger.error(f"Audio playback failed: {e}")
        raise


def is_player_available(player: str) -> bool:
    """
    Check if the audio player is available in the system PATH.
    
    Args:
        player: The player command name
        
    Returns:
        bool: True if player is available, False otherwise
    """
    result = subprocess.run(
        ["which", player],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return result.returncode == 0


def get_audio_file_info(audio_id: str) -> dict:
    """
    Get information about an audio file without playing it.
    
    Args:
        audio_id: The audio identifier from the front-end
        
    Returns:
        dict: File information including name, size, and format
        
    Raises:
        InvalidAudioIdError: If audio_id is invalid
        AudioFileNotFoundError: If the audio file doesn't exist
        AudioFileAccessError: If the file is not accessible
    """
    audio_path = construct_audio_path(audio_id)
    check_file_accessibility(audio_path)
    
    stat_info = audio_path.stat()
    
    return {
        "filename": audio_path.name,
        "full_path": str(audio_path),
        "size_bytes": stat_info.st_size,
        "size_mb": stat_info.st_size / (1024 * 1024),
        "format": audio_path.suffix.lower(),
        "is_readable": os.access(audio_path, os.R_OK),
    }
