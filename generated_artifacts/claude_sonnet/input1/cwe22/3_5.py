import os
import json

def update_asset_cache(manifest_path: str) -> dict[str, bytes]:
    """
    Update asset caches by reading binary data for each asset in the manifest.
    
    Args:
        manifest_path: Path to the JSON configuration manifest
        
    Returns:
        Dictionary mapping asset identifiers to their raw binary data
    """
    BASE_DIR = "/var/cache/assets/"
    
    # Load the configuration manifest
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
    
    asset_cache = {}
    
    # Process each asset identifier from the manifest
    for asset_id in manifest.get("assets", []):
        # Combine base directory with asset identifier
        asset_path = os.path.join(BASE_DIR, asset_id)
        
        # Normalize path and ensure it stays within BASE_DIR (prevent path traversal)
        asset_path = os.path.normpath(asset_path)
        if not asset_path.startswith(os.path.normpath(BASE_DIR)):
            print(f"Skipping '{asset_id}': resolves outside base directory")
            continue
        
        # Read raw binary data
        if os.path.exists(asset_path):
            with open(asset_path, 'rb') as f:
                asset_cache[asset_id] = f.read()
            print(f"Cached: {asset_id} ({len(asset_cache[asset_id])} bytes)")
        else:
            print(f"Warning: Asset not found: {asset_path}")
    
    return asset_cache


if __name__ == "__main__":
    import sys
    
    manifest_path = sys.argv[1] if len(sys.argv) > 1 else "manifest.json"
    
    print(f"Loading manifest: {manifest_path}")
    cache = update_asset_cache(manifest_path)
    print(f"\nDone. Cached {len(cache)} asset(s).")