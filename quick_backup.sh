#!/bin/bash

# Quick MacBook Backup to External Disk
# Simple command to backup everything to "New Volume"

# Make sure your external disk is mounted as "New Volume"
EXTERNAL_DISK="/Volumes/New Volume"

if [ ! -d "$EXTERNAL_DISK" ]; then
    echo "❌ External disk 'New Volume' not found!"
    echo "Please connect your external disk and ensure it's mounted as 'New Volume'"
    exit 1
fi

echo "🚀 Starting MacBook backup to external disk..."
echo "📁 Destination: $EXTERNAL_DISK"

# Create backup directory with timestamp
BACKUP_DIR="$EXTERNAL_DISK/MacBook_Backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "📂 Backup directory: $BACKUP_DIR"

# Backup all user data
echo "📋 Backing up user data..."
rsync -av --progress "$HOME/Documents" "$BACKUP_DIR/"
rsync -av --progress "$HOME/Desktop" "$BACKUP_DIR/"
rsync -av --progress "$HOME/Downloads" "$BACKUP_DIR/"
rsync -av --progress "$HOME/Pictures" "$BACKUP_DIR/"
rsync -av --progress "$HOME/Movies" "$BACKUP_DIR/"
rsync -av --progress "$HOME/Music" "$BACKUP_DIR/"

# Backup applications
echo "📱 Backing up applications..."
rsync -av --progress "$HOME/Applications" "$BACKUP_DIR/"
sudo rsync -av --progress "/Applications" "$BACKUP_DIR/"

# Backup system preferences
echo "⚙️ Backing up preferences..."
rsync -av --progress "$HOME/Library/Preferences" "$BACKUP_DIR/"
rsync -av --progress "$HOME/Library/Application Support" "$BACKUP_DIR/"

# Backup keychains and SSH keys
echo "🔐 Backing up keychains and SSH keys..."
rsync -av --progress "$HOME/Library/Keychains" "$BACKUP_DIR/"
rsync -av --progress "$HOME/.ssh" "$BACKUP_DIR/"

# Backup fonts
echo "🔤 Backing up fonts..."
rsync -av --progress "$HOME/Library/Fonts" "$BACKUP_DIR/"
sudo rsync -av --progress "/Library/Fonts" "$BACKUP_DIR/"

# Create restore script
cat > "$BACKUP_DIR/restore.sh" << 'EOF'
#!/bin/bash
echo "🔄 Restoring MacBook from backup..."
BACKUP_DIR="$(dirname "$0")"

# Restore user data
rsync -av --progress "$BACKUP_DIR/Documents/" "$HOME/Documents/"
rsync -av --progress "$BACKUP_DIR/Desktop/" "$HOME/Desktop/"
rsync -av --progress "$BACKUP_DIR/Downloads/" "$HOME/Downloads/"
rsync -av --progress "$BACKUP_DIR/Pictures/" "$HOME/Pictures/"
rsync -av --progress "$BACKUP_DIR/Movies/" "$HOME/Movies/"
rsync -av --progress "$BACKUP_DIR/Music/" "$HOME/Music/"

# Restore applications
rsync -av --progress "$BACKUP_DIR/Applications/" "$HOME/Applications/"
sudo rsync -av --progress "$BACKUP_DIR/Applications/" "/Applications/"

# Restore preferences
rsync -av --progress "$BACKUP_DIR/Preferences/" "$HOME/Library/Preferences/"
rsync -av --progress "$BACKUP_DIR/Application Support/" "$HOME/Library/Application Support/"

# Restore keychains and SSH keys
rsync -av --progress "$BACKUP_DIR/Keychains/" "$HOME/Library/Keychains/"
rsync -av --progress "$BACKUP_DIR/.ssh/" "$HOME/.ssh/"

# Restore fonts
rsync -av --progress "$BACKUP_DIR/Fonts/" "$HOME/Library/Fonts/"
sudo rsync -av --progress "$BACKUP_DIR/Fonts/" "/Library/Fonts/"

echo "✅ Restore completed!"
echo "🔄 You may need to restart your MacBook for all changes to take effect"
EOF

chmod +x "$BACKUP_DIR/restore.sh"

# Show backup summary
echo ""
echo "✅ Backup completed successfully!"
echo "📁 Backup location: $BACKUP_DIR"
echo "📊 Backup size: $(du -sh "$BACKUP_DIR" | cut -f1)"
echo "🔄 To restore: Run $BACKUP_DIR/restore.sh"
echo ""
echo "⚠️  Keep this external disk safe - it contains ALL your data!"
echo "🧪 Test the restore script before factory reset!"

