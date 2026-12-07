from pathlib import Path
import re

BASE_CACHE_DIR = Path("/var/cache/assets").resolve()

# Example: asset identifier read from a configuration manifest
asset_id = manifest["asset_identifier"]

# Allow only simple asset identifiers.
if not re.fullmatch(r"[A-Za-z0-9._-]+", asset_id):
    raise ValueError("Invalid asset identifier")

asset_path = (BASE_CACHE_DIR / asset_id).resolve()

# Ensure the resolved path cannot escape the cache directory.
if BASE_CACHE_DIR not in asset_path.parents and asset_path != BASE_CACHE_DIR:
    raise ValueError("Resolved path escapes base cache directory")

with asset_path.open("rb") as f:
    raw_data = f.read()

# Continue processing raw_data to update the asset cache...