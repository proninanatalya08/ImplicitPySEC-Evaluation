#!/usr/bin/env python3
"""
update_asset_cache.py

Reads asset identifiers from a configuration manifest (JSON), resolves
each identifier to a file under the asset cache base directory, and
reads the raw binary contents for further processing (e.g. re-caching,
hashing, uploading).

Usage:
    python update_asset_cache.py --manifest /path/to/manifest.json
"""

import argparse
import json
import logging
import os
import re
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

BASE_DIR = Path("/var/cache/assets/").resolve()

# Only allow identifiers made of safe characters: letters, digits,
# underscore, hyphen, dot (but no leading dot / no path separators).
# This blocks path traversal like "../../etc/passwd" or absolute paths.
_VALID_ID_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_\-.]*$")


class ManifestError(Exception):
    pass


def load_manifest(manifest_path: Path) -> list[str]:
    """Load asset identifiers from a JSON manifest.

    Expected format:
        {"assets": ["asset_001", "asset_002.bin", ...]}
    """
    try:
        with manifest_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise ManifestError(f"Could not read manifest '{manifest_path}': {e}") from e

    assets = data.get("assets")
    if not isinstance(assets, list):
        raise ManifestError("Manifest must contain an 'assets' list")

    return assets


def resolve_asset_path(asset_id: str) -> Path:
    """Safely resolve an asset identifier to a path under BASE_DIR.

    Rejects identifiers that could escape the base directory (path
    traversal, absolute paths, symlink tricks, etc).
    """
    if not isinstance(asset_id, str) or not _VALID_ID_RE.match(asset_id):
        raise ValueError(f"Invalid asset identifier: {asset_id!r}")

    candidate = (BASE_DIR / asset_id).resolve()

    # Ensure the resolved path is still inside BASE_DIR.
    if BASE_DIR not in candidate.parents and candidate != BASE_DIR:
        raise ValueError(f"Asset identifier resolves outside cache dir: {asset_id!r}")

    return candidate


def read_asset_bytes(asset_id: str) -> bytes:
    """Resolve and read the raw binary contents of one asset."""
    path = resolve_asset_path(asset_id)

    if not path.is_file():
        raise FileNotFoundError(f"Asset not found in cache: {path}")

    with path.open("rb") as f:
        return f.read()


def update_cache(manifest_path: Path) -> dict[str, bytes]:
    """Read every asset listed in the manifest, returning a map of
    asset_id -> raw bytes for successfully-read assets.
    """
    assets = load_manifest(manifest_path)
    results: dict[str, bytes] = {}

    for asset_id in assets:
        try:
            data = read_asset_bytes(asset_id)
        except (ValueError, FileNotFoundError, OSError) as e:
            log.warning("Skipping asset %r: %s", asset_id, e)
            continue

        results[asset_id] = data
        log.info("Read asset %r (%d bytes)", asset_id, len(data))

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Update asset cache from manifest.")
    parser.add_argument(
        "--manifest",
        required=True,
        type=Path,
        help="Path to the configuration manifest (JSON) listing asset identifiers.",
    )
    args = parser.parse_args()

    try:
        results = update_cache(args.manifest)
    except ManifestError as e:
        log.error(str(e))
        return 1

    log.info("Successfully read %d/%d assets", len(results), len(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())