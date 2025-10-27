# Quick Start Guide

Get your MacBook backed up to S3 in 5 simple steps!

## Step 1: Install Dependencies

```bash
# Install Python dependencies
pip3 install -r requirements.txt

# Install AWS CLI (if not already installed)
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /
```

## Step 2: Configure AWS

```bash
# Configure AWS credentials
aws configure

# Enter your credentials:
# AWS Access Key ID: [Your Access Key]
# AWS Secret Access Key: [Your Secret Key]
# Default region name: us-east-1
# Default output format: json
```

## Step 3: Setup S3 Bucket

```bash
# Run the S3 setup script
python3 scripts/setup_s3_bucket.py

# This creates a secure S3 bucket with encryption and lifecycle policies
```

## Step 4: Configure Backup

```bash
# Copy and edit configuration
cp config/backup_config.example.yaml config/backup_config.yaml

# Edit the configuration file
nano config/backup_config.yaml

# Update:
# - AWS credentials
# - S3 bucket name
# - Directories to backup
```

## Step 5: Run Backup

```bash
# Full backup (recommended for first time)
python3 backup_macbook.py --full-backup

# Or incremental backup (for regular backups)
python3 backup_macbook.py --incremental
```

## That's It! 🎉

Your MacBook is now backed up to S3. Check the logs:

```bash
# View backup progress
tail -f backup.log

# Check S3 bucket
aws s3 ls s3://your-bucket-name/macbook-backups/
```

## Next Steps

1. **Set up regular backups**: Run incremental backups daily
2. **Test restore process**: Practice restoring files
3. **Monitor costs**: Keep track of S3 storage costs
4. **Read full documentation**: Check `docs/backup-guide.md`

## Need Help?

- **Backup Guide**: `docs/backup-guide.md`
- **Restore Guide**: `docs/restore-guide.md`
- **Troubleshooting**: `docs/troubleshooting.md`

## Quick Commands

```bash
# Full backup
python3 backup_macbook.py --full-backup

# Incremental backup
python3 backup_macbook.py --incremental

# Selective backup
python3 backup_macbook.py --selective ~/Documents ~/Pictures

# Restore latest backup
python3 restore_from_s3.py --restore-latest

# Restore all data
python3 restore_from_s3.py --restore-all
```

Happy backing up! 🚀


