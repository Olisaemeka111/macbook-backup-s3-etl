# MacBook Backup and Restore Guide

This guide walks you through the complete process of backing up your MacBook to AWS S3 and restoring it after a factory reset.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Setup](#initial-setup)
3. [Backup Process](#backup-process)
4. [Factory Reset Process](#factory-reset-process)
5. [Restore Process](#restore-process)
6. [Troubleshooting](#troubleshooting)
7. [Best Practices](#best-practices)

## Prerequisites

### Software Requirements
- macOS 10.15 or later
- Python 3.8 or later
- AWS CLI
- Internet connection

### AWS Requirements
- AWS account with S3 access
- AWS credentials configured
- Sufficient S3 storage quota

### Data Requirements
- Estimate your backup size (check with `du -sh ~/Documents ~/Desktop ~/Pictures`)
- Ensure you have enough AWS S3 storage quota
- Plan for backup costs (S3 pricing varies by region)

## Initial Setup

### 1. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install AWS CLI (if not already installed)
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /
```

### 2. Configure AWS Credentials

```bash
# Configure AWS CLI
aws configure

# Enter your credentials:
# AWS Access Key ID: [Your Access Key]
# AWS Secret Access Key: [Your Secret Key]
# Default region name: us-east-1
# Default output format: json
```

### 3. Setup S3 Bucket

```bash
# Run the S3 setup script
python scripts/setup_s3_bucket.py

# This will:
# - Create an S3 bucket
# - Configure security settings
# - Set up encryption
# - Create lifecycle policies
# - Generate IAM policies
```

### 4. Configure Backup Settings

```bash
# Copy the example configuration
cp config/backup_config.example.yaml config/backup_config.yaml

# Edit the configuration file
nano config/backup_config.yaml
```

**Important Configuration Items:**
- Update AWS credentials
- Set your S3 bucket name
- Choose directories to backup
- Set file size limits
- Configure retention policies

## Backup Process

### Full Backup (Recommended for First Time)

```bash
# Run a complete backup
python backup_macbook.py --full-backup

# This will backup:
# - All configured directories
# - All specified file types
# - System preferences
# - Application data
```

### Incremental Backup (For Regular Backups)

```bash
# Run incremental backup (only changed files)
python backup_macbook.py --incremental

# This is faster and more cost-effective
# Run this regularly (daily/weekly)
```

### Selective Backup

```bash
# Backup only specific paths
python backup_macbook.py --selective ~/Documents ~/Pictures

# Useful for backing up only important data
```

### Backup Monitoring

The backup process includes:
- Progress bars for file uploads
- Detailed logging
- Error handling and retry logic
- Backup manifest generation

**Check backup status:**
```bash
# View backup logs
tail -f backup.log

# Check S3 bucket contents
aws s3 ls s3://your-bucket-name/macbook-backups/
```

## Factory Reset Process

### 1. Verify Backup Completion

Before proceeding with factory reset:
- Ensure your backup completed successfully
- Check the backup manifest in S3
- Verify critical files are backed up

### 2. Create Recovery Media

```bash
# Create a bootable macOS installer
sudo /Applications/Install\ macOS\ Ventura.app/Contents/Resources/createinstallmedia --volume /Volumes/MyVolume
```

### 3. Perform Factory Reset

1. **Backup your MacBook** (already done)
2. **Sign out of iCloud** and other services
3. **Restart** and hold `Command + R` to enter Recovery Mode
4. **Open Disk Utility** and erase your startup disk
5. **Reinstall macOS** from Recovery Mode
6. **Complete initial setup** (create new user account)

## Restore Process

### 1. Install Required Software

After factory reset, you'll need to reinstall:
```bash
# Install Python
brew install python

# Install AWS CLI
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Configure AWS Credentials

```bash
# Reconfigure AWS CLI
aws configure
```

### 3. Restore from Backup

#### Restore All Data (Recommended)

```bash
# Restore from most recent backup
python restore_from_s3.py --restore-latest

# Or select specific backup
python restore_from_s3.py --restore-all
```

#### Selective Restore

```bash
# Restore only specific directories
python restore_from_s3.py --restore-selective ~/Documents ~/Pictures

# Useful if you want to restore gradually
```

### 4. Post-Restore Steps

1. **Verify restored files** in their original locations
2. **Reinstall applications** from App Store or original sources
3. **Reconfigure system preferences** as needed
4. **Test critical applications** and data
5. **Set up regular backups** for the future

## Troubleshooting

### Common Issues

#### Backup Fails
```bash
# Check AWS credentials
aws sts get-caller-identity

# Check S3 bucket permissions
aws s3 ls s3://your-bucket-name

# Check network connectivity
ping s3.amazonaws.com
```

#### Restore Fails
```bash
# Verify encryption key exists
ls -la keys/backup_encryption.key

# Check backup manifest
aws s3 cp s3://your-bucket-name/macbook-backups/manifest.json ./
cat manifest.json
```

#### Large File Issues
- Increase `max_file_size` in configuration
- Use selective backup for large files
- Consider splitting large files

#### Network Issues
- Use AWS CLI with retry configuration
- Consider using AWS Transfer Family for large uploads
- Monitor network usage during backup

### Log Analysis

```bash
# View backup logs
tail -f backup.log

# View restore logs
tail -f restore.log

# Check for specific errors
grep "ERROR" backup.log
grep "ERROR" restore.log
```

### Performance Optimization

#### For Large Backups
- Increase `max_workers` in configuration
- Use AWS Transfer Family for large files
- Consider using S3 Transfer Acceleration

#### For Slow Networks
- Reduce `max_workers` to avoid overwhelming connection
- Use compression to reduce data transfer
- Consider incremental backups

## Best Practices

### Backup Strategy

1. **Regular Backups**: Run incremental backups daily
2. **Full Backups**: Run full backup monthly
3. **Test Restores**: Periodically test restore process
4. **Monitor Costs**: Keep track of S3 storage costs
5. **Retention Policy**: Set appropriate retention periods

### Security

1. **Encryption**: All data is encrypted before upload
2. **Access Control**: Use IAM policies for S3 access
3. **Key Management**: Store encryption keys securely
4. **Network Security**: Use HTTPS for all transfers

### Cost Optimization

1. **Lifecycle Policies**: Automatically move old backups to cheaper storage
2. **Compression**: Reduces storage and transfer costs
3. **Selective Backup**: Only backup what you need
4. **Monitoring**: Track storage usage and costs

### Data Management

1. **File Organization**: Keep important files in organized directories
2. **Cleanup**: Regularly clean up unnecessary files
3. **Documentation**: Keep track of what's backed up
4. **Testing**: Regularly test backup and restore processes

## Support

### Getting Help

1. **Check Logs**: Always check log files first
2. **AWS Documentation**: Refer to AWS S3 documentation
3. **Community Support**: Check AWS forums and Stack Overflow
4. **Professional Support**: Consider AWS Professional Services for complex issues

### Useful Commands

```bash
# Check backup status
aws s3 ls s3://your-bucket-name/macbook-backups/ --recursive

# Download backup manifest
aws s3 cp s3://your-bucket-name/macbook-backups/manifest.json ./

# Check S3 bucket size
aws s3api list-objects-v2 --bucket your-bucket-name --query 'sum(Contents[].Size)'

# Monitor costs
aws ce get-cost-and-usage --time-period Start=2023-01-01,End=2023-01-31 --granularity MONTHLY --metrics BlendedCost
```

Remember: Always test your backup and restore process before relying on it for critical data!


