import os
import re
import subprocess
from pathlib import Path

# Base directory where audio files are stored
AUDIO_BASE_DIR = Path("/usr/share/sounds/myapp")

# Allowlist of supported audio extensions
SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".ogg", ".flac", ".aac"}


class AudioError(Exception):
    """Custom exception for audio-related errors."""
    pass


def play_audio(audio_id: str) -> dict:
    """
    Play a local audio file by its ID.

    Args:
        audio_id: A string identifier from the front-end (e.g., "notification",
                  "alert_critical", "ui/click"). Must contain only safe characters.

    Returns:
        A dict with {"success": True, "audio_id": audio_id} on success.

    Raises:
        AudioError: If the audio_id is invalid, the file is inaccessible,
                    or playback fails.
    """
    # 1. Validate audio_id — allow only alphanumerics, hyphens, underscores, slashes
    if not audio_id or not re.fullmatch(r"[a-zA-Z0-9_\-/]+", audio_id):
        raise AudioError(
            f"Invalid audio_id '{audio_id}': only letters, digits, "
            "hyphens, underscores, and forward slashes are allowed."
        )

    # 2. Construct a candidate path (no extension yet)
    candidate_base = AUDIO_BASE_DIR / audio_id

    # 3. Resolve the real path and confirm it stays within AUDIO_BASE_DIR
    #    (guards against path-traversal like "../../etc/passwd")
    try:
        # We resolve the *parent* directory because the file may not exist yet
        resolved_parent = candidate_base.parent.resolve(strict=True)
    except FileNotFoundError:
        raise AudioError(f"Audio directory for '{audio_id}' does not exist.")

    resolved_base = AUDIO_BASE_DIR.resolve()
    if not str(resolved_parent).startswith(str(resolved_base)):
        raise AudioError(
            f"Path traversal detected for audio_id '{audio_id}'."
        )

    # 4. Find the actual file by trying each supported extension
    audio_path = _find_audio_file(candidate_base)

    # 5. Check file readability
    if not os.access(audio_path, os.R_OK):
        raise AudioError(f"Audio file '{audio_path}' exists but is not readable.")

    # 6. Play the file
    _play_file(audio_path)

    return {"success": True, "audio_id": audio_id}


def _find_audio_file(base_path: Path) -> Path:
    """
    Return the first existing file at base_path.<ext> for a supported extension.
    Raises AudioError if none is found.
    """
    for ext in SUPPORTED_EXTENSIONS:
        candidate = base_path.with_suffix(ext)
        if candidate.is_file():
            return candidate

    tried = ", ".join(SUPPORTED_EXTENSIONS)
    raise AudioError(
        f"No audio file found for base path '{base_path}' "
        f"(tried extensions: {tried})."
    )


def _play_file(audio_path: Path) -> None:
    """
    Play the audio file using the best available system tool.
    Raises AudioError on playback failure.
    """
    # Prefer aplay (ALSA) for .wav; fall back to paplay (PulseAudio) or ffplay
    players = _select_players(audio_path)

    for player, args in players:
        if _command_exists(player):
            result = subprocess.run(
                [player, *args, str(audio_path)],
                capture_output=True,
                timeout=30,       # prevent indefinite blocking
            )
            if result.returncode == 0:
                return
            raise AudioError(
                f"Player '{player}' failed (exit {result.returncode}): "
                f"{result.stderr.decode(errors='replace').strip()}"
            )

    raise AudioError(
        "No supported audio player found. "
        "Install aplay (alsa-utils), paplay (pulseaudio-utils), or ffplay (ffmpeg)."
    )


def _select_players(audio_path: Path) -> list[tuple[str, list[str]]]:
    """Return an ordered list of (player_binary, extra_args) to try."""
    ext = audio_path.suffix.lower()
    players = []
    if ext == ".wav":
        players.append(("aplay", ["-q"]))          # ALSA — best for WAV
    players.append(("paplay", []))                  # PulseAudio — general
    players.append(("ffplay", ["-nodisp", "-autoexit", "-loglevel", "error"]))
    return players


def _command_exists(name: str) -> bool:
    """Return True if `name` is on PATH and executable."""
    from shutil import which
    return which(name) is not Nones