#!/usr/bin/env python3
"""
Simple S3 Bucket Creation for MacBook Backup
Creates an S3 bucket for backup transfer
"""

import boto3
import json
import argparse
import logging
from datetime import datetime
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_s3_bucket(bucket_name, region='us-east-1'):
    """Create S3 bucket with proper configuration"""
    try:
        # Initialize S3 client
        s3_client = boto3.client('s3', region_name=region)
        
        # Check if bucket already exists
        try:
            s3_client.head_bucket(Bucket=bucket_name)
            logger.info(f"Bucket {bucket_name} already exists")
            return bucket_name
        except ClientError as e:
            if e.response['Error']['Code'] != '404':
                raise
        
        # Create bucket
        if region == 'us-east-1':
            # us-east-1 doesn't need LocationConstraint
            s3_client.create_bucket(Bucket=bucket_name)
        else:
            s3_client.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration={
                    'LocationConstraint': region
                }
            )
        
        logger.info(f"Bucket {bucket_name} created successfully")
        
        # Configure bucket security
        configure_bucket_security(s3_client, bucket_name)
        
        return bucket_name
        
    except ClientError as e:
        logger.error(f"Error creating bucket: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise

def configure_bucket_security(s3_client, bucket_name):
    """Configure bucket security settings"""
    try:
        # Enable versioning
        s3_client.put_bucket_versioning(
            Bucket=bucket_name,
            VersioningConfiguration={'Status': 'Enabled'}
        )
        logger.info("Bucket versioning enabled")
        
        # Block public access
        s3_client.put_public_access_block(
            Bucket=bucket_name,
            PublicAccessBlockConfiguration={
                'BlockPublicAcls': True,
                'IgnorePublicAcls': True,
                'BlockPublicPolicy': True,
                'RestrictPublicBuckets': True
            }
        )
        logger.info("Public access blocked")
        
        # Enable server-side encryption by default
        s3_client.put_bucket_encryption(
            Bucket=bucket_name,
            ServerSideEncryptionConfiguration={
                'Rules': [
                    {
                        'ApplyServerSideEncryptionByDefault': {
                            'SSEAlgorithm': 'AES256'
                        }
                    }
                ]
            }
        )
        logger.info("Server-side encryption enabled")
        
    except ClientError as e:
        logger.error(f"Error configuring bucket security: {e}")
        raise

def upload_backup_to_s3(bucket_name, backup_path):
    """Upload backup to S3 bucket"""
    try:
        s3_client = boto3.client('s3')
        
        logger.info(f"Starting upload of {backup_path} to s3://{bucket_name}")
        
        # Upload the entire backup directory
        import os
        from pathlib import Path
        
        backup_dir = Path(backup_path)
        
        for root, dirs, files in os.walk(backup_dir):
            for file in files:
                local_path = os.path.join(root, file)
                relative_path = os.path.relpath(local_path, backup_dir)
                s3_key = f"macbook-backup/{relative_path}"
                
                try:
                    s3_client.upload_file(local_path, bucket_name, s3_key)
                    logger.info(f"Uploaded: {relative_path}")
                except Exception as e:
                    logger.error(f"Failed to upload {relative_path}: {e}")
        
        logger.info("Upload completed!")
        
    except Exception as e:
        logger.error(f"Error uploading backup: {e}")
        raise

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Create S3 bucket for MacBook backup')
    parser.add_argument('--bucket-name', help='S3 bucket name')
    parser.add_argument('--region', default='us-east-1', help='AWS region')
    parser.add_argument('--upload-backup', help='Path to backup directory to upload')
    
    args = parser.parse_args()
    
    # Generate bucket name if not provided
    if not args.bucket_name:
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        bucket_name = f"macbook-backup-olisa-{timestamp}"
    else:
        bucket_name = args.bucket_name
    
    try:
        # Create S3 bucket
        logger.info(f"Creating S3 bucket: {bucket_name}")
        bucket_name = create_s3_bucket(bucket_name, args.region)
        
        print("\n" + "="*50)
        print("S3 BUCKET CREATED SUCCESSFULLY!")
        print("="*50)
        print(f"Bucket Name: {bucket_name}")
        print(f"Region: {args.region}")
        print(f"Bucket URL: https://s3.console.aws.amazon.com/s3/buckets/{bucket_name}")
        
        # Upload backup if specified
        if args.upload_backup:
            logger.info(f"Uploading backup from {args.upload_backup}")
            upload_backup_to_s3(bucket_name, args.upload_backup)
            print(f"Backup uploaded to: s3://{bucket_name}/macbook-backup/")
        
        print("\nNext steps:")
        print("1. Configure AWS CLI: aws configure")
        print("2. Upload your backup: aws s3 sync /path/to/backup s3://bucket-name/")
        print("3. Download backup: aws s3 sync s3://bucket-name/ /path/to/restore/")
        print("="*50)
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        exit(1)

if __name__ == "__main__":
    main()
