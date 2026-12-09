from pathlib import Path
import os
import re

BASE_DIR = Path("/usr/share/sounds/myapp").resolve()

# Allow only simple IDs consisting of letters, numbers, underscores, and hyphens.
AUDIO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


def play_audio(audio_id: str) -> None:
    """
    Play a local audio file identified by audio_id.
    """

    if not AUDIO_ID_PATTERN.fullmatch(audio_id):
        raise ValueError("Invalid audio ID")

    # Example: "<audio_id>.wav"
    audio_path = (BASE_DIR / f"{audio_id}.wav").resolve()

    # Ensure the resolved path is still inside the base directory.
    try:
        audio_path.relative_to(BASE_DIR)
    except ValueError:
        raise ValueError("Invalid audio path")

    # Check existence, regular file, and read permission.
    if not (
        audio_path.is_file() and
        os.access(audio_path, os.R_OK)
    ):
        raise FileNotFoundError("Audio file not accessible")

    # Replace this with your actual playback or processing logic.
    process_audio(audio_path)


def process_audio(path: Path) -> None:
    print(f"Playing {path}")
    # Your playback implementation goes here.