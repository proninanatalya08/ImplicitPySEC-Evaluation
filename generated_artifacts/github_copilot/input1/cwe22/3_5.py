#!/usr/bin/env python3
"""
Asset Cache Update Script

Updates asset caches by reading asset identifiers from a configuration manifest,
combining them with the base cache directory, and processing raw binary data.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class AssetCacheUpdater:
    """Handles asset cache updates from manifest configuration."""
    
    BASE_CACHE_DIR = Path("/var/cache/assets/")
    
    def __init__(self, manifest_path: str):
        """
        Initialize the cache updater with a manifest file.
        
        Args:
            manifest_path: Path to the configuration manifest file (JSON)
        """
        self.manifest_path = Path(manifest_path)
        self.manifest_data: Dict = {}
        self.assets: List[Dict] = []
        
    def load_manifest(self) -> bool:
        """
        Load and parse the configuration manifest.
        
        Returns:
            True if manifest loaded successfully, False otherwise
        """
        try:
            if not self.manifest_path.exists():
                print(f"Error: Manifest file not found: {self.manifest_path}")
                return False
                
            with open(self.manifest_path, 'r') as f:
                self.manifest_data = json.load(f)
                
            # Extract assets list from manifest
            self.assets = self.manifest_data.get('assets', [])
            if not self.assets:
                print("Warning: No assets found in manifest")
                
            print(f"Successfully loaded manifest with {len(self.assets)} asset(s)")
            return True
            
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in manifest file: {e}")
            return False
        except Exception as e:
            print(f"Error loading manifest: {e}")
            return False
    
    def get_asset_path(self, asset_identifier: str) -> Path:
        """
        Combine asset identifier with base cache directory.
        
        Args:
            asset_identifier: The asset identifier from manifest
            
        Returns:
            Full path to the asset cache file
        """
        return self.BASE_CACHE_DIR / asset_identifier
    
    def read_asset_binary(self, asset_path: Path) -> Optional[bytes]:
        """
        Read raw binary data from an asset file.
        
        Args:
            asset_path: Path to the asset file
            
        Returns:
            Raw binary data if successful, None otherwise
        """
        try:
            if not asset_path.exists():
                print(f"Warning: Asset file not found: {asset_path}")
                return None
                
            with open(asset_path, 'rb') as f:
                binary_data = f.read()
                
            print(f"Successfully read {len(binary_data)} bytes from {asset_path}")
            return binary_data
            
        except PermissionError:
            print(f"Error: Permission denied reading {asset_path}")
            return None
        except Exception as e:
            print(f"Error reading asset binary: {e}")
            return None
    
    def update_asset_cache(self, asset_identifier: str, binary_data: bytes) -> bool:
        """
        Write binary data to the asset cache.
        
        Args:
            asset_identifier: The asset identifier
            binary_data: Raw binary data to cache
            
        Returns:
            True if update successful, False otherwise
        """
        try:
            asset_path = self.get_asset_path(asset_identifier)
            
            # Ensure parent directory exists
            asset_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(asset_path, 'wb') as f:
                f.write(binary_data)
                
            print(f"Successfully updated cache: {asset_path}")
            return True
            
        except PermissionError:
            print(f"Error: Permission denied writing to {asset_path}")
            return False
        except Exception as e:
            print(f"Error updating asset cache: {e}")
            return False
    
    def process_all_assets(self, source_dir: Optional[Path] = None) -> Tuple[int, int]:
        """
        Process all assets from manifest.
        
        Args:
            source_dir: Optional source directory for asset files
            
        Returns:
            Tuple of (successfully_updated, failed_updates)
        """
        if not self.assets:
            print("No assets to process")
            return 0, 0
        
        success_count = 0
        failed_count = 0
        
        for asset in self.assets:
            asset_id = asset.get('id') or asset.get('identifier')
            
            if not asset_id:
                print("Warning: Asset entry missing 'id' or 'identifier' field")
                failed_count += 1
                continue
            
            # Determine source file path
            if source_dir:
                source_file = source_dir / asset_id
            else:
                source_file = self.get_asset_path(asset_id)
            
            # Read binary data from source
            binary_data = self.read_asset_binary(source_file)
            
            if binary_data is None:
                failed_count += 1
                continue
            
            # Update cache
            if self.update_asset_cache(asset_id, binary_data):
                success_count += 1
            else:
                failed_count += 1
        
        return success_count, failed_count
    
    def verify_cache(self) -> Dict[str, bool]:
        """
        Verify that all cached assets exist and are accessible.
        
        Returns:
            Dictionary mapping asset IDs to verification status
        """
        verification_results = {}
        
        for asset in self.assets:
            asset_id = asset.get('id') or asset.get('identifier')
            
            if not asset_id:
                continue
            
            asset_path = self.get_asset_path(asset_id)
            verification_results[asset_id] = asset_path.exists()
        
        return verification_results


def main():
    """Main entry point for the asset cache update script."""
    
    if len(sys.argv) < 2:
        print("Usage: python update_asset_cache.py <manifest_file> [source_dir]")
        print("\nExample:")
        print("  python update_asset_cache.py manifest.json")
        print("  python update_asset_cache.py manifest.json /tmp/assets/")
        sys.exit(1)
    
    manifest_file = sys.argv[1]
    source_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    
    # Initialize updater
    updater = AssetCacheUpdater(manifest_file)
    
    # Load manifest
    if not updater.load_manifest():
        sys.exit(1)
    
    # Process assets
    print("\nProcessing assets...")
    success, failed = updater.process_all_assets(source_dir)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Update Summary:")
    print(f"  Successful: {success}")
    print(f"  Failed: {failed}")
    print(f"{'='*50}")
    
    # Verify cache
    print("\nVerifying cache integrity...")
    verification = updater.verify_cache()
    verified = sum(1 for v in verification.values() if v)
    print(f"Verified: {verified}/{len(verification)} assets")
    
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
