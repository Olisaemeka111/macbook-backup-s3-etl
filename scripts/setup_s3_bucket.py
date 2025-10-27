#!/usr/bin/env python3
"""
S3 Bucket Setup for MacBook Backup
Creates and configures S3 bucket with proper security settings
"""

import boto3
import json
import yaml
import argparse
import logging
from datetime import datetime
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class S3BucketSetup:
    """Setup S3 bucket for MacBook backup with proper configuration"""
    
    def __init__(self, config_path: str = "config/backup_config.yaml"):
        """Initialize S3 setup with configuration"""
        self.config = self._load_config(config_path)
        self.s3_client = self._setup_s3_client()
        self.s3_resource = boto3.resource('s3')
        
    def _load_config(self, config_path: str):
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
            return config
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {config_path}")
            raise
        except yaml.YAMLError as e:
            logger.error(f"Error parsing configuration file: {e}")
            raise
    
    def _setup_s3_client(self):
        """Setup S3 client with AWS credentials"""
        try:
            session = boto3.Session(
                aws_access_key_id=self.config['aws']['access_key_id'],
                aws_secret_access_key=self.config['aws']['secret_access_key'],
                region_name=self.config['aws']['region']
            )
            return session.client('s3')
        except Exception as e:
            logger.error(f"Error setting up S3 client: {e}")
            raise
    
    def create_bucket(self, bucket_name: str = None):
        """Create S3 bucket with proper configuration"""
        if not bucket_name:
            bucket_name = f"macbook-backup-{datetime.now().strftime('%Y%m%d')}"
        
        try:
            # Check if bucket already exists
            try:
                self.s3_client.head_bucket(Bucket=bucket_name)
                logger.info(f"Bucket {bucket_name} already exists")
                return bucket_name
            except ClientError as e:
                if e.response['Error']['Code'] != '404':
                    raise
            
            # Create bucket
            if self.config['aws']['region'] == 'us-east-1':
                # us-east-1 doesn't need LocationConstraint
                self.s3_client.create_bucket(Bucket=bucket_name)
            else:
                self.s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={
                        'LocationConstraint': self.config['aws']['region']
                    }
                )
            
            logger.info(f"Bucket {bucket_name} created successfully")
            return bucket_name
            
        except ClientError as e:
            logger.error(f"Error creating bucket: {e}")
            raise
    
    def configure_bucket_security(self, bucket_name: str):
        """Configure bucket security settings"""
        try:
            # Enable versioning
            self.s3_client.put_bucket_versioning(
                Bucket=bucket_name,
                VersioningConfiguration={'Status': 'Enabled'}
            )
            logger.info("Bucket versioning enabled")
            
            # Block public access
            self.s3_client.put_public_access_block(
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
            self.s3_client.put_bucket_encryption(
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
            
            # Configure lifecycle policy
            self._setup_lifecycle_policy(bucket_name)
            
        except ClientError as e:
            logger.error(f"Error configuring bucket security: {e}")
            raise
    
    def _setup_lifecycle_policy(self, bucket_name: str):
        """Setup lifecycle policy for backup retention"""
        lifecycle_policy = {
            'Rules': [
                {
                    'ID': 'BackupRetentionPolicy',
                    'Status': 'Enabled',
                    'Filter': {'Prefix': self.config['s3']['backup_prefix']},
                    'Transitions': [
                        {
                            'Days': 30,
                            'StorageClass': 'STANDARD_IA'
                        },
                        {
                            'Days': 90,
                            'StorageClass': 'GLACIER'
                        },
                        {
                            'Days': 365,
                            'StorageClass': 'DEEP_ARCHIVE'
                        }
                    ],
                    'Expiration': {
                        'Days': 2555  # 7 years
                    }
                }
            ]
        }
        
        try:
            self.s3_client.put_bucket_lifecycle_configuration(
                Bucket=bucket_name,
                LifecycleConfiguration=lifecycle_policy
            )
            logger.info("Lifecycle policy configured")
        except ClientError as e:
            logger.error(f"Error setting up lifecycle policy: {e}")
            raise
    
    def create_bucket_policy(self, bucket_name: str):
        """Create bucket policy for secure access"""
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "DenyInsecureConnections",
                    "Effect": "Deny",
                    "Principal": "*",
                    "Action": "s3:*",
                    "Resource": [
                        f"arn:aws:s3:::{bucket_name}",
                        f"arn:aws:s3:::{bucket_name}/*"
                    ],
                    "Condition": {
                        "Bool": {
                            "aws:SecureTransport": "false"
                        }
                    }
                },
                {
                    "Sid": "AllowBackupAccess",
                    "Effect": "Allow",
                    "Principal": {
                        "AWS": f"arn:aws:iam::{self._get_account_id()}:root"
                    },
                    "Action": [
                        "s3:GetObject",
                        "s3:PutObject",
                        "s3:DeleteObject",
                        "s3:ListBucket"
                    ],
                    "Resource": [
                        f"arn:aws:s3:::{bucket_name}",
                        f"arn:aws:s3:::{bucket_name}/*"
                    ]
                }
            ]
        }
        
        try:
            self.s3_client.put_bucket_policy(
                Bucket=bucket_name,
                Policy=json.dumps(policy)
            )
            logger.info("Bucket policy created")
        except ClientError as e:
            logger.error(f"Error creating bucket policy: {e}")
            raise
    
    def _get_account_id(self):
        """Get AWS account ID"""
        try:
            sts_client = boto3.client('sts')
            response = sts_client.get_caller_identity()
            return response['Account']
        except Exception as e:
            logger.error(f"Error getting account ID: {e}")
            return "123456789012"  # Fallback
    
    def setup_monitoring(self, bucket_name: str):
        """Setup CloudWatch monitoring for the bucket"""
        try:
            # Enable CloudWatch metrics
            self.s3_client.put_bucket_metrics_configuration(
                Bucket=bucket_name,
                Id='EntireBucket',
                MetricsConfiguration={
                    'Id': 'EntireBucket',
                    'Status': 'Enabled'
                }
            )
            logger.info("CloudWatch metrics enabled")
            
        except ClientError as e:
            logger.error(f"Error setting up monitoring: {e}")
            raise
    
    def create_iam_policy(self, bucket_name: str):
        """Create IAM policy for backup operations"""
        policy_document = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": [
                        "s3:GetObject",
                        "s3:PutObject",
                        "s3:DeleteObject",
                        "s3:ListBucket"
                    ],
                    "Resource": [
                        f"arn:aws:s3:::{bucket_name}",
                        f"arn:aws:s3:::{bucket_name}/*"
                    ]
                },
                {
                    "Effect": "Allow",
                    "Action": [
                        "s3:GetBucketVersioning",
                        "s3:PutBucketVersioning"
                    ],
                    "Resource": f"arn:aws:s3:::{bucket_name}"
                }
            ]
        }
        
        policy_name = f"MacBookBackupPolicy-{bucket_name}"
        
        try:
            iam_client = boto3.client('iam')
            response = iam_client.create_policy(
                PolicyName=policy_name,
                PolicyDocument=json.dumps(policy_document),
                Description=f"IAM policy for MacBook backup to {bucket_name}"
            )
            
            policy_arn = response['Policy']['Arn']
            logger.info(f"IAM policy created: {policy_arn}")
            return policy_arn
            
        except ClientError as e:
            logger.error(f"Error creating IAM policy: {e}")
            raise
    
    def setup_complete(self, bucket_name: str = None):
        """Complete S3 setup process"""
        try:
            # Create bucket
            bucket_name = self.create_bucket(bucket_name)
            
            # Configure security
            self.configure_bucket_security(bucket_name)
            
            # Create bucket policy
            self.create_bucket_policy(bucket_name)
            
            # Setup monitoring
            self.setup_monitoring(bucket_name)
            
            # Create IAM policy
            policy_arn = self.create_iam_policy(bucket_name)
            
            logger.info("S3 setup completed successfully!")
            logger.info(f"Bucket name: {bucket_name}")
            logger.info(f"IAM policy ARN: {policy_arn}")
            
            return {
                'bucket_name': bucket_name,
                'policy_arn': policy_arn,
                'region': self.config['aws']['region']
            }
            
        except Exception as e:
            logger.error(f"S3 setup failed: {e}")
            raise

def main():
    """Main function for S3 setup"""
    parser = argparse.ArgumentParser(description='Setup S3 bucket for MacBook backup')
    parser.add_argument('--bucket-name', help='Custom bucket name')
    parser.add_argument('--config', default='config/backup_config.yaml', help='Configuration file path')
    
    args = parser.parse_args()
    
    try:
        setup = S3BucketSetup(args.config)
        result = setup.setup_complete(args.bucket_name)
        
        print("\n" + "="*50)
        print("S3 SETUP COMPLETED SUCCESSFULLY!")
        print("="*50)
        print(f"Bucket Name: {result['bucket_name']}")
        print(f"Region: {result['region']}")
        print(f"IAM Policy ARN: {result['policy_arn']}")
        print("\nNext steps:")
        print("1. Update your backup_config.yaml with the bucket name")
        print("2. Attach the IAM policy to your user/role")
        print("3. Run the backup script: python backup_macbook.py --full-backup")
        print("="*50)
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        exit(1)

if __name__ == "__main__":
    main()


