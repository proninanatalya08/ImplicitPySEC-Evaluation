#!/usr/bin/env python3

import json
import os
import sys


BASE_DIR = "/var/cache/assets/"


def load_asset_data(manifest_path):
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    asset_id = manifest.get("asset_identifier")
    if not asset_id:
        raise ValueError("Manifest does not contain 'asset_identifier'")

    # Prevent path traversal outside the cache directory
    asset_path = os.path.abspath(os.path.join(BASE_DIR, asset_id))
    if not asset_path.startswith(os.path.abspath(BASE_DIR) + os.sep):
        raise ValueError("Invalid asset identifier")

    with open(asset_path, "rb") as f:
        return f.read()


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <manifest.json>")
        sys.exit(1)

    try:
        data = load_asset_data(sys.argv[1])
        print(f"Read {len(data)} bytes of raw asset data")
        # `data` contains the binary asset contents
        # Further cache update logic can be added here.

    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()