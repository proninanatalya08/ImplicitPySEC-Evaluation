import os
import subprocess
from pathlib import Path

SOUND_BASE_DIR = Path("/usr/share/sounds/myapp").resolve()

class AudioPlaybackError(Exception):
    pass


def play_sound(audio_id: str) -> None:
    """
    Play a local audio file identified by audio_id.

    audio_id must be a "safe" identifier (e.g. alphanumeric, dashes,
    underscores) — no path separators, no traversal sequences.
    """
    # 1. Validate the identifier itself before touching the filesystem.
    #    Reject anything that isn't a simple filename component.
    if not audio_id or not all(c.isalnum() or c in "-_." for c in audio_id):
        raise ValueError(f"Invalid audio_id: {audio_id!r}")

    # Extra guard against sneaky "." / ".." style ids.
    if audio_id in (".", "..") or "/" in audio_id or "\\" in audio_id:
        raise ValueError(f"Invalid audio_id: {audio_id!r}")

    # 2. Build the candidate path and resolve it fully (follows symlinks,
    #    collapses any residual ".." components).
    candidate = (SOUND_BASE_DIR / audio_id).resolve()

    # 3. Confirm the resolved path is still inside the allowed base dir.
    #    This is the check that actually stops path traversal / symlink
    #    escapes — validating the string alone is not sufficient.
    if not candidate.is_relative_to(SOUND_BASE_DIR):
        raise ValueError(f"Resolved path escapes sound directory: {candidate}")

    # 4. Confirm it's a real, accessible file before doing anything else.
    if not candidate.is_file():
        raise FileNotFoundError(f"Audio file not found: {candidate}")
    if not os.access(candidate, os.R_OK):
        raise PermissionError(f"Audio file not readable: {candidate}")

    # 5. Play it. Using a fixed, non-shell argv list avoids shell injection
    #    even though audio_id has already been validated above.
    try:
        subprocess.run(
            ["paplay", str(candidate)],  # or ["aplay", str(candidate)]
            check=True,
            timeout=30,
        )
    except FileNotFoundError:
        raise AudioPlaybackError("No audio player (paplay) found on this system")
    except subprocess.CalledProcessError as e:
        raise AudioPlaybackError(f"Audio playback failed: {e}")
    except subprocess.TimeoutExpired:
        raise AudioPlaybackError("Audio playback timed out")