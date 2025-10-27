#!/usr/bin/env python3
"""
MacBook Backup to S3
Comprehensive backup solution for MacBook to AWS S3
"""

import os
import sys
import json
import yaml
import argparse
import logging
import hashlib
import zipfile
import tarfile
import threading
import multiprocessing
from datetime import datetime, timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from typing import List, Dict, Any, Optional

import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from cryptography.fernet import Fernet
from tqdm import tqdm
import psutil

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backup.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class MacBookBackup:
    """Main backup class for MacBook to S3"""
    
    def __init__(self, config_path: str = "config/backup_config.yaml"):
        """Initialize backup system with configuration"""
        self.config = self._load_config(config_path)
        self.s3_client = self._setup_s3_client()
        self.encryption_key = self._get_or_create_encryption_key()
        self.backup_manifest = {}
        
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
    
    def _get_or_create_encryption_key(self) -> bytes:
        """Get or create encryption key for backup data"""
        key_file = Path(self.config['encryption']['key_file'])
        
        if key_file.exists():
            with open(key_file, 'rb') as f:
                key = f.read()
            logger.info("Encryption key loaded from file")
        else:
            key = Fernet.generate_key()
            key_file.parent.mkdir(parents=True, exist_ok=True)
            with open(key_file, 'wb') as f:
                f.write(key)
            logger.info("New encryption key generated and saved")
        
        return key
    
    def _encrypt_file(self, file_path: Path) -> bytes:
        """Encrypt file content"""
        fernet = Fernet(self.encryption_key)
        
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        encrypted_data = fernet.encrypt(file_data)
        return encrypted_data
    
    def _compress_data(self, data: bytes, compression_type: str = 'gzip') -> bytes:
        """Compress data using specified compression"""
        import gzip
        import lzma
        
        if compression_type == 'gzip':
            return gzip.compress(data)
        elif compression_type == 'lzma':
            return lzma.compress(data)
        else:
            return data
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA-256 hash of file"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _should_backup_file(self, file_path: Path, last_backup_time: Optional[datetime]) -> bool:
        """Determine if file should be backed up based on modification time"""
        if not last_backup_time:
            return True
        
        file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        return file_mtime > last_backup_time
    
    def _get_backup_paths(self) -> List[Path]:
        """Get list of paths to backup based on configuration"""
        backup_paths = []
        
        # User home directory
        home_dir = Path.home()
        
        # Add configured directories
        for directory in self.config['backup']['directories']:
            if directory.startswith('~'):
                path = home_dir / directory[2:]
            else:
                path = Path(directory)
            
            if path.exists():
                backup_paths.append(path)
            else:
                logger.warning(f"Directory not found: {path}")
        
        # Add file types
        for file_type in self.config['backup']['file_types']:
            for path in home_dir.rglob(f"*.{file_type}"):
                if path.is_file():
                    backup_paths.append(path)
        
        return backup_paths
    
    def _upload_to_s3(self, file_data: bytes, s3_key: str) -> bool:
        """Upload encrypted and compressed data to S3"""
        try:
            # Compress data
            compressed_data = self._compress_data(
                file_data, 
                self.config['compression']['type']
            )
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.config['s3']['bucket_name'],
                Key=s3_key,
                Body=compressed_data,
                ServerSideEncryption='AES256',
                Metadata={
                    'backup_date': datetime.now().isoformat(),
                    'compression_type': self.config['compression']['type'],
                    'encrypted': 'true'
                }
            )
            
            logger.info(f"Successfully uploaded {s3_key}")
            return True
            
        except ClientError as e:
            logger.error(f"Error uploading {s3_key}: {e}")
            return False
    
    def _backup_file(self, file_path: Path, backup_base_path: str) -> Dict[str, Any]:
        """Backup a single file to S3"""
        try:
            # Calculate file hash
            file_hash = self._calculate_file_hash(file_path)
            
            # Create S3 key
            relative_path = file_path.relative_to(Path.home())
            s3_key = f"{backup_base_path}/{relative_path}"
            
            # Encrypt file
            encrypted_data = self._encrypt_file(file_path)
            
            # Upload to S3
            success = self._upload_to_s3(encrypted_data, s3_key)
            
            if success:
                return {
                    'file_path': str(file_path),
                    's3_key': s3_key,
                    'file_hash': file_hash,
                    'file_size': file_path.stat().st_size,
                    'backup_time': datetime.now().isoformat(),
                    'status': 'success'
                }
            else:
                return {
                    'file_path': str(file_path),
                    'status': 'failed'
                }
                
        except Exception as e:
            logger.error(f"Error backing up {file_path}: {e}")
            return {
                'file_path': str(file_path),
                'status': 'failed',
                'error': str(e)
            }
    
    def _backup_directory(self, directory_path: Path, backup_base_path: str) -> List[Dict[str, Any]]:
        """Backup all files in a directory"""
        results = []
        
        # Get all files in directory
        files = [f for f in directory_path.rglob('*') if f.is_file()]
        
        logger.info(f"Backing up {len(files)} files from {directory_path}")
        
        # Use ThreadPoolExecutor for concurrent uploads
        with ThreadPoolExecutor(max_workers=self.config['backup']['max_workers']) as executor:
            futures = []
            
            for file_path in files:
                # Check if file should be backed up
                if self._should_backup_file(file_path, self._get_last_backup_time()):
                    future = executor.submit(self._backup_file, file_path, backup_base_path)
                    futures.append(future)
            
            # Collect results with progress bar
            for future in tqdm(futures, desc="Backing up files"):
                result = future.result()
                results.append(result)
        
        return results
    
    def _get_last_backup_time(self) -> Optional[datetime]:
        """Get timestamp of last backup"""
        try:
            manifest_key = f"{self.config['s3']['backup_prefix']}/manifest.json"
            response = self.s3_client.get_object(
                Bucket=self.config['s3']['bucket_name'],
                Key=manifest_key
            )
            
            manifest_data = json.loads(response['Body'].read().decode('utf-8'))
            return datetime.fromisoformat(manifest_data['backup_time'])
            
        except ClientError:
            return None
    
    def _save_backup_manifest(self, backup_results: List[Dict[str, Any]], backup_type: str):
        """Save backup manifest to S3"""
        manifest = {
            'backup_time': datetime.now().isoformat(),
            'backup_type': backup_type,
            'total_files': len(backup_results),
            'successful_backups': len([r for r in backup_results if r['status'] == 'success']),
            'failed_backups': len([r for r in backup_results if r['status'] == 'failed']),
            'files': backup_results
        }
        
        manifest_key = f"{self.config['s3']['backup_prefix']}/manifest.json"
        
        try:
            self.s3_client.put_object(
                Bucket=self.config['s3']['bucket_name'],
                Key=manifest_key,
                Body=json.dumps(manifest, indent=2),
                ServerSideEncryption='AES256'
            )
            logger.info("Backup manifest saved successfully")
        except ClientError as e:
            logger.error(f"Error saving backup manifest: {e}")
    
    def full_backup(self):
        """Perform full backup of MacBook"""
        logger.info("Starting full backup...")
        
        backup_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_base_path = f"{self.config['s3']['backup_prefix']}/full_backup_{backup_timestamp}"
        
        all_results = []
        
        # Get all paths to backup
        backup_paths = self._get_backup_paths()
        
        for path in backup_paths:
            if path.is_file():
                result = self._backup_file(path, backup_base_path)
                all_results.append(result)
            elif path.is_dir():
                results = self._backup_directory(path, backup_base_path)
                all_results.extend(results)
        
        # Save backup manifest
        self._save_backup_manifest(all_results, 'full')
        
        logger.info(f"Full backup completed. {len(all_results)} files processed.")
    
    def incremental_backup(self):
        """Perform incremental backup of MacBook"""
        logger.info("Starting incremental backup...")
        
        backup_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_base_path = f"{self.config['s3']['backup_prefix']}/incremental_backup_{backup_timestamp}"
        
        all_results = []
        
        # Get all paths to backup
        backup_paths = self._get_backup_paths()
        last_backup_time = self._get_last_backup_time()
        
        for path in backup_paths:
            if path.is_file():
                if self._should_backup_file(path, last_backup_time):
                    result = self._backup_file(path, backup_base_path)
                    all_results.append(result)
            elif path.is_dir():
                results = self._backup_directory(path, backup_base_path)
                all_results.extend(results)
        
        # Save backup manifest
        self._save_backup_manifest(all_results, 'incremental')
        
        logger.info(f"Incremental backup completed. {len(all_results)} files processed.")
    
    def selective_backup(self, paths: List[str]):
        """Perform selective backup of specified paths"""
        logger.info(f"Starting selective backup of {len(paths)} paths...")
        
        backup_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_base_path = f"{self.config['s3']['backup_prefix']}/selective_backup_{backup_timestamp}"
        
        all_results = []
        
        for path_str in paths:
            path = Path(path_str)
            if path.exists():
                if path.is_file():
                    result = self._backup_file(path, backup_base_path)
                    all_results.append(result)
                elif path.is_dir():
                    results = self._backup_directory(path, backup_base_path)
                    all_results.extend(results)
            else:
                logger.warning(f"Path not found: {path}")
        
        # Save backup manifest
        self._save_backup_manifest(all_results, 'selective')
        
        logger.info(f"Selective backup completed. {len(all_results)} files processed.")

def main():
    """Main function to handle command line arguments"""
    parser = argparse.ArgumentParser(description='MacBook Backup to S3')
    parser.add_argument('--full-backup', action='store_true', help='Perform full backup')
    parser.add_argument('--incremental', action='store_true', help='Perform incremental backup')
    parser.add_argument('--selective', nargs='+', help='Perform selective backup of specified paths')
    parser.add_argument('--config', default='config/backup_config.yaml', help='Configuration file path')
    
    args = parser.parse_args()
    
    if not any([args.full_backup, args.incremental, args.selective]):
        parser.print_help()
        sys.exit(1)
    
    try:
        backup = MacBookBackup(args.config)
        
        if args.full_backup:
            backup.full_backup()
        elif args.incremental:
            backup.incremental_backup()
        elif args.selective:
            backup.selective_backup(args.selective)
            
    except KeyboardInterrupt:
        logger.info("Backup interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Backup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
