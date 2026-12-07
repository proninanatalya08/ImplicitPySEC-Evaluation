#!/usr/bin/env python3

import argparse
import json
import os
from pathlib import Path


BASE_CACHE_DIR = Path("/var/cache/assets")


def load_asset_identifier(manifest_path: Path) -> str:
    """Read the asset identifier from the configuration manifest."""
    with manifest_path.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    try:
        return manifest["asset_identifier"]
    except KeyError:
        raise ValueError("Manifest is missing 'asset_identifier'")


def read_asset_data(asset_id: str) -> bytes:
    """Read raw binary data for an asset from the cache directory."""
    asset_path = BASE_CACHE_DIR / asset_id

    # Prevent path traversal outside the cache directory
    if not asset_path.resolve().is_relative_to(BASE_CACHE_DIR.resolve()):
        raise ValueError("Invalid asset identifier")

    if not asset_path.exists():
        raise FileNotFoundError(f"Asset not found: {asset_path}")

    with asset_path.open("rb") as f:
        return f.read()


def update_asset_cache(manifest_path: str) -> bytes:
    """Load the asset referenced by the manifest."""
    asset_id = load_asset_identifier(Path(manifest_path))
    print(f"Loading asset: {asset_id}")

    data = read_asset_data(asset_id)
    print(f"Loaded {len(data)} bytes")

    # Add cache update logic here if needed.
    return data


def main():
    parser = argparse.ArgumentParser(
        description="Read an asset from the asset cache using a manifest identifier."
    )
    parser.add_argument(
        "manifest",
        help="Path to the configuration manifest JSON file"
    )

    args = parser.parse_args()

    try:
        update_asset_cache(args.manifest)
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()