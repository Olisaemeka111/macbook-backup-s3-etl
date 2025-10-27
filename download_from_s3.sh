#!/bin/bash

# Download MacBook Backup from S3
# This script downloads your backup from S3 for restore

BUCKET_NAME="macbook-backup-olisa-20251027"
RESTORE_PATH="$HOME/Desktop/MacBook_Restore_$(date +%Y%m%d_%H%M%S)"

echo "🔄 Starting download from S3..."
echo "📁 Bucket: s3://$BUCKET_NAME"
echo "📂 Destination: $RESTORE_PATH"

# Check AWS CLI
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Please install it first."
    exit 1
fi

# Create restore directory
mkdir -p "$RESTORE_PATH"

# Download backup from S3
echo "📥 Downloading backup from S3..."
aws s3 sync "s3://$BUCKET_NAME/macbook-backup/" "$RESTORE_PATH" --progress

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Download completed successfully!"
    echo "📁 Backup location: $RESTORE_PATH"
    echo ""
    echo "🔄 To restore your MacBook:"
    echo "1. Run the restore script: $RESTORE_PATH/restore.sh"
    echo "2. Or manually copy files back to their original locations"
    echo ""
    echo "📋 Restore script commands:"
    echo "cd $RESTORE_PATH"
    echo "./restore.sh"
else
    echo "❌ Download failed!"
    exit 1
fi
