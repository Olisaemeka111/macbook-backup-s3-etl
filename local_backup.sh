#!/bin/bash

# MacBook Backup to Local Disk (then copy to external)
# This creates a backup on your MacBook first, then you can copy it to external disk

echo "🚀 Starting MacBook backup process..."
echo "📁 Creating backup on local disk first..."

# Create backup directory on local disk
BACKUP_DIR="$HOME/Desktop/MacBook_Backup_$(date +%Y%m%d_%H%M%S)"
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
echo "📋 Next steps:"
echo "1. Copy the backup folder to your external disk manually"
echo "2. Or use: cp -r '$BACKUP_DIR' '/Volumes/New Volume/'"
echo "3. Keep the backup safe before factory reset"
echo "4. Test the restore script before factory reset"
echo ""
echo "⚠️  Your external disk is read-only (NTFS format)"
echo "💡 You can copy the backup folder manually to the external disk"
