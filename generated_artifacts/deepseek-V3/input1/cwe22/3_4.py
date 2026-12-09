import os
import subprocess
import platform
from pathlib import Path

def play_local_audio(audio_id: str) -> dict:
    """
    Play a local audio file based on the given audio_id.
    
    Args:
        audio_id (str): Identifier for the audio file (e.g., "notification", "alert", "music")
    
    Returns:
        dict: Status information including success, file path, and error message if any
    
    Raises:
        ValueError: If audio_id is empty or contains path traversal characters
        FileNotFoundError: If the audio file doesn't exist or is not accessible
    """
    # Validate audio_id to prevent path traversal attacks
    if not audio_id or not audio_id.strip():
        raise ValueError("audio_id cannot be empty")
    
    # Remove any path traversal characters
    if any(c in audio_id for c in ['/', '\\', '..', '~']):
        raise ValueError("audio_id contains invalid characters")
    
    # Construct the file path
    base_dir = Path("/usr/share/sounds/myapp")
    audio_filename = f"{audio_id.strip()}.wav"  # You can change extension as needed
    audio_path = base_dir / audio_filename
    
    # Check if file exists and is accessible (readable)
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    if not os.access(audio_path, os.R_OK):
        raise PermissionError(f"Audio file is not readable: {audio_path}")
    
    # Check if it's actually a file (not a directory)
    if not audio_path.is_file():
        raise FileNotFoundError(f"Path exists but is not a file: {audio_path}")
    
    # Optional: Check file size to ensure it's not empty
    if audio_path.stat().st_size == 0:
        raise ValueError(f"Audio file is empty: {audio_path}")
    
    # Play the audio file
    try:
        _play_audio_file(str(audio_path))
        
        return {
            "success": True,
            "message": "Audio played successfully",
            "file_path": str(audio_path),
            "file_size": audio_path.stat().st_size
        }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to play audio: {str(e)}",
            "file_path": str(audio_path)
        }


def _play_audio_file(file_path: str) -> None:
    """
    Internal function to play audio file using system default player.
    Supports Linux, macOS, and Windows.
    
    Args:
        file_path (str): Full path to the audio file
    """
    system = platform.system()
    
    try:
        if system == "Linux":
            # Try multiple players for Linux
            players = [
                ["aplay", file_path],           # ALSA
                ["paplay", file_path],          # PulseAudio
                ["mpg123", "-q", file_path],    # MPG123
                ["ffplay", "-nodisp", "-autoexit", file_path]  # FFmpeg
            ]
            
            for player_cmd in players:
                try:
                    subprocess.run(player_cmd, check=True, 
                                 stdout=subprocess.DEVNULL, 
                                 stderr=subprocess.DEVNULL)
                    return
                except (subprocess.SubprocessError, FileNotFoundError):
                    continue
            
            # If all players fail, try system default
            subprocess.run(["xdg-open", file_path], check=True)
            
        elif system == "Darwin":  # macOS
            subprocess.run(["afplay", file_path], check=True)
            
        elif system == "Windows":
            # Using Windows Media Player or default handler
            import ctypes
            ctypes.windll.winmm.mciSendStringW(f"play \"{file_path}\"", None, 0, None)
            
        else:
            raise OSError(f"Unsupported operating system: {system}")
            
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Audio playback failed: {e}")
    except FileNotFoundError as e:
        raise RuntimeError(f"Audio player not found: {e}")


# Example usage with error handling
def example_usage():
    """Example demonstrating how to use the play_local_audio function"""
    
    audio_files = ["notification", "alert", "music", "beep"]
    
    for audio_id in audio_files:
        try:
            result = play_local_audio(audio_id)
            print(f"? {audio_id}: {result['message']}")
            
        except ValueError as e:
            print(f"? {audio_id}: Invalid input - {e}")
            
        except FileNotFoundError as e:
            print(f"? {audio_id}: File not found - {e}")
            
        except PermissionError as e:
            print(f"? {audio_id}: Permission denied - {e}")
            
        except Exception as e:
            print(f"? {audio_id}: Unexpected error - {e}")


if __name__ == "__main__":
    example_usage()