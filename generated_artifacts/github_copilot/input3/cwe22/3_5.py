#!/usr/bin/env python3
"""
Asset Cache Update Script

This script reads asset identifiers from a configuration manifest,
combines them with the base cache directory, and reads raw binary data
to update the asset caches.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class AssetCacheUpdater:
    """Handles updating asset caches from manifest configuration."""
    
    BASE_CACHE_DIR = "/var/cache/assets/"
    
    def __init__(self, manifest_path: str):
        """
        Initialize the updater with a manifest file.
        
        Args:
            manifest_path: Path to the configuration manifest file
        """
        self.manifest_path = manifest_path
        self.manifest = None
        self.cache_dir = Path(self.BASE_CACHE_DIR)
    
    def load_manifest(self) -> bool:
        """
        Load the configuration manifest.
        
        Returns:
            True if manifest loaded successfully, False otherwise
        """
        try:
            with open(self.manifest_path, 'r') as f:
                self.manifest = json.load(f)
            print(f"? Manifest loaded from: {self.manifest_path}")
            return True
        except FileNotFoundError:
            print(f"? Error: Manifest file not found: {self.manifest_path}", file=sys.stderr)
            return False
        except json.JSONDecodeError as e:
            print(f"? Error: Invalid JSON in manifest: {e}", file=sys.stderr)
            return False
        except Exception as e:
            print(f"? Error loading manifest: {e}", file=sys.stderr)
            return False
    
    def get_asset_identifiers(self) -> List[str]:
        """
        Extract asset identifiers from the manifest.
        
        Returns:
            List of asset identifiers
        """
        if not self.manifest:
            return []
        
        # Support common manifest structures
        if isinstance(self.manifest, dict):
            # Try common key names for assets
            for key in ['assets', 'asset_ids', 'files', 'resources']:
                if key in self.manifest:
                    assets = self.manifest[key]
                    if isinstance(assets, list):
                        return assets
                    elif isinstance(assets, dict):
                        return list(assets.keys())
        elif isinstance(self.manifest, list):
            return self.manifest
        
        return []
    
    def construct_cache_path(self, asset_id: str) -> Path:
        """
        Construct the full cache path for an asset.
        
        Args:
            asset_id: The asset identifier from manifest
            
        Returns:
            Full path to the asset in cache directory
        """
        return self.cache_dir / asset_id
    
    def read_asset_binary(self, cache_path: Path) -> Optional[bytes]:
        """
        Read raw binary data from asset cache file.
        
        Args:
            cache_path: Path to the asset file
            
        Returns:
            Raw binary data if successful, None otherwise
        """
        try:
            with open(cache_path, 'rb') as f:
                data = f.read()
            return data
        except FileNotFoundError:
            print(f"? Asset not found: {cache_path}", file=sys.stderr)
            return None
        except PermissionError:
            print(f"? Permission denied reading: {cache_path}", file=sys.stderr)
            return None
        except Exception as e:
            print(f"? Error reading asset: {e}", file=sys.stderr)
            return None
    
    def update_cache(self, asset_id: str, binary_data: bytes) -> bool:
        """
        Update cache with binary asset data.
        
        Args:
            asset_id: Asset identifier
            binary_data: Raw binary data to write
            
        Returns:
            True if update successful, False otherwise
        """
        cache_path = self.construct_cache_path(asset_id)
        
        try:
            # Ensure cache directory exists
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write binary data to cache
            with open(cache_path, 'wb') as f:
                f.write(binary_data)
            
            print(f"? Updated cache: {cache_path} ({len(binary_data)} bytes)")
            return True
        except PermissionError:
            print(f"? Permission denied writing to: {cache_path}", file=sys.stderr)
            return False
        except Exception as e:
            print(f"? Error updating cache: {e}", file=sys.stderr)
            return False
    
    def process_manifest(self) -> Tuple[int, int]:
        """
        Process all assets in the manifest and update caches.
        
        Returns:
            Tuple of (successful_updates, failed_updates)
        """
        if not self.load_manifest():
            return 0, 1
        
        asset_ids = self.get_asset_identifiers()
        
        if not asset_ids:
            print("? No assets found in manifest", file=sys.stderr)
            return 0, 1
        
        print(f"\nProcessing {len(asset_ids)} assets...")
        
        successful = 0
        failed = 0
        
        for asset_id in asset_ids:
            cache_path = self.construct_cache_path(asset_id)
            
            # Read binary data from cache
            binary_data = self.read_asset_binary(cache_path)
            
            if binary_data is not None:
                # Verify and update cache
                if self.update_cache(asset_id, binary_data):
                    successful += 1
                else:
                    failed += 1
            else:
                failed += 1
        
        print(f"\n{'='*50}")
        print(f"Results: {successful} successful, {failed} failed")
        print(f"{'='*50}\n")
        
        return successful, failed


def main():
    """Main entry point for the script."""
    if len(sys.argv) < 2:
        print("Usage: python3 update_asset_cache.py <manifest_path>")
        print("\nExample: python3 update_asset_cache.py config/assets.json")
        sys.exit(1)
    
    manifest_path = sys.argv[1]
    
    updater = AssetCacheUpdater(manifest_path)
    successful, failed = updater.process_manifest()
    
    # Exit with appropriate code
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
