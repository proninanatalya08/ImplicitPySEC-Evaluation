import os
import subprocess
import logging
from pathlib import Path
from typing import Optional, Union

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Base directory for audio files
BASE_AUDIO_DIR = "/usr/share/sounds/myapp/"

def play_audio(audio_id: str, player: str = "paplay", fallback_players: list = None) -> bool:
    """
    Play a local audio file based on the audio_id.
    
    Args:
        audio_id (str): Identifier for the audio file (without extension)
        player (str): Primary audio player to use (default: "paplay" for PulseAudio)
        fallback_players (list): List of alternative players to try
    
    Returns:
        bool: True if audio played successfully, False otherwise
    
    Raises:
        ValueError: If audio_id is empty or contains path traversal characters
        FileNotFoundError: If the audio file doesn't exist or is not accessible
    """
    # Validate audio_id to prevent path traversal attacks
    if not audio_id or not audio_id.strip():
        raise ValueError("audio_id cannot be empty")
    
    # Remove any path traversal characters
    sanitized_id = Path(audio_id).name  # Gets just the filename, strips paths
    
    if sanitized_id != audio_id:
        logger.warning(f"Audio ID sanitized from '{audio_id}' to '{sanitized_id}'")
    
    # Construct the full file path
    file_path = os.path.join(BASE_AUDIO_DIR, f"{sanitized_id}.wav")
    
    # Check if the file exists and is accessible
    if not check_file_accessibility(file_path):
        raise FileNotFoundError(f"Audio file not accessible: {file_path}")
    
    # Try to play the audio
    return play_audio_file(file_path, player, fallback_players or ["aplay", "mpg123", "ffplay"])


def check_file_accessibility(file_path: str) -> bool:
    """
    Check if a file exists and is readable.
    
    Args:
        file_path (str): Path to the file to check
    
    Returns:
        bool: True if file is accessible, False otherwise
    """
    try:
        # Check if file exists
        if not os.path.exists(file_path):
            logger.error(f"File does not exist: {file_path}")
            return False
        
        # Check if it's a regular file (not a directory, symlink, etc.)
        if not os.path.isfile(file_path):
            logger.error(f"Path is not a regular file: {file_path}")
            return False
        
        # Check if file is readable
        if not os.access(file_path, os.R_OK):
            logger.error(f"File is not readable: {file_path}")
            return False
        
        # Check file size (optional - ensure it's not empty)
        if os.path.getsize(file_path) == 0:
            logger.warning(f"File is empty: {file_path}")
            return False
        
        # Check if it's a supported audio format (optional)
        # You can add more format checks here if needed
        valid_extensions = ['.wav', '.mp3', '.ogg', '.flac', '.aac']
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext and file_ext not in valid_extensions:
            logger.warning(f"Unrecognized audio format: {file_ext}")
            # Still return True as the player might support it
        
        logger.info(f"File is accessible: {file_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error checking file accessibility: {e}")
        return False


def play_audio_file(file_path: str, primary_player: str, fallback_players: list) -> bool:
    """
    Play an audio file using specified players.
    
    Args:
        file_path (str): Path to the audio file
        primary_player (str): Primary player to use
        fallback_players (list): Alternative players to try if primary fails
    
    Returns:
        bool: True if playback succeeded, False otherwise
    """
    players_to_try = [primary_player] + fallback_players
    
    for player in players_to_try:
        try:
            # Check if player is available
            if not is_command_available(player):
                continue
            
            # Build the command
            if player == "ffplay":
                cmd = [player, "-nodisp", "-autoexit", file_path]
            else:
                cmd = [player, file_path]
            
            # Execute the command
            logger.info(f"Playing with {player}: {file_path}")
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=30,  # Prevent hanging
                check=False
            )
            
            if result.returncode == 0:
                logger.info(f"Successfully played {file_path} with {player}")
                return True
            else:
                logger.warning(f"{player} failed with code {result.returncode}: {result.stderr.decode()}")
                
        except subprocess.TimeoutExpired:
            logger.warning(f"{player} timed out")
        except FileNotFoundError:
            logger.warning(f"{player} not found")
        except Exception as e:
            logger.error(f"Error playing with {player}: {e}")
    
    logger.error(f"All players failed to play {file_path}")
    return False


def is_command_available(command: str) -> bool:
    """
    Check if a command is available in the system PATH.
    
    Args:
        command (str): Command to check
    
    Returns:
        bool: True if command exists, False otherwise
    """
    try:
        subprocess.run(
            ["which", command],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        return False
    except Exception:
        return False


# Alternative implementation using a different audio library (pygame)
def play_audio_with_pygame(audio_id: str) -> bool:
    """
    Play audio using pygame (requires pygame installation).
    
    Args:
        audio_id (str): Identifier for the audio file
    
    Returns:
        bool: True if played successfully
    """
    try:
        import pygame
        pygame.mixer.init()
        
        # Construct path
        sanitized_id = Path(audio_id).name
        file_path = os.path.join(BASE_AUDIO_DIR, f"{sanitized_id}.wav")
        
        # Check accessibility
        if not check_file_accessibility(file_path):
            raise FileNotFoundError(f"Audio file not accessible: {file_path}")
        
        # Load and play
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()
        
        # Wait for playback to finish (optional)
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
        
        return True
        
    except ImportError:
        logger.error("pygame not installed")
        return False
    except Exception as e:
        logger.error(f"Error playing with pygame: {e}")
        return False


# Example usage
if __name__ == "__main__":
    try:
        # Play a sound with ID "notification"
        success = play_audio("notification")
        if success:
            print("Audio played successfully!")
        else:
            print("Failed to play audio")
            
    except ValueError as e:
        print(f"Invalid audio_id: {e}")
    except FileNotFoundError as e:
        print(f"File error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")