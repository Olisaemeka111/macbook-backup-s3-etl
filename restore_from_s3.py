#!/usr/bin/env python3
"""
Restore MacBook from S3 Backup
Restores your MacBook data from S3 backup after factory reset
"""

import os
import sys
import json
import yaml
import argparse
import logging
import zipfile
import tarfile
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from cryptography.fernet import Fernet
from tqdm import tqdm

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('restore.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class MacBookRestore:
    """Restore MacBook from S3 backup"""
    
    def __init__(self, config_path: str = "config/backup_config.yaml"):
        """Initialize restore system with configuration"""
        self.config = self._load_config(config_path)
        self.s3_client = self._setup_s3_client()
        self.encryption_key = self._get_encryption_key()
        self.restore_manifest = {}
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load backup configuration from YAML file"""
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {config_path}")
            sys.exit(1)
        except yaml.YAMLError as e:
            logger.error(f"Error parsing configuration file: {e}")
            sys.exit(1)
    
    def _setup_s3_client(self) -> boto3.client:
        """Setup S3 client with proper configuration"""
        try:
            session = boto3.Session(
                aws_access_key_id=self.config['aws']['access_key_id'],
                aws_secret_access_key=self.config['aws']['secret_access_key'],
                region_name=self.config['aws']['region']
            )
            s3_client = session.client('s3')
            logger.info("S3 client initialized successfully")
            return s3_client
        except NoCredentialsError:
            logger.error("AWS credentials not found. Please run 'aws configure'")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Error setting up S3 client: {e}")
            sys.exit(1)
    
    def _get_encryption_key(self) -> bytes:
        """Get encryption key for decrypting backup data"""
        key_file = Path(self.config['encryption']['key_file'])
        
        if not key_file.exists():
            logger.error(f"Encryption key file not found: {key_file}")
            logger.error("Please ensure you have the encryption key from your backup")
            sys.exit(1)
        
        with open(key_file, 'rb') as f:
            key = f.read()
        
        logger.info("Encryption key loaded successfully")
        return key
    
    def _decompress_data(self, data: bytes, compression_type: str = 'gzip') -> bytes:
        """Decompress data using specified compression"""
        import gzip
        import lzma
        
        if compression_type == 'gzip':
            return gzip.decompress(data)
        elif compression_type == 'lzma':
            return lzma.decompress(data)
        else:
            return data
    
    def _decrypt_file(self, encrypted_data: bytes) -> bytes:
        """Decrypt file content"""
        fernet = Fernet(self.encryption_key)
        decrypted_data = fernet.decrypt(encrypted_data)
        return decrypted_data
    
    def _download_from_s3(self, s3_key: str) -> bytes:
        """Download encrypted and compressed data from S3"""
        try:
            response = self.s3_client.get_object(
                Bucket=self.config['s3']['bucket_name'],
                Key=s3_key
            )
            
            compressed_data = response['Body'].read()
            logger.info(f"Downloaded {s3_key}")
            return compressed_data
            
        except ClientError as e:
            logger.error(f"Error downloading {s3_key}: {e}")
            raise
    
    def _restore_file(self, s3_key: str, local_path: Path) -> Dict[str, Any]:
        """Restore a single file from S3"""
        try:
            # Download from S3
            compressed_data = self._download_from_s3(s3_key)
            
            # Decompress data
            decompressed_data = self._decompress_data(
                compressed_data, 
                self.config['compression']['type']
            )
            
            # Decrypt file
            decrypted_data = self._decrypt_file(decompressed_data)
            
            # Create directory if it doesn't exist
            local_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file
            with open(local_path, 'wb') as f:
                f.write(decrypted_data)
            
            logger.info(f"Restored {local_path}")
            return {
                's3_key': s3_key,
                'local_path': str(local_path),
                'status': 'success'
            }
            
        except Exception as e:
            logger.error(f"Error restoring {s3_key}: {e}")
            return {
                's3_key': s3_key,
                'local_path': str(local_path),
                'status': 'failed',
                'error': str(e)
            }
    
    def _get_backup_manifests(self) -> List[Dict[str, Any]]:
        """Get list of available backup manifests"""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.config['s3']['bucket_name'],
                Prefix=f"{self.config['s3']['backup_prefix']}/"
            )
            
            manifests = []
            for obj in response.get('Contents', []):
                if obj['Key'].endswith('manifest.json'):
                    manifest_data = self._download_from_s3(obj['Key'])
                    manifest = json.loads(manifest_data.decode('utf-8'))
                    manifests.append(manifest)
            
            # Sort by backup time (newest first)
            manifests.sort(key=lambda x: x['backup_time'], reverse=True)
            return manifests
            
        except ClientError as e:
            logger.error(f"Error getting backup manifests: {e}")
            return []
    
    def _list_available_backups(self) -> List[Dict[str, Any]]:
        """List all available backups"""
        manifests = self._get_backup_manifests()
        
        if not manifests:
            logger.warning("No backup manifests found")
            return []
        
        logger.info("Available backups:")
        for i, manifest in enumerate(manifests):
            backup_time = datetime.fromisoformat(manifest['backup_time'])
            print(f"{i+1}. {manifest['backup_type']} backup from {backup_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Files: {manifest['total_files']}, Successful: {manifest['successful_backups']}")
        
        return manifests
    
    def _select_backup(self, manifests: List[Dict[str, Any]], backup_index: int = None) -> Dict[str, Any]:
        """Select backup to restore from"""
        if backup_index is None:
            if len(manifests) == 1:
                return manifests[0]
            
            while True:
                try:
                    choice = input(f"\nSelect backup to restore (1-{len(manifests)}): ")
                    backup_index = int(choice) - 1
                    if 0 <= backup_index < len(manifests):
                        break
                    else:
                        print("Invalid selection. Please try again.")
                except ValueError:
                    print("Please enter a valid number.")
        
        return manifests[backup_index]
    
    def _restore_from_manifest(self, manifest: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Restore files from selected manifest"""
        logger.info(f"Starting restore from {manifest['backup_type']} backup")
        
        results = []
        successful_files = [f for f in manifest['files'] if f['status'] == 'success']
        
        logger.info(f"Restoring {len(successful_files)} files...")
        
        for file_info in tqdm(successful_files, desc="Restoring files"):
            s3_key = file_info['s3_key']
            original_path = file_info['file_path']
            
            # Convert to local path
            local_path = Path(original_path)
            
            # Restore file
            result = self._restore_file(s3_key, local_path)
            results.append(result)
        
        return results
    
    def _restore_selective(self, manifests: List[Dict[str, Any]], paths: List[str]) -> List[Dict[str, Any]]:
        """Restore only specified paths"""
        logger.info(f"Starting selective restore of {len(paths)} paths")
        
        # Use the most recent backup
        manifest = manifests[0]
        results = []
        
        # Filter files to restore
        files_to_restore = []
        for file_info in manifest['files']:
            if file_info['status'] == 'success':
                file_path = file_info['file_path']
                for path in paths:
                    if path in file_path or file_path.startswith(path):
                        files_to_restore.append(file_info)
                        break
        
        logger.info(f"Found {len(files_to_restore)} files to restore")
        
        for file_info in tqdm(files_to_restore, desc="Restoring selected files"):
            s3_key = file_info['s3_key']
            original_path = file_info['file_path']
            local_path = Path(original_path)
            
            result = self._restore_file(s3_key, local_path)
            results.append(result)
        
        return results
    
    def restore_all(self, backup_index: int = None):
        """Restore all data from selected backup"""
        manifests = self._list_available_backups()
        
        if not manifests:
            logger.error("No backups available for restore")
            return
        
        manifest = self._select_backup(manifests, backup_index)
        results = self._restore_from_manifest(manifest)
        
        successful = len([r for r in results if r['status'] == 'success'])
        failed = len([r for r in results if r['status'] == 'failed'])
        
        logger.info(f"Restore completed. Successfully restored: {successful}, Failed: {failed}")
    
    def restore_selective(self, paths: List[str]):
        """Restore only specified paths"""
        manifests = self._list_available_backups()
        
        if not manifests:
            logger.error("No backups available for restore")
            return
        
        results = self._restore_selective(manifests, paths)
        
        successful = len([r for r in results if r['status'] == 'success'])
        failed = len([r for r in results if r['status'] == 'failed'])
        
        logger.info(f"Selective restore completed. Successfully restored: {successful}, Failed: {failed}")
    
    def restore_latest(self):
        """Restore from the most recent backup"""
        manifests = self._list_available_backups()
        
        if not manifests:
            logger.error("No backups available for restore")
            return
        
        manifest = manifests[0]  # Most recent backup
        results = self._restore_from_manifest(manifest)
        
        successful = len([r for r in results if r['status'] == 'success'])
        failed = len([r for r in results if r['status'] == 'failed'])
        
        logger.info(f"Latest restore completed. Successfully restored: {successful}, Failed: {failed}")

def main():
    """Main function to handle command line arguments"""
    parser = argparse.ArgumentParser(description='Restore MacBook from S3 Backup')
    parser.add_argument('--restore-all', action='store_true', help='Restore all data from selected backup')
    parser.add_argument('--restore-latest', action='store_true', help='Restore from most recent backup')
    parser.add_argument('--restore-selective', nargs='+', help='Restore only specified paths')
    parser.add_argument('--backup-index', type=int, help='Index of backup to restore from')
    parser.add_argument('--config', default='config/backup_config.yaml', help='Configuration file path')
    
    args = parser.parse_args()
    
    if not any([args.restore_all, args.restore_latest, args.restore_selective]):
        parser.print_help()
        sys.exit(1)
    
    try:
        restore = MacBookRestore(args.config)
        
        if args.restore_all:
            restore.restore_all(args.backup_index)
        elif args.restore_latest:
            restore.restore_latest()
        elif args.restore_selective:
            restore.restore_selective(args.restore_selective)
            
    except KeyboardInterrupt:
        logger.info("Restore interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Restore failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()


