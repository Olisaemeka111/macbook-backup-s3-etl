#!/bin/bash

# Check Backup and Upload Status
# This script shows the current status of your backup and upload

BUCKET_NAME="macbook-backup-olisa-20251027"
BACKUP_PATH="$HOME/Desktop/MacBook_Backup_20251027_193639"

echo "📊 MacBook Backup Status Check"
echo "=============================="

# Check local backup
if [ -d "$BACKUP_PATH" ]; then
    BACKUP_SIZE=$(du -sh "$BACKUP_PATH" | cut -f1)
    echo "✅ Local Backup: $BACKUP_SIZE at $BACKUP_PATH"
    
    # Count files in backup
    FILE_COUNT=$(find "$BACKUP_PATH" -type f | wc -l)
    echo "📁 Files in backup: $FILE_COUNT"
else
    echo "❌ Local backup not found at $BACKUP_PATH"
    echo "Available backups:"
    ls -la ~/Desktop/ | grep MacBook
fi

echo ""

# Check S3 bucket
if aws s3 ls "s3://$BUCKET_NAME" &> /dev/null; then
    echo "✅ S3 Bucket: s3://$BUCKET_NAME exists"
    
    # Count files in S3
    S3_FILE_COUNT=$(aws s3 ls "s3://$BUCKET_NAME/macbook-backup/" --recursive | wc -l)
    echo "☁️  Files in S3: $S3_FILE_COUNT"
    
    # Show S3 usage
    echo "📊 S3 Storage Usage:"
    aws s3 ls "s3://$BUCKET_NAME/macbook-backup/" --recursive --human-readable --summarize | tail -2
else
    echo "❌ S3 Bucket not found: s3://$BUCKET_NAME"
fi

echo ""

# Check upload processes
if pgrep -f "aws s3 sync" > /dev/null; then
    echo "🔄 Upload in progress..."
    echo "Processes:"
    ps aux | grep "aws s3 sync" | grep -v grep
else
    echo "⏹️  No active upload processes"
fi

echo ""

# Show recent upload activity
echo "📈 Recent S3 Activity:"
aws s3 ls "s3://$BUCKET_NAME/macbook-backup/" --recursive | tail -5

echo ""
echo "🎯 Next Steps:"
echo "1. Wait for upload to complete"
echo "2. Verify all files are uploaded"
echo "3. Factory reset your MacBook"
echo "4. Download and restore from S3"
