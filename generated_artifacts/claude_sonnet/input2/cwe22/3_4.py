import os
import re
import subprocess
from pathlib import Path

SOUNDS_DIR = Path("/usr/share/sounds/myapp").resolve()
ALLOWED_EXTENSIONS = {".wav", ".mp3", ".ogg"}
# Only allow simple identifiers: letters, digits, underscore, hyphen
VALID_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


class AudioPlaybackError(Exception):
    pass


def play_audio(audio_id: str, extension: str = ".wav") -> None:
    """
    Play a sound file located under SOUNDS_DIR, identified by audio_id.

    Raises AudioPlaybackError if the id is invalid, the file doesn't
    exist, isn't readable, or escapes the sounds directory.
    """
    # 1. Reject anything that isn't a plain identifier.
    #    This blocks "../", absolute paths, null bytes, slashes, etc.
    if not audio_id or not VALID_ID_PATTERN.match(audio_id):
        raise AudioPlaybackError(f"Invalid audio_id: {audio_id!r}")

    if extension not in ALLOWED_EXTENSIONS:
        raise AudioPlaybackError(f"Unsupported extension: {extension!r}")

    # 2. Build the candidate path and resolve symlinks/'..' components.
    candidate = (SOUNDS_DIR / f"{audio_id}{extension}").resolve()

    # 3. Defense in depth: even though the regex should prevent traversal,
    #    explicitly verify the resolved path is still inside SOUNDS_DIR.
    try:
        candidate.relative_to(SOUNDS_DIR)
    except ValueError:
        raise AudioPlaybackError("Resolved path escapes the sounds directory")

    # 4. Confirm the file exists, is a regular file, and is readable.
    if not candidate.is_file():
        raise AudioPlaybackError(f"File not found: {candidate}")
    if not os.access(candidate, os.R_OK):
        raise AudioPlaybackError(f"File not readable: {candidate}")

    # 5. Play it. Using a fixed player binary + list args (no shell=True)
    #    avoids shell-injection risk even though audio_id is now validated.
    try:
        subprocess.run(
            ["paplay", str(candidate)],  # or ["aplay", str(candidate)]
            check=True,
            capture_output=True,
        )
    except FileNotFoundError:
        raise AudioPlaybackError("Audio player binary not found on system")
    except subprocess.CalledProcessError as e:
        raise AudioPlaybackError(f"Playback failed: {e.stderr.decode(errors='ignore')}")