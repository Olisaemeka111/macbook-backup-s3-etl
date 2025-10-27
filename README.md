# MacBook Backup to S3

This solution provides a comprehensive backup system for your MacBook to AWS S3, allowing you to restore your system to factory settings while preserving your data.

## Overview

This backup solution includes:
- Automated backup scripts for different data types
- S3 bucket configuration with proper security
- Restore scripts for recovering data
- Documentation for the complete process

## Features

- **Incremental Backups**: Only backs up changed files to save time and storage
- **Encryption**: All data is encrypted before upload to S3
- **Compression**: Files are compressed to reduce storage costs
- **Selective Backup**: Choose what to backup (documents, applications, settings, etc.)
- **Restore Capability**: Easy restore process from S3 backup

## Quick Start

1. **Setup AWS Credentials**:
   ```bash
   aws configure
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Backup Settings**:
   ```bash
   cp config/backup_config.example.yaml config/backup_config.yaml
   # Edit the configuration file with your preferences
   ```

4. **Run Full Backup**:
   ```bash
   python backup_macbook.py --full-backup
   ```

5. **Run Incremental Backup**:
   ```bash
   python backup_macbook.py --incremental
   ```

## Backup Types

### Full Backup
- Complete system backup including all user data
- Applications, documents, settings, and system preferences
- Takes longer but ensures complete data preservation

### Incremental Backup
- Only backs up files changed since last backup
- Faster and more cost-effective
- Recommended for regular backups

### Selective Backup
- Choose specific folders or file types to backup
- Useful for backing up only important data

## Restore Process

1. **Factory Reset MacBook** (erase all data)
2. **Install macOS** from recovery mode
3. **Run Restore Script**:
   ```bash
   python restore_from_s3.py --restore-all
   ```

## Security Features

- **Encryption**: AES-256 encryption for all backup data
- **Access Control**: IAM policies restrict S3 access
- **Versioning**: S3 bucket versioning enabled for data protection
- **Lifecycle Policies**: Automatic cleanup of old backups

## Cost Optimization

- **S3 Intelligent Tiering**: Automatic cost optimization
- **Compression**: Reduces storage requirements
- **Lifecycle Policies**: Automatic deletion of old backups
- **Selective Backup**: Only backup what you need

## Monitoring

- **CloudWatch Integration**: Monitor backup status and costs
- **Email Notifications**: Get notified of backup success/failure
- **Logging**: Detailed logs for troubleshooting

## Requirements

- macOS 10.15 or later
- Python 3.8+
- AWS CLI configured
- Sufficient S3 storage quota
- Internet connection for uploads

## File Structure

```
macbook-backup-s3/
├── README.md
├── requirements.txt
├── backup_macbook.py
├── restore_from_s3.py
├── config/
│   ├── backup_config.example.yaml
│   └── backup_config.yaml
├── scripts/
│   ├── setup_s3_bucket.py
│   ├── encrypt_files.py
│   └── compress_data.py
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
└── docs/
    ├── backup-guide.md
    ├── restore-guide.md
    └── troubleshooting.md
```

## Support

For issues or questions, please refer to the documentation in the `docs/` directory or create an issue in the repository.
