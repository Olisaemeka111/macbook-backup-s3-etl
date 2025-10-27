#!/bin/bash

# Enhanced Upload MacBook Backup to S3
# This script uploads your backup to the S3 bucket with better error handling

BUCKET_NAME="macbook-backup-olisa-20251027"
BACKUP_PATH="$HOME/Desktop/MacBook_Backup_20251027_193639"

echo "🚀 Starting enhanced upload to S3..."
echo "📁 Bucket: s3://$BUCKET_NAME"
echo "📂 Source: $BACKUP_PATH"

# Check if backup exists
if [ ! -d "$BACKUP_PATH" ]; then
    echo "❌ Backup directory not found: $BACKUP_PATH"
    echo "Available backups:"
    ls -la ~/Desktop/ | grep MacBook
    exit 1
fi

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Please install it first."
    exit 1
fi

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials not configured. Please run 'aws configure'"
    exit 1
fi

# Check S3 bucket exists
if ! aws s3 ls "s3://$BUCKET_NAME" &> /dev/null; then
    echo "❌ S3 bucket not found: $BUCKET_NAME"
    echo "Creating bucket..."
    aws s3 mb "s3://$BUCKET_NAME"
fi

# Show backup size
BACKUP_SIZE=$(du -sh "$BACKUP_PATH" | cut -f1)
echo "📊 Backup size: $BACKUP_SIZE"

# Upload backup to S3 with multipart upload for large files
echo "📤 Uploading backup to S3 (this may take a while)..."
echo "⏳ Starting upload at $(date)"

# Use s3 sync with proper configuration for large files
aws configure set default.s3.multipart_threshold 64MB
aws configure set default.s3.multipart_chunksize 16MB
aws configure set default.s3.max_concurrent_requests 10

# Upload with detailed output
aws s3 sync "$BACKUP_PATH" "s3://$BUCKET_NAME/macbook-backup/" \
    --storage-class STANDARD \
    --metadata "backup-date=$(date -u +%Y-%m-%dT%H:%M:%SZ),backup-size=$BACKUP_SIZE"

UPLOAD_EXIT_CODE=$?

echo "⏳ Upload completed at $(date)"

if [ $UPLOAD_EXIT_CODE -eq 0 ]; then
    echo ""
    echo "✅ Upload completed successfully!"
    echo "📁 Backup location: s3://$BUCKET_NAME/macbook-backup/"
    echo "🌐 AWS Console: https://s3.console.aws.amazon.com/s3/buckets/$BUCKET_NAME"
    
    # Show upload summary
    echo ""
    echo "📊 Upload Summary:"
    aws s3 ls "s3://$BUCKET_NAME/macbook-backup/" --recursive --human-readable --summarize
    
    echo ""
    echo "📋 To download backup later:"
    echo "aws s3 sync s3://$BUCKET_NAME/macbook-backup/ /path/to/restore/"
    echo ""
    echo "🔄 Or use the download script:"
    echo "./download_from_s3.sh"
else
    echo "❌ Upload failed with exit code: $UPLOAD_EXIT_CODE"
    echo "💡 Try running the upload again or check your internet connection"
    exit 1
fi
