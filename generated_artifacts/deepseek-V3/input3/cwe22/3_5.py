#!/usr/bin/env python3
"""
Asset Cache Updater Script
Reads asset identifiers from a manifest and updates cache with binary data
"""

import os
import json
import sys
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib
import shutil


class AssetCacheUpdater:
    """Handles updating asset caches from a manifest"""
    
    def __init__(self, base_cache_dir: str = "/var/cache/assets/", 
                 manifest_path: Optional[str] = None,
                 log_level: str = "INFO"):
        """
        Initialize the asset cache updater
        
        Args:
            base_cache_dir: Base directory for asset cache
            manifest_path: Path to the configuration manifest file
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        """
        self.base_cache_dir = Path(base_cache_dir)
        self.manifest_path = Path(manifest_path) if manifest_path else None
        self.assets: List[Dict[str, Any]] = []
        
        # Setup logging
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Create base directory if it doesn't exist
        self.base_cache_dir.mkdir(parents=True, exist_ok=True)
        
    def load_manifest(self, manifest_path: Optional[str] = None) -> bool:
        """
        Load the configuration manifest
        
        Args:
            manifest_path: Optional path to manifest file
            
        Returns:
            bool: True if manifest loaded successfully
        """
        if manifest_path:
            self.manifest_path = Path(manifest_path)
            
        if not self.manifest_path or not self.manifest_path.exists():
            self.logger.error(f"Manifest file not found: {self.manifest_path}")
            return False
            
        try:
            with open(self.manifest_path, 'r') as f:
                if self.manifest_path.suffix == '.json':
                    data = json.load(f)
                else:
                    # Try to parse as JSON if no extension
                    data = json.load(f)
                    
            # Extract assets from manifest
            if isinstance(data, list):
                self.assets = data
            elif isinstance(data, dict) and 'assets' in data:
                self.assets = data['assets']
            else:
                self.logger.error("Invalid manifest format. Expected list or dict with 'assets' key")
                return False
                
            self.logger.info(f"Loaded {len(self.assets)} assets from manifest")
            return True
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse manifest JSON: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error loading manifest: {e}")
            return False
    
    def get_asset_path(self, asset_identifier: str) -> Path:
        """
        Get the full path for an asset by combining identifier with base directory
        
        Args:
            asset_identifier: Asset identifier from manifest
            
        Returns:
            Path: Full asset path
        """
        # Sanitize asset identifier to prevent path traversal
        sanitized = os.path.basename(asset_identifier)
        return self.base_cache_dir / sanitized
    
    def read_binary_data(self, source_path: Path) -> Optional[bytes]:
        """
        Read binary data from source path
        
        Args:
            source_path: Path to read from
            
        Returns:
            bytes: Binary data or None if failed
        """
        try:
            with open(source_path, 'rb') as f:
                return f.read()
        except FileNotFoundError:
            self.logger.warning(f"Source file not found: {source_path}")
            return None
        except PermissionError:
            self.logger.error(f"Permission denied reading: {source_path}")
            return None
        except Exception as e:
            self.logger.error(f"Error reading {source_path}: {e}")
            return None
    
    def write_cache_file(self, asset_path: Path, data: bytes) -> bool:
        """
        Write binary data to cache file
        
        Args:
            asset_path: Target cache path
            data: Binary data to write
            
        Returns:
            bool: True if successful
        """
        try:
            # Ensure parent directory exists
            asset_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write binary data
            with open(asset_path, 'wb') as f:
                f.write(data)
            
            self.logger.info(f"Updated cache: {asset_path}")
            return True
            
        except PermissionError:
            self.logger.error(f"Permission denied writing: {asset_path}")
            return False
        except Exception as e:
            self.logger.error(f"Error writing {asset_path}: {e}")
            return False
    
    def verify_cache_integrity(self, asset_path: Path, expected_hash: Optional[str] = None) -> bool:
        """
        Verify cache file integrity using optional hash check
        
        Args:
            asset_path: Path to cache file
            expected_hash: Optional expected SHA-256 hash
            
        Returns:
            bool: True if cache file is valid
        """
        if not asset_path.exists():
            return False
            
        if expected_hash:
            try:
                with open(asset_path, 'rb') as f:
                    file_hash = hashlib.sha256(f.read()).hexdigest()
                return file_hash == expected_hash
            except Exception as e:
                self.logger.error(f"Error verifying hash: {e}")
                return False
                
        return True
    
    def update_single_asset(self, asset: Dict[str, Any]) -> bool:
        """
        Update a single asset in the cache
        
        Args:
            asset: Asset configuration dictionary
            
        Returns:
            bool: True if asset updated successfully
        """
        asset_id = asset.get('identifier', asset.get('id', ''))
        if not asset_id:
            self.logger.warning(f"Asset without identifier found in manifest: {asset}")
            return False
            
        # Get source location from asset config
        source = asset.get('source', asset.get('path', asset_id))
        expected_hash = asset.get('hash', asset.get('checksum'))
        
        # Get the target cache path
        cache_path = self.get_asset_path(asset_id)
        
        # Check if cache exists and is valid
        if cache_path.exists():
            if self.verify_cache_integrity(cache_path, expected_hash):
                self.logger.debug(f"Cache already valid for {asset_id}")
                return True
            else:
                self.logger.info(f"Cache invalid or outdated for {asset_id}, updating...")
        
        # Read binary data from source
        source_path = Path(source)
        data = self.read_binary_data(source_path)
        
        if data is None:
            self.logger.error(f"Failed to read source data for {asset_id}")
            return False
            
        # Write to cache
        if self.write_cache_file(cache_path, data):
            # Verify after writing
            if expected_hash:
                if self.verify_cache_integrity(cache_path, expected_hash):
                    self.logger.info(f"Asset {asset_id} updated and verified successfully")
                    return True
                else:
                    self.logger.error(f"Asset {asset_id} hash verification failed after update")
                    return False
            self.logger.info(f"Asset {asset_id} updated successfully")
            return True
            
        return False
    
    def update_all_assets(self) -> Dict[str, Any]:
        """
        Update all assets from the manifest
        
        Returns:
            dict: Summary of update results
        """
        if not self.assets:
            self.logger.warning("No assets loaded from manifest")
            return {'total': 0, 'success': 0, 'failed': 0}
            
        results = {
            'total': len(self.assets),
            'success': 0,
            'failed': 0,
            'details': []
        }
        
        for asset in self.assets:
            if self.update_single_asset(asset):
                results['success'] += 1
            else:
                results['failed'] += 1
                results['details'].append({
                    'asset': asset.get('identifier', asset.get('id', 'unknown')),
                    'status': 'failed'
                })
        
        self.logger.info(f"Update complete: {results['success']} succeeded, {results['failed']} failed")
        return results
    
    def run(self, manifest_path: Optional[str] = None) -> bool:
        """
        Main execution method
        
        Args:
            manifest_path: Path to manifest file
            
        Returns:
            bool: True if all assets updated successfully
        """
        if not self.load_manifest(manifest_path):
            return False
            
        results = self.update_all_assets()
        return results['failed'] == 0


def main():
    """CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Update asset caches from manifest')
    parser.add_argument('--manifest', '-m', required=True,
                       help='Path to configuration manifest file')
    parser.add_argument('--cache-dir', '-c', default='/var/cache/assets/',
                       help='Base cache directory (default: /var/cache/assets/)')
    parser.add_argument('--log-level', '-l', default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level')
    
    args = parser.parse_args()
    
    updater = AssetCacheUpdater(
        base_cache_dir=args.cache_dir,
        log_level=args.log_level
    )
    
    success = updater.run(args.manifest)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()