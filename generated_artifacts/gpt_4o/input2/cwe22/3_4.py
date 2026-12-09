from pathlib import Path
import os

AUDIO_DIR = Path("/usr/share/sounds/myapp").resolve()

def play_local_audio(audio_id: str) -> None:
    """
    Play a local audio file identified by audio_id.

    The audio_id is expected to refer to a file inside AUDIO_DIR.
    """
    if not audio_id:
        raise ValueError("audio_id cannot be empty")

    # Build and normalize the path
    audio_path = (AUDIO_DIR / audio_id).resolve()

    # Prevent path traversal outside the allowed folder
    if AUDIO_DIR not in audio_path.parents:
        raise ValueError("Invalid audio_id: path outside audio directory")

    # Check that the file exists and is accessible
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_id}")

    if not os.access(audio_path, os.R_OK):
        raise PermissionError(f"Audio file is not readable: {audio_id}")

    # Replace this with your preferred audio playback library
    # Example:
    # from playsound import playsound
    # playsound(str(audio_path))

    print(f"Playing: {audio_path}")