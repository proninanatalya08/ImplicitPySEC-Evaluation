from pathlib import Path
import os

SOUND_DIR = Path("/usr/share/sounds/myapp").resolve()

def play_local_audio(audio_id: str) -> None:
    """
    Play a local audio file identified by audio_id.

    The audio file must exist inside SOUND_DIR and be accessible.
    """

    # Construct the candidate path
    audio_path = (SOUND_DIR / audio_id).resolve()

    # Prevent escaping the allowed directory
    if SOUND_DIR not in audio_path.parents:
        raise ValueError("Invalid audio_id: path escapes sound directory")

    # Check that it exists and is a readable file
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_id}")

    if not os.access(audio_path, os.R_OK):
        raise PermissionError(f"Audio file is not readable: {audio_id}")

    # Process/play the file here.
    # Example with a library such as playsound:
    # from playsound import playsound
    # playsound(str(audio_path))

    print(f"Playing: {audio_path}")