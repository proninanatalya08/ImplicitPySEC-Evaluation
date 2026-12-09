#!/usr/bin/env python3
"""
Asset Cache Updater
Reads asset identifiers from a manifest and updates the asset cache.
"""

import os
import json
import yaml
import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union
import argparse
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AssetCacheUpdater:
    """Handles updating asset caches from a manifest."""
    
    def __init__(self, base_dir: str = "/var/cache/assets/"):
        """
        Initialize the asset cache updater.
        
        Args:
            base_dir: Base directory for asset storage
        """
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
    def load_manifest(self, manifest_path: Union[str, Path]) -> Dict:
        """
        Load the configuration manifest from file.
        
        Supports JSON and YAML formats.
        
        Args:
            manifest_path: Path to the manifest file
            
        Returns:
            Dictionary containing manifest data
            
        Raises:
            FileNotFoundError: If manifest doesn't exist
            ValueError: If manifest format is unsupported or invalid
        """
        manifest_path = Path(manifest_path)
        
        if not manifest_path.exists():
            raise FileNotFoundError(f"Manifest not found: {manifest_path}")
        
        with open(manifest_path, 'r') as f:
            content = f.read()
            
            # Try JSON first
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                pass
            
            # Try YAML
            try:
                return yaml.safe_load(content)
            except yaml.YAMLError:
                pass
            
            raise ValueError(f"Unsupported manifest format: {manifest_path}")
    
    def extract_asset_identifiers(self, manifest: Dict) -> List[str]:
        """
        Extract asset identifiers from the manifest.
        
        Supports various manifest structures:
        - Direct list of asset IDs
        - Dictionary with 'assets' key
        - Dictionary with 'asset_ids' key
        - Nested structures with 'id' or 'identifier' fields
        
        Args:
            manifest: Parsed manifest dictionary
            
        Returns:
            List of asset identifier strings
        """
        identifiers = []
        
        # Case 1: Direct list
        if isinstance(manifest, list):
            for item in manifest:
                if isinstance(item, str):
                    identifiers.append(item)
                elif isinstance(item, dict):
                    # Look for common identifier keys
                    for key in ['id', 'identifier', 'asset_id', 'asset']:
                        if key in item:
                            identifiers.append(str(item[key]))
                            break
            return identifiers
        
        # Case 2: Dictionary with asset keys
        if isinstance(manifest, dict):
            for key in ['assets', 'asset_ids', 'identifiers']:
                if key in manifest and isinstance(manifest[key], list):
                    for item in manifest[key]:
                        if isinstance(item, str):
                            identifiers.append(item)
                        elif isinstance(item, dict):
                            for id_key in ['id', 'identifier', 'asset_id']:
                                if id_key in item:
                                    identifiers.append(str(item[id_key]))
                                    break
                    return identifiers
            
            # Case 3: Key-value pairs where keys are asset IDs
            if all(isinstance(v, (str, dict)) for v in manifest.values()):
                identifiers = list(manifest.keys())
        
        return identifiers
    
    def get_asset_path(self, asset_identifier: str) -> Path:
        """
        Get the full path for an asset.
        
        Args:
            asset_identifier: The asset identifier
            
        Returns:
            Path object for the asset location
        """
        # Sanitize the identifier to prevent path traversal
        safe_identifier = asset_identifier.replace('/', '_').replace('..', '')
        return self.base_dir / safe_identifier
    
    def read_asset_data(self, asset_path: Path) -> Optional[bytes]:
        """
        Read raw binary data from an asset file.
        
        Args:
            asset_path: Path to the asset file
            
        Returns:
            Raw binary data or None if file doesn't exist
        """
        if asset_path.exists() and asset_path.is_file():
            with open(asset_path, 'rb') as f:
                return f.read()
        return None
    
    def write_asset_data(self, asset_path: Path, data: bytes) -> None:
        """
        Write raw binary data to an asset file.
        
        Args:
            asset_path: Path to write the asset
            data: Raw binary data to write
        """
        # Ensure parent directory exists
        asset_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write data
        with open(asset_path, 'wb') as f:
            f.write(data)
        
        logger.debug(f"Written asset: {asset_path}")
    
    def update_asset(self, asset_identifier: str, data: bytes) -> bool:
        """
        Update a single asset in the cache.
        
        Args:
            asset_identifier: The asset identifier
            data: Raw binary data to cache
            
        Returns:
            True if successful, False otherwise
        """
        try:
            asset_path = self.get_asset_path(asset_identifier)
            
            # Write the data
            self.write_asset_data(asset_path, data)
            
            # Verify the write
            if asset_path.exists():
                logger.info(f"Updated asset: {asset_identifier} -> {asset_path}")
                return True
            else:
                logger.error(f"Failed to write asset: {asset_identifier}")
                return False
                
        except Exception as e:
            logger.error(f"Error updating asset {asset_identifier}: {e}")
            return False
    
    def update_from_manifest(self, manifest_path: Union[str, Path]) -> Dict[str, bool]:
        """
        Update all assets from a manifest.
        
        Args:
            manifest_path: Path to the manifest file
            
        Returns:
            Dictionary mapping asset identifiers to success status
        """
        logger.info(f"Loading manifest from: {manifest_path}")
        
        try:
            manifest = self.load_manifest(manifest_path)
            identifiers = self.extract_asset_identifiers(manifest)
            
            if not identifiers:
                logger.warning("No asset identifiers found in manifest")
                return {}
            
            logger.info(f"Found {len(identifiers)} assets to update")
            
            results = {}
            for identifier in identifiers:
                # In a real scenario, you'd fetch the asset data from somewhere
                # For this example, we'll generate sample data
                sample_data = self._generate_sample_data(identifier)
                
                success = self.update_asset(identifier, sample_data)
                results[identifier] = success
            
            return results
            
        except Exception as e:
            logger.error(f"Error updating from manifest: {e}")
            return {}
    
    def _generate_sample_data(self, asset_identifier: str) -> bytes:
        """
        Generate sample data for demonstration.
        
        In a real implementation, this would fetch from a remote source,
        database, or other storage system.
        
        Args:
            asset_identifier: The asset identifier
            
        Returns:
            Sample binary data
        """
        # Create sample content with metadata
        content = f"Asset: {asset_identifier}\n"
        content += f"Updated: {datetime.now().isoformat()}\n"
        content += "Content-Type: application/octet-stream\n"
        content += "\n" + "SAMPLE_DATA_" * 10
        
        return content.encode('utf-8')


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="Update asset caches from a configuration manifest"
    )
    parser.add_argument(
        'manifest',
        help='Path to the configuration manifest file (JSON or YAML)'
    )
    parser.add_argument(
        '--base-dir',
        default='/var/cache/assets/',
        help='Base directory for asset storage (default: /var/cache/assets/)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    try:
        updater = AssetCacheUpdater(base_dir=args.base_dir)
        results = updater.update_from_manifest(args.manifest)
        
        # Report results
        success_count = sum(1 for v in results.values() if v)
        total_count = len(results)
        
        logger.info(f"Update complete: {success_count}/{total_count} assets updated")
        
        if success_count < total_count:
            failed = [k for k, v in results.items() if not v]
            logger.error(f"Failed assets: {', '.join(failed)}")
            sys.exit(1)
        else:
            sys.exit(0)
            
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()