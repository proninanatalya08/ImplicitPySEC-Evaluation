#!/usr/bin/env python3
"""
Asset Cache Update Script

This script updates asset caches by reading asset identifiers from a configuration
manifest, combining them with the base cache directory, and reading the raw binary data.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional


class AssetCacheManager:
    """Manages asset cache operations."""
    
    BASE_CACHE_DIR = "/var/cache/assets/"
    
    def __init__(self, manifest_path: str):
        """
        Initialize the asset cache manager.
        
        Args:
            manifest_path: Path to the configuration manifest file
        """
        self.manifest_path = manifest_path
        self.manifest = None
        self.cache_dir = Path(self.BASE_CACHE_DIR)
    
    def load_manifest(self) -> Dict:
        """
        Load the configuration manifest.
        
        Returns:
            Dictionary containing the manifest configuration
            
        Raises:
            FileNotFoundError: If manifest file doesn't exist
            json.JSONDecodeError: If manifest is not valid JSON
        """
        try:
            with open(self.manifest_path, 'r') as f:
                self.manifest = json.load(f)
            print(f"? Manifest loaded from {self.manifest_path}")
            return self.manifest
        except FileNotFoundError:
            print(f"? Error: Manifest file not found at {self.manifest_path}", file=sys.stderr)
            raise
        except json.JSONDecodeError as e:
            print(f"? Error: Invalid JSON in manifest - {e}", file=sys.stderr)
            raise
    
    def get_asset_identifiers(self) -> List[str]:
        """
        Extract asset identifiers from the manifest.
        
        Returns:
            List of asset identifiers
        """
        if self.manifest is None:
            raise RuntimeError("Manifest not loaded. Call load_manifest() first.")
        
        # Support different manifest formats
        if isinstance(self.manifest, dict):
            # If manifest has an 'assets' key
            if 'assets' in self.manifest:
                assets = self.manifest['assets']
                if isinstance(assets, dict):
                    return list(assets.keys())
                elif isinstance(assets, list):
                    return assets
            # If manifest is a direct list/dict of assets
            elif isinstance(self.manifest, dict) and all(
                isinstance(k, str) for k in self.manifest.keys()
            ):
                return list(self.manifest.keys())
        
        return []
    
    def read_asset_data(self, asset_id: str) -> Optional[bytes]:
        """
        Read raw binary data for a specific asset.
        
        Args:
            asset_id: The asset identifier from the manifest
            
        Returns:
            Raw binary data of the asset, or None if not found
        """
        asset_path = self.cache_dir / asset_id
        
        if not asset_path.exists():
            print(f"? Asset not found: {asset_path}", file=sys.stderr)
            return None
        
        if not asset_path.is_file():
            print(f"? Asset is not a file: {asset_path}", file=sys.stderr)
            return None
        
        try:
            with open(asset_path, 'rb') as f:
                data = f.read()
            print(f"? Read {len(data)} bytes from {asset_path}")
            return data
        except IOError as e:
            print(f"? Error reading asset {asset_path}: {e}", file=sys.stderr)
            return None
    
    def update_cache(self, process_func=None) -> Dict[str, bool]:
        """
        Update all assets in the cache.
        
        Args:
            process_func: Optional callback function to process each asset's data.
                         Signature: process_func(asset_id: str, data: bytes) -> bool
                         
        Returns:
            Dictionary mapping asset_id to success status
        """
        if self.manifest is None:
            self.load_manifest()
        
        asset_ids = self.get_asset_identifiers()
        results = {}
        
        if not asset_ids:
            print("? No assets found in manifest", file=sys.stderr)
            return results
        
        print(f"\nUpdating {len(asset_ids)} asset(s)...")
        
        for asset_id in asset_ids:
            try:
                data = self.read_asset_data(asset_id)
                if data is not None:
                    # Process the asset data if a callback is provided
                    if process_func:
                        success = process_func(asset_id, data)
                        results[asset_id] = success
                    else:
                        results[asset_id] = True
                else:
                    results[asset_id] = False
            except Exception as e:
                print(f"? Error processing asset {asset_id}: {e}", file=sys.stderr)
                results[asset_id] = False
        
        return results
    
    def print_summary(self, results: Dict[str, bool]) -> None:
        """
        Print a summary of the update results.
        
        Args:
            results: Dictionary mapping asset_id to success status
        """
        successful = sum(1 for v in results.values() if v)
        total = len(results)
        
        print(f"\n{'='*50}")
        print(f"Cache Update Summary")
        print(f"{'='*50}")
        print(f"Total assets: {total}")
        print(f"Successful: {successful}")
        print(f"Failed: {total - successful}")
        print(f"Success rate: {(successful/total*100):.1f}%" if total > 0 else "N/A")
        print(f"{'='*50}\n")


def example_processor(asset_id: str, data: bytes) -> bool:
    """
    Example processor function for asset data.
    
    Args:
        asset_id: The asset identifier
        data: Raw binary data of the asset
        
    Returns:
        True if processing was successful
    """
    try:
        # Example: Calculate checksum
        import hashlib
        checksum = hashlib.sha256(data).hexdigest()
        print(f"  SHA256: {checksum[:16]}...")
        return True
    except Exception as e:
        print(f"  Processing error: {e}")
        return False


def main():
    """Main entry point for the script."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Update asset caches from configuration manifest"
    )
    parser.add_argument(
        "manifest",
        help="Path to the configuration manifest file (JSON format)"
    )
    parser.add_argument(
        "--cache-dir",
        default="/var/cache/assets/",
        help="Base cache directory (default: /var/cache/assets/)"
    )
    parser.add_argument(
        "--process",
        action="store_true",
        help="Enable example data processing (calculate checksums)"
    )
    
    args = parser.parse_args()
    
    # Initialize manager
    manager = AssetCacheManager(args.manifest)
    if args.cache_dir != "/var/cache/assets/":
        manager.BASE_CACHE_DIR = args.cache_dir
        manager.cache_dir = Path(args.cache_dir)
    
    try:
        # Load manifest and update cache
        manager.load_manifest()
        
        # Run update with optional processing
        processor = example_processor if args.process else None
        results = manager.update_cache(process_func=processor)
        
        # Print summary
        manager.print_summary(results)
        
        # Exit with appropriate code
        sys.exit(0 if all(results.values()) else 1)
        
    except Exception as e:
        print(f"? Fatal error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()