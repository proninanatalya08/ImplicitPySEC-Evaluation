#!/usr/bin/env python3
"""
Asset Cache Updater
Reads asset identifiers from a manifest and updates the cache with raw binary data.
"""

import os
import sys
import json
import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Optional
import argparse
from datetime import datetime


class AssetCacheUpdater:
    """Handles updating asset caches from a manifest."""
    
    def __init__(self, base_dir: str = "/var/cache/assets/", manifest_path: Optional[str] = None):
        """
        Initialize the asset cache updater.
        
        Args:
            base_dir: Base directory for asset cache
            manifest_path: Path to the configuration manifest file
        """
        self.base_dir = Path(base_dir)
        self.manifest_path = Path(manifest_path) if manifest_path else None
        self.assets_processed = 0
        self.assets_failed = 0
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Ensure base directory exists
        self.base_dir.mkdir(parents=True, exist_ok=True)
    
    def load_manifest(self, manifest_path: Optional[str] = None) -> List[str]:
        """
        Load asset identifiers from the manifest file.
        
        Args:
            manifest_path: Path to manifest file (overrides self.manifest_path)
            
        Returns:
            List of asset identifiers
        """
        path = Path(manifest_path) if manifest_path else self.manifest_path
        
        if not path or not path.exists():
            self.logger.error(f"Manifest file not found: {path}")
            return []
        
        try:
            with open(path, 'r') as f:
                if path.suffix == '.json':
                    data = json.load(f)
                    # Handle different JSON structures
                    if isinstance(data, list):
                        identifiers = data
                    elif isinstance(data, dict):
                        # Look for common keys that might contain asset identifiers
                        if 'assets' in data:
                            identifiers = data['assets']
                        elif 'identifiers' in data:
                            identifiers = data['identifiers']
                        else:
                            # Assume the dict values are identifiers
                            identifiers = list(data.values())
                    else:
                        self.logger.error(f"Unexpected manifest format: {type(data)}")
                        return []
                else:
                    # Assume text file with one identifier per line
                    identifiers = [line.strip() for line in f if line.strip()]
                
                self.logger.info(f"Loaded {len(identifiers)} asset identifiers from {path}")
                return identifiers
                
        except Exception as e:
            self.logger.error(f"Error loading manifest: {e}")
            return []
    
    def read_asset_data(self, asset_identifier: str) -> Optional[bytes]:
        """
        Read raw binary data for an asset.
        In a real implementation, this would fetch from a CDN, database, or network.
        
        Args:
            asset_identifier: The asset identifier
            
        Returns:
            Raw binary data or None if reading fails
        """
        try:
            # This is a placeholder - in a real implementation, you would:
            # - Download from a URL: requests.get(f"https://cdn.example.com/assets/{asset_identifier}")
            # - Query a database
            # - Read from a network share
            # - Generate synthetic data for testing
            
            # For demo purposes, generate some test data
            # In production, replace this with actual data retrieval
            test_data = f"Asset data for: {asset_identifier}\nTimestamp: {datetime.now().isoformat()}\n".encode('utf-8')
            test_data += os.urandom(1024)  # Add some random bytes
            
            self.logger.info(f"Read asset data: {asset_identifier} ({len(test_data)} bytes)")
            return test_data
            
        except Exception as e:
            self.logger.error(f"Error reading asset data for {asset_identifier}: {e}")
            return None
    
    def update_cache(self, asset_identifier: str, data: bytes) -> bool:
        """
        Update the cache for a specific asset.
        
        Args:
            asset_identifier: The asset identifier
            data: Raw binary data to cache
            
        Returns:
            True if update was successful, False otherwise
        """
        try:
            # Create a safe filename from the identifier
            safe_filename = self._get_safe_filename(asset_identifier)
            cache_path = self.base_dir / safe_filename
            
            # Write the data to cache
            with open(cache_path, 'wb') as f:
                f.write(data)
            
            # Optionally write a metadata file
            metadata = {
                'identifier': asset_identifier,
                'size': len(data),
                'updated': datetime.now().isoformat(),
                'checksum': hashlib.sha256(data).hexdigest()
            }
            
            metadata_path = self.base_dir / f"{safe_filename}.meta"
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            self.logger.info(f"Updated cache for: {asset_identifier} -> {cache_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating cache for {asset_identifier}: {e}")
            return False
    
    def _get_safe_filename(self, asset_identifier: str) -> str:
        """
        Convert asset identifier to a safe filename.
        
        Args:
            asset_identifier: The asset identifier
            
        Returns:
            Safe filename
        """
        # Replace problematic characters
        safe = asset_identifier.replace('/', '_').replace('\\', '_')
        safe = safe.replace(':', '_').replace('?', '_').replace('*', '_')
        
        # Limit filename length
        if len(safe) > 200:
            # Use hash for long names
            hash_part = hashlib.md5(asset_identifier.encode()).hexdigest()[:8]
            safe = safe[:192] + f"_{hash_part}"
        
        return safe
    
    def process_assets(self, identifiers: Optional[List[str]] = None) -> Dict[str, int]:
        """
        Process all assets in the manifest.
        
        Args:
            identifiers: Optional list of identifiers to process (overrides manifest)
            
        Returns:
            Dictionary with processing statistics
        """
        if identifiers is None:
            identifiers = self.load_manifest()
        
        if not identifiers:
            self.logger.warning("No asset identifiers to process")
            return {'processed': 0, 'failed': 0}
        
        self.logger.info(f"Processing {len(identifiers)} assets...")
        
        for identifier in identifiers:
            if not identifier:
                continue
                
            try:
                # Step 1: Combine identifier with base directory (implicitly done when writing)
                # Step 2: Read raw binary data
                data = self.read_asset_data(identifier)
                
                if data is not None:
                    # Step 3: Update the cache
                    success = self.update_cache(identifier, data)
                    if success:
                        self.assets_processed += 1
                    else:
                        self.assets_failed += 1
                else:
                    self.assets_failed += 1
                    
            except Exception as e:
                self.logger.error(f"Unexpected error processing {identifier}: {e}")
                self.assets_failed += 1
        
        self.logger.info(f"Processing complete: {self.assets_processed} succeeded, {self.assets_failed} failed")
        
        return {
            'processed': self.assets_processed,
            'failed': self.assets_failed,
            'total': len(identifiers)
        }
    
    def cleanup_old_cache(self, max_age_days: int = 30) -> int:
        """
        Clean up old cache files.
        
        Args:
            max_age_days: Maximum age of cache files in days
            
        Returns:
            Number of files removed
        """
        removed = 0
        current_time = datetime.now()
        
        for file_path in self.base_dir.glob('*'):
            if file_path.suffix == '.meta':
                continue
                
            try:
                mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                age_days = (current_time - mtime).days
                
                if age_days > max_age_days:
                    file_path.unlink()
                    # Also remove metadata file if exists
                    meta_path = file_path.with_suffix(file_path.suffix + '.meta')
                    if meta_path.exists():
                        meta_path.unlink()
                    removed += 1
                    
            except Exception as e:
                self.logger.error(f"Error cleaning {file_path}: {e}")
        
        self.logger.info(f"Cleaned up {removed} old cache files")
        return removed


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description='Update asset caches from a configuration manifest.'
    )
    parser.add_argument(
        '-m', '--manifest',
        required=True,
        help='Path to the configuration manifest file'
    )
    parser.add_argument(
        '-b', '--base-dir',
        default='/var/cache/assets/',
        help='Base directory for asset cache (default: /var/cache/assets/)'
    )
    parser.add_argument(
        '-c', '--cleanup',
        type=int,
        default=0,
        help='Clean up cache files older than N days (0 to skip)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Create updater instance
    updater = AssetCacheUpdater(
        base_dir=args.base_dir,
        manifest_path=args.manifest
    )
    
    if args.verbose:
        updater.logger.setLevel(logging.DEBUG)
    
    # Process assets
    results = updater.process_assets()
    
    # Clean up if requested
    if args.cleanup > 0:
        removed = updater.cleanup_old_cache(max_age_days=args.cleanup)
    
    # Exit with appropriate code
    if results['failed'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()