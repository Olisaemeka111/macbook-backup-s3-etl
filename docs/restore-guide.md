# MacBook Restore Guide

This guide provides detailed instructions for restoring your MacBook from S3 backup after a factory reset.

## Table of Contents

1. [Pre-Restore Checklist](#pre-restore-checklist)
2. [Restore Process](#restore-process)
3. [Post-Restore Steps](#post-restore-steps)
4. [Troubleshooting](#troubleshooting)
5. [Advanced Restore Options](#advanced-restore-options)

## Pre-Restore Checklist

### ✅ Verify Backup Availability

Before starting the restore process, ensure:

1. **Backup exists in S3**:
   ```bash
   aws s3 ls s3://your-bucket-name/macbook-backups/
   ```

2. **Backup manifest is accessible**:
   ```bash
   aws s3 cp s3://your-bucket-name/macbook-backups/manifest.json ./
   cat manifest.json
   ```

3. **Encryption key is available**:
   ```bash
   ls -la keys/backup_encryption.key
   ```

### ✅ System Requirements

Ensure your restored MacBook has:
- macOS 10.15 or later
- Python 3.8 or later
- AWS CLI installed
- Internet connection
- Sufficient disk space

### ✅ AWS Configuration

Verify AWS credentials:
```bash
aws sts get-caller-identity
aws s3 ls s3://your-bucket-name
```

## Restore Process

### Step 1: Install Required Software

After factory reset, install necessary software:

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python

# Install AWS CLI
curl "https://awscli.amazonaws.com/AWSCLIV2.pkg" -o "AWSCLIV2.pkg"
sudo installer -pkg AWSCLIV2.pkg -target /

# Verify installations
python3 --version
aws --version
```

### Step 2: Download and Setup Restore Tools

```bash
# Download the backup system
git clone https://github.com/your-repo/macbook-backup-s3.git
cd macbook-backup-s3

# Install Python dependencies
pip3 install -r requirements.txt

# Copy configuration file
cp config/backup_config.example.yaml config/backup_config.yaml
```

### Step 3: Configure Restore Settings

Edit `config/backup_config.yaml`:

```yaml
aws:
  access_key_id: "YOUR_AWS_ACCESS_KEY_ID"
  secret_access_key: "YOUR_AWS_SECRET_ACCESS_KEY"
  region: "us-east-1"

s3:
  bucket_name: "your-bucket-name"
  backup_prefix: "macbook-backups"

encryption:
  key_file: "keys/backup_encryption.key"
```

### Step 4: Choose Restore Method

#### Option A: Restore All Data (Recommended)

```bash
# Restore from most recent backup
python3 restore_from_s3.py --restore-latest

# This will restore all backed up files to their original locations
```

#### Option B: Select Specific Backup

```bash
# List available backups
python3 restore_from_s3.py --restore-all

# The script will show available backups and let you choose
```

#### Option C: Selective Restore

```bash
# Restore only specific directories
python3 restore_from_s3.py --restore-selective ~/Documents ~/Pictures

# Useful for gradual restoration
```

### Step 5: Monitor Restore Progress

The restore process will:
- Show progress bars for file downloads
- Log all operations to `restore.log`
- Display success/failure statistics
- Handle errors gracefully

**Monitor progress:**
```bash
# In another terminal
tail -f restore.log

# Check restore status
ps aux | grep restore_from_s3
```

## Post-Restore Steps

### 1. Verify Restored Files

```bash
# Check key directories
ls -la ~/Documents
ls -la ~/Pictures
ls -la ~/Desktop

# Verify file integrity
find ~/Documents -name "*.pdf" | head -5
```

### 2. Reinstall Applications

#### From App Store
- Open App Store
- Sign in with your Apple ID
- Reinstall purchased applications

#### From Original Sources
- Download applications from original websites
- Install using original license keys
- Restore application preferences from backup

### 3. Reconfigure System Settings

#### System Preferences
- **General**: Appearance, language, region
- **Security & Privacy**: Firewall, privacy settings
- **Network**: Wi-Fi, VPN configurations
- **Users & Groups**: User accounts, login items
- **Sharing**: File sharing, screen sharing

#### Application Settings
- **Mail**: Email accounts and settings
- **Calendar**: Calendar accounts
- **Contacts**: Contact synchronization
- **Safari**: Bookmarks, extensions, preferences
- **Terminal**: Shell preferences, aliases

### 4. Restore iCloud Data

```bash
# Sign in to iCloud
# Go to System Preferences > Apple ID > iCloud
# Enable desired services:
# - iCloud Drive
# - Photos
# - Mail
# - Contacts
# - Calendar
# - Safari
```

### 5. Restore Development Environment

If you're a developer:

```bash
# Install Xcode Command Line Tools
xcode-select --install

# Install Homebrew packages
brew install git node python3

# Restore SSH keys
cp ~/restored-files/.ssh/* ~/.ssh/
chmod 600 ~/.ssh/id_rsa
chmod 644 ~/.ssh/id_rsa.pub

# Restore Git configuration
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### 6. Test Critical Applications

Test important applications:
- **Web browsers**: Check bookmarks, extensions
- **Office applications**: Verify documents open correctly
- **Development tools**: Test code compilation
- **Media applications**: Check media files play correctly

## Troubleshooting

### Common Issues

#### Restore Fails to Start

**Problem**: Script fails to initialize
**Solution**:
```bash
# Check Python installation
python3 --version

# Check AWS credentials
aws sts get-caller-identity

# Check configuration file
python3 -c "import yaml; print(yaml.safe_load(open('config/backup_config.yaml')))"
```

#### Encryption Key Issues

**Problem**: "Encryption key file not found"
**Solution**:
```bash
# Verify key file exists
ls -la keys/backup_encryption.key

# If missing, download from secure location
# (You should have saved this separately)
```

#### S3 Access Issues

**Problem**: "Access Denied" errors
**Solution**:
```bash
# Check S3 bucket permissions
aws s3 ls s3://your-bucket-name

# Verify IAM policy
aws iam list-attached-user-policies --user-name your-username
```

#### Large File Restore Issues

**Problem**: Large files fail to restore
**Solution**:
```bash
# Check available disk space
df -h

# Check network connectivity
ping s3.amazonaws.com

# Try restoring in smaller batches
python3 restore_from_s3.py --restore-selective ~/Documents
```

#### Partial Restore Issues

**Problem**: Some files fail to restore
**Solution**:
```bash
# Check restore logs
grep "ERROR" restore.log

# Retry failed files
python3 restore_from_s3.py --restore-selective /path/to/failed/files
```

### Log Analysis

#### Check Restore Logs

```bash
# View recent restore activity
tail -f restore.log

# Search for errors
grep "ERROR" restore.log

# Count successful restores
grep "status.*success" restore.log | wc -l

# Count failed restores
grep "status.*failed" restore.log | wc -l
```

#### Analyze Backup Manifest

```bash
# Download and examine manifest
aws s3 cp s3://your-bucket-name/macbook-backups/manifest.json ./
python3 -c "
import json
with open('manifest.json') as f:
    manifest = json.load(f)
    print(f'Total files: {manifest[\"total_files\"]}')
    print(f'Successful: {manifest[\"successful_backups\"]}')
    print(f'Failed: {manifest[\"failed_backups\"]}')
"
```

## Advanced Restore Options

### Custom Restore Paths

```bash
# Restore to different location
python3 restore_from_s3.py --restore-selective ~/Documents --target-dir /tmp/restore

# Restore specific file types
python3 restore_from_s3.py --restore-selective ~/Documents --file-types pdf,docx
```

### Parallel Restore

```bash
# Restore multiple directories in parallel
python3 restore_from_s3.py --restore-selective ~/Documents ~/Pictures ~/Desktop --parallel
```

### Dry Run Mode

```bash
# Test restore without actually restoring files
python3 restore_from_s3.py --restore-latest --dry-run
```

### Restore Verification

```bash
# Verify restored files against backup
python3 restore_from_s3.py --verify-restore

# This will check file hashes and report discrepancies
```

## Recovery Scenarios

### Scenario 1: Complete System Failure

If your MacBook is completely unusable:

1. **Use another Mac**: Download restore tools on another Mac
2. **Create bootable installer**: Use another Mac to create macOS installer
3. **Factory reset**: Erase and reinstall macOS
4. **Restore data**: Use restore tools to recover your data

### Scenario 2: Partial Data Loss

If only some files are missing:

1. **Identify missing files**: Compare current state with backup manifest
2. **Selective restore**: Restore only missing files
3. **Verify integrity**: Check restored files for corruption

### Scenario 3: Corrupted Backup

If backup is corrupted:

1. **Check backup integrity**: Verify backup manifest
2. **Use alternative backup**: If multiple backups exist, try another one
3. **Partial recovery**: Restore what's possible from corrupted backup

## Best Practices

### Before Restore

1. **Test restore process**: Practice restore on test data
2. **Document restore steps**: Keep notes of what works
3. **Prepare recovery media**: Have macOS installer ready
4. **Backup encryption key**: Store key in multiple secure locations

### During Restore

1. **Monitor progress**: Watch logs and progress bars
2. **Don't interrupt**: Let restore process complete
3. **Check disk space**: Ensure sufficient space available
4. **Network stability**: Use stable internet connection

### After Restore

1. **Verify data**: Check critical files and applications
2. **Test functionality**: Ensure everything works correctly
3. **Update software**: Install latest updates
4. **Set up backups**: Configure regular backup schedule

## Support

### Getting Help

1. **Check logs first**: Always examine log files
2. **AWS documentation**: Refer to AWS S3 restore guides
3. **Community forums**: Check AWS and macOS communities
4. **Professional support**: Consider AWS Professional Services

### Useful Commands

```bash
# Check restore status
ps aux | grep restore

# Monitor disk usage
df -h

# Check network connectivity
ping s3.amazonaws.com

# Verify AWS access
aws s3 ls s3://your-bucket-name

# Check restore logs
tail -f restore.log
```

Remember: Always test your restore process before you need it!


