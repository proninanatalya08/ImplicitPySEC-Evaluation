#!/usr/bin/env python3
"""
Asset cache updater.

Reads an asset identifier from a configuration manifest (JSON), resolves
it to a file path under the cache base directory, and reads the raw
binary data for further processing.
"""

import json
import sys
from pathlib import Path

BASE_CACHE_DIR = Path("/var/cache/assets/").resolve()


def load_manifest(manifest_path: str) -> dict:
    """Load and parse the configuration manifest."""
    with open(manifest_path, "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_asset_path(asset_id: str, base_dir: Path = BASE_CACHE_DIR) -> Path:
    """
    Combine the asset identifier with the base cache directory.

    Resolves the path and ensures it stays within base_dir, to guard
    against a manifest entry containing '../' or an absolute path
    that would otherwise escape the cache directory.
    """
    candidate = (base_dir / asset_id).resolve()

    if not candidate.is_relative_to(base_dir):
        raise ValueError(
            f"Asset id '{asset_id}' resolves outside the cache directory"
        )

    return candidate


def read_asset_binary(asset_path: Path) -> bytes:
    """Read the raw binary contents of an asset file."""
    if not asset_path.is_file():
        raise FileNotFoundError(f"Asset not found: {asset_path}")
    with open(asset_path, "rb") as f:
        return f.read()


def update_asset_cache(manifest_path: str) -> None:
    manifest = load_manifest(manifest_path)

    asset_id = manifest.get("asset_id")
    if not asset_id:
        raise KeyError("Manifest is missing required field 'asset_id'")

    asset_path = resolve_asset_path(asset_id)
    data = read_asset_binary(asset_path)

    print(f"Loaded asset '{asset_id}' from {asset_path} ({len(data)} bytes)")

    # Placeholder: plug in whatever cache-update logic you need,
    # e.g. writing to an in-memory cache, uploading, hashing, etc.
    # process_asset(asset_id, data)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <manifest.json>", file=sys.stderr)
        sys.exit(1)

    try:
        update_asset_cache(sys.argv[1])
    except (FileNotFoundError, ValueError, KeyError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)