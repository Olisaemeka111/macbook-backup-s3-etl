#!/bin/bash

# Upload MacBook Backup to S3
# This script uploads your backup to the S3 bucket

BUCKET_NAME="macbook-backup-olisa-20251027"
BACKUP_PATH="$HOME/Desktop/MacBook_Backup_20251027_193639"

echo "🚀 Starting upload to S3..."
echo "📁 Bucket: s3://$BUCKET_NAME"
echo "📂 Source: $BACKUP_PATH"

# Check if backup exists
if [ ! -d "$BACKUP_PATH" ]; then
    echo "❌ Backup directory not found: $BACKUP_PATH"
    exit 1
fi

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Please install it first."
    exit 1
fi

# Upload backup to S3
echo "📤 Uploading backup to S3..."
aws s3 sync "$BACKUP_PATH" "s3://$BUCKET_NAME/macbook-backup/" --progress

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Upload completed successfully!"
    echo "📁 Backup location: s3://$BUCKET_NAME/macbook-backup/"
    echo "🌐 AWS Console: https://s3.console.aws.amazon.com/s3/buckets/$BUCKET_NAME"
    echo ""
    echo "📋 To download backup later:"
    echo "aws s3 sync s3://$BUCKET_NAME/macbook-backup/ /path/to/restore/"
else
    echo "❌ Upload failed!"
    exit 1
fi
