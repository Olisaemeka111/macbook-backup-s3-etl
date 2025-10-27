#!/bin/bash

# Copy MacBook Backup to External Disk
# This script copies your backup to the external "New Volume" disk

BACKUP_SOURCE="$HOME/Desktop/MacBook_Backup_20251027_193639"
EXTERNAL_DISK="/Volumes/New Volume"
BACKUP_DESTINATION="$EXTERNAL_DISK/MacBook_Backup_20251027_193639"

echo "🚀 Starting backup copy to external disk..."
echo "📁 Source: $BACKUP_SOURCE"
echo "📂 Destination: $BACKUP_DESTINATION"

# Check if backup exists
if [ ! -d "$BACKUP_SOURCE" ]; then
    echo "❌ Backup directory not found: $BACKUP_SOURCE"
    exit 1
fi

# Check if external disk is mounted
if [ ! -d "$EXTERNAL_DISK" ]; then
    echo "❌ External disk 'New Volume' not found!"
    echo "Please connect your external disk and ensure it's mounted as 'New Volume'"
    exit 1
fi

# Check available space on external disk
AVAILABLE_SPACE=$(df -h "$EXTERNAL_DISK" | awk 'NR==2 {print $4}')
BACKUP_SIZE=$(du -sh "$BACKUP_SOURCE" | cut -f1)

echo "📊 Backup size: $BACKUP_SIZE"
echo "💾 Available space on external disk: $AVAILABLE_SPACE"

# Copy backup with progress
echo "📤 Copying backup to external disk..."
rsync -av --progress "$BACKUP_SOURCE" "$EXTERNAL_DISK/"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Backup copied successfully to external disk!"
    echo "📁 Location: $BACKUP_DESTINATION"
    echo ""
    echo "🔄 To restore from external disk after factory reset:"
    echo "1. Connect external disk"
    echo "2. Run: $BACKUP_DESTINATION/restore.sh"
    echo ""
    echo "⚠️  Keep this external disk safe - it contains ALL your data!"
else
    echo "❌ Copy failed!"
    exit 1
fi



