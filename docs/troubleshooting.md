# Troubleshooting Guide

This guide helps you resolve common issues with the MacBook backup and restore system.

## Table of Contents

1. [Backup Issues](#backup-issues)
2. [Restore Issues](#restore-issues)
3. [S3 and AWS Issues](#s3-and-aws-issues)
4. [Network Issues](#network-issues)
5. [Performance Issues](#performance-issues)
6. [Security Issues](#security-issues)
7. [General Troubleshooting](#general-troubleshooting)

## Backup Issues

### Backup Fails to Start

**Symptoms**: Script exits immediately or shows error messages
**Causes**: Configuration issues, missing dependencies, AWS credentials

**Solutions**:

1. **Check Python installation**:
   ```bash
   python3 --version
   # Should show Python 3.8 or later
   ```

2. **Verify dependencies**:
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Check configuration file**:
   ```bash
   python3 -c "import yaml; print(yaml.safe_load(open('config/backup_config.yaml')))"
   ```

4. **Verify AWS credentials**:
   ```bash
   aws sts get-caller-identity
   ```

### Backup Stops Mid-Process

**Symptoms**: Backup starts but stops unexpectedly
**Causes**: Network issues, disk space, file permissions

**Solutions**:

1. **Check disk space**:
   ```bash
   df -h
   # Ensure sufficient space for temporary files
   ```

2. **Check network connectivity**:
   ```bash
   ping s3.amazonaws.com
   ```

3. **Check file permissions**:
   ```bash
   ls -la config/backup_config.yaml
   ls -la keys/backup_encryption.key
   ```

4. **Resume backup**:
   ```bash
   # Run incremental backup to resume
   python3 backup_macbook.py --incremental
   ```

### Large Files Fail to Backup

**Symptoms**: Small files backup successfully, large files fail
**Causes**: File size limits, network timeouts, memory issues

**Solutions**:

1. **Increase file size limit**:
   ```yaml
   # In backup_config.yaml
   backup:
     max_file_size: 5000  # Increase from 1000 MB
   ```

2. **Reduce concurrent workers**:
   ```yaml
   # In backup_config.yaml
   backup:
     max_workers: 5  # Reduce from 10
   ```

3. **Use selective backup for large files**:
   ```bash
   python3 backup_macbook.py --selective /path/to/large/files
   ```

### Backup Takes Too Long

**Symptoms**: Backup process is extremely slow
**Causes**: Network speed, large number of files, inefficient compression

**Solutions**:

1. **Check network speed**:
   ```bash
   speedtest-cli
   ```

2. **Optimize compression**:
   ```yaml
   # In backup_config.yaml
   compression:
     type: "lzma"  # Better compression, slower
     # or
     type: "gzip"  # Faster compression, larger files
   ```

3. **Exclude unnecessary files**:
   ```yaml
   # In backup_config.yaml
   backup:
     exclude_patterns:
       - "*.tmp"
       - "*.cache"
       - "node_modules"
       - ".git"
   ```

## Restore Issues

### Restore Fails to Start

**Symptoms**: Restore script exits immediately
**Causes**: Missing encryption key, AWS credentials, configuration issues

**Solutions**:

1. **Check encryption key**:
   ```bash
   ls -la keys/backup_encryption.key
   # File should exist and be readable
   ```

2. **Verify AWS credentials**:
   ```bash
   aws sts get-caller-identity
   ```

3. **Check S3 bucket access**:
   ```bash
   aws s3 ls s3://your-bucket-name
   ```

### Files Restore to Wrong Locations

**Symptoms**: Files appear in unexpected directories
**Causes**: Path mapping issues, directory structure changes

**Solutions**:

1. **Check restore logs**:
   ```bash
   grep "local_path" restore.log
   ```

2. **Verify directory structure**:
   ```bash
   ls -la ~/Documents
   ls -la ~/Pictures
   ```

3. **Manual file organization**:
   ```bash
   # Move files to correct locations
   mv ~/restored-files/Documents/* ~/Documents/
   ```

### Partial Restore Failure

**Symptoms**: Some files restore successfully, others fail
**Causes**: Network issues, file corruption, permissions

**Solutions**:

1. **Check restore logs**:
   ```bash
   grep "ERROR" restore.log
   grep "failed" restore.log
   ```

2. **Retry failed files**:
   ```bash
   # Extract failed file paths from logs
   grep "failed" restore.log | awk '{print $2}' > failed_files.txt
   
   # Retry restore for failed files
   python3 restore_from_s3.py --restore-selective $(cat failed_files.txt)
   ```

3. **Check file permissions**:
   ```bash
   ls -la ~/Documents
   # Ensure directories are writable
   ```

## S3 and AWS Issues

### Access Denied Errors

**Symptoms**: "Access Denied" or "Forbidden" errors
**Causes**: IAM permissions, bucket policies, credentials

**Solutions**:

1. **Check IAM permissions**:
   ```bash
   aws iam list-attached-user-policies --user-name your-username
   ```

2. **Verify bucket policy**:
   ```bash
   aws s3api get-bucket-policy --bucket your-bucket-name
   ```

3. **Test S3 access**:
   ```bash
   aws s3 ls s3://your-bucket-name
   aws s3 cp test.txt s3://your-bucket-name/test.txt
   ```

### Bucket Not Found

**Symptoms**: "Bucket not found" errors
**Causes**: Wrong bucket name, region mismatch, bucket deleted

**Solutions**:

1. **Verify bucket name**:
   ```bash
   aws s3 ls
   # List all buckets
   ```

2. **Check region**:
   ```bash
   aws configure get region
   # Should match bucket region
   ```

3. **Recreate bucket**:
   ```bash
   python3 scripts/setup_s3_bucket.py --bucket-name your-bucket-name
   ```

### S3 Upload Failures

**Symptoms**: Files fail to upload to S3
**Causes**: Network issues, file size limits, S3 service issues

**Solutions**:

1. **Check S3 service status**:
   ```bash
   # Visit AWS Service Health Dashboard
   # https://status.aws.amazon.com/
   ```

2. **Test S3 connectivity**:
   ```bash
   aws s3 cp test.txt s3://your-bucket-name/test.txt
   ```

3. **Use S3 Transfer Acceleration**:
   ```yaml
   # In backup_config.yaml
   s3:
     use_transfer_acceleration: true
   ```

## Network Issues

### Slow Upload/Download Speeds

**Symptoms**: Backup/restore takes extremely long
**Causes**: Network bandwidth, latency, congestion

**Solutions**:

1. **Check network speed**:
   ```bash
   speedtest-cli
   ```

2. **Use wired connection**:
   - Connect MacBook to Ethernet if possible
   - Avoid Wi-Fi for large transfers

3. **Optimize transfer settings**:
   ```yaml
   # In backup_config.yaml
   backup:
     max_workers: 5  # Reduce concurrent transfers
   ```

### Connection Timeouts

**Symptoms**: Network connections timeout during transfer
**Causes**: Network instability, firewall issues, AWS limits

**Solutions**:

1. **Check network stability**:
   ```bash
   ping -c 10 s3.amazonaws.com
   ```

2. **Configure AWS CLI retries**:
   ```bash
   aws configure set default.max_attempts 10
   aws configure set default.retry_mode adaptive
   ```

3. **Use smaller batch sizes**:
   ```yaml
   # In backup_config.yaml
   backup:
     batch_size: 100  # Reduce from default
   ```

## Performance Issues

### High CPU Usage

**Symptoms**: Backup/restore uses excessive CPU
**Causes**: Compression, encryption, concurrent operations

**Solutions**:

1. **Reduce concurrent workers**:
   ```yaml
   # In backup_config.yaml
   backup:
     max_workers: 3  # Reduce from 10
   ```

2. **Disable compression for testing**:
   ```yaml
   # In backup_config.yaml
   compression:
     type: "none"
   ```

3. **Monitor system resources**:
   ```bash
   top -o cpu
   # Monitor CPU usage during backup
   ```

### High Memory Usage

**Symptoms**: System becomes slow, memory warnings
**Causes**: Large files, concurrent operations, memory leaks

**Solutions**:

1. **Reduce concurrent operations**:
   ```yaml
   # In backup_config.yaml
   backup:
     max_workers: 2  # Further reduce
   ```

2. **Process files in smaller batches**:
   ```yaml
   # In backup_config.yaml
   backup:
     batch_size: 50  # Reduce batch size
   ```

3. **Monitor memory usage**:
   ```bash
   top -o rsize
   # Monitor memory usage
   ```

## Security Issues

### Encryption Key Problems

**Symptoms**: "Invalid encryption key" errors
**Causes**: Corrupted key file, wrong key, key mismatch

**Solutions**:

1. **Verify key file integrity**:
   ```bash
   ls -la keys/backup_encryption.key
   # Check file size and permissions
   ```

2. **Test key with small file**:
   ```bash
   echo "test" > test.txt
   python3 -c "
   from cryptography.fernet import Fernet
   with open('keys/backup_encryption.key', 'rb') as f:
       key = f.read()
   fernet = Fernet(key)
   encrypted = fernet.encrypt(b'test')
   print('Key works:', fernet.decrypt(encrypted))
   "
   ```

3. **Regenerate key if necessary**:
   ```bash
   # WARNING: This will make existing backups unusable
   rm keys/backup_encryption.key
   python3 backup_macbook.py --full-backup
   ```

### Permission Denied Errors

**Symptoms**: "Permission denied" when accessing files
**Causes**: File permissions, directory permissions, system restrictions

**Solutions**:

1. **Check file permissions**:
   ```bash
   ls -la ~/Documents
   # Check if files are readable
   ```

2. **Fix directory permissions**:
   ```bash
   chmod 755 ~/Documents
   chmod 755 ~/Pictures
   ```

3. **Run with appropriate permissions**:
   ```bash
   # For system files, may need sudo
   sudo python3 backup_macbook.py --selective /System/Library
   ```

## General Troubleshooting

### Log Analysis

**Check backup logs**:
```bash
# View recent backup activity
tail -f backup.log

# Search for errors
grep "ERROR" backup.log

# Count successful operations
grep "success" backup.log | wc -l
```

**Check restore logs**:
```bash
# View recent restore activity
tail -f restore.log

# Search for errors
grep "ERROR" restore.log

# Check restore statistics
grep "status.*success" restore.log | wc -l
grep "status.*failed" restore.log | wc -l
```

### System Diagnostics

**Check system resources**:
```bash
# Check disk space
df -h

# Check memory usage
top -o rsize

# Check network interfaces
ifconfig

# Check running processes
ps aux | grep python
```

**Check AWS configuration**:
```bash
# Check AWS credentials
aws sts get-caller-identity

# Check S3 bucket
aws s3 ls s3://your-bucket-name

# Check IAM permissions
aws iam list-attached-user-policies --user-name your-username
```

### Recovery Procedures

**If backup fails completely**:
1. Check logs for specific error messages
2. Verify AWS credentials and permissions
3. Test with small selective backup
4. Contact AWS support if S3 issues persist

**If restore fails completely**:
1. Verify encryption key is correct
2. Check backup manifest integrity
3. Test with small selective restore
4. Consider using alternative backup if available

**If system becomes unresponsive**:
1. Stop backup/restore process
2. Check system resources
3. Restart if necessary
4. Resume with reduced concurrency

### Getting Help

**Self-Help Resources**:
1. Check this troubleshooting guide
2. Review AWS S3 documentation
3. Check macOS backup documentation
4. Search AWS community forums

**Professional Support**:
1. AWS Support (if you have support plan)
2. AWS Professional Services
3. Local IT support
4. Apple Support (for macOS issues)

**Useful Commands**:
```bash
# Check system status
system_profiler SPSoftwareDataType

# Check network status
netstat -rn

# Check disk usage
du -sh ~/Documents ~/Pictures ~/Desktop

# Check AWS configuration
aws configure list

# Check S3 bucket status
aws s3api head-bucket --bucket your-bucket-name
```

Remember: Always test your backup and restore process before relying on it for critical data!


