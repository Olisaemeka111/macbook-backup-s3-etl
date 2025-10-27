#!/bin/bash

# MacBook Complete Backup to External Disk
# This script backs up ALL your MacBook files and apps to an external disk

# Configuration
EXTERNAL_DISK="/Volumes/New Volume"
BACKUP_DIR="$EXTERNAL_DISK/MacBook_Backup_$(date +%Y%m%d_%H%M%S)"
LOG_FILE="$BACKUP_DIR/backup.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  MacBook Complete Backup Tool${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Check if external disk is mounted
check_external_disk() {
    if [ ! -d "$EXTERNAL_DISK" ]; then
        print_error "External disk 'New Volume' not found!"
        print_error "Please connect your external disk and ensure it's mounted as 'New Volume'"
        exit 1
    fi
    
    print_status "External disk found: $EXTERNAL_DISK"
    
    # Check available space
    AVAILABLE_SPACE=$(df -h "$EXTERNAL_DISK" | awk 'NR==2 {print $4}')
    print_status "Available space on external disk: $AVAILABLE_SPACE"
}

# Create backup directory structure
create_backup_structure() {
    print_status "Creating backup directory structure..."
    
    mkdir -p "$BACKUP_DIR"/{User_Data,System_Data,Applications,Preferences,Keychains,SSH_Keys,Fonts,Scripts}
    
    # Create log file
    touch "$LOG_FILE"
    
    print_status "Backup directory created: $BACKUP_DIR"
}

# Backup user data
backup_user_data() {
    print_status "Backing up user data..."
    
    USER_HOME="$HOME"
    
    # Core user directories
    USER_DIRS=(
        "Documents"
        "Desktop" 
        "Downloads"
        "Pictures"
        "Movies"
        "Music"
        "Public"
        "Sites"
        "Library/Application Support"
        "Library/Preferences"
        "Library/Keychains"
        "Library/Mail"
        "Library/Calendars"
        "Library/Contacts"
        "Library/Safari"
        "Library/Fonts"
        "Library/ColorSync"
        "Library/Colors"
        "Library/Application Scripts"
        "Library/Saved Application State"
        "Library/WebKit"
        "Library/Caches"
        "Library/Logs"
        "Library/Developer"
        "Library/Group Containers"
        "Library/Containers"
    )
    
    for dir in "${USER_DIRS[@]}"; do
        if [ -d "$USER_HOME/$dir" ]; then
            print_status "Backing up $dir..."
            rsync -av --progress "$USER_HOME/$dir" "$BACKUP_DIR/User_Data/" 2>> "$LOG_FILE"
        else
            print_warning "Directory not found: $USER_HOME/$dir"
        fi
    done
    
    # Backup hidden files and directories
    print_status "Backing up hidden files..."
    rsync -av --progress "$USER_HOME"/.[^.]* "$BACKUP_DIR/User_Data/" 2>> "$LOG_FILE"
}

# Backup applications
backup_applications() {
    print_status "Backing up applications..."
    
    # User applications
    if [ -d "$HOME/Applications" ]; then
        print_status "Backing up user applications..."
        rsync -av --progress "$HOME/Applications" "$BACKUP_DIR/Applications/" 2>> "$LOG_FILE"
    fi
    
    # System applications (requires sudo)
    print_status "Backing up system applications..."
    sudo rsync -av --progress "/Applications" "$BACKUP_DIR/Applications/" 2>> "$LOG_FILE"
    
    # Application Support data
    print_status "Backing up application support data..."
    rsync -av --progress "$HOME/Library/Application Support" "$BACKUP_DIR/System_Data/" 2>> "$LOG_FILE"
}

# Backup system preferences and settings
backup_system_data() {
    print_status "Backing up system preferences..."
    
    # System preferences
    sudo rsync -av --progress "/Library/Preferences" "$BACKUP_DIR/System_Data/" 2>> "$LOG_FILE"
    
    # User preferences
    rsync -av --progress "$HOME/Library/Preferences" "$BACKUP_DIR/Preferences/" 2>> "$LOG_FILE"
    
    # Keychains
    print_status "Backing up keychains..."
    rsync -av --progress "$HOME/Library/Keychains" "$BACKUP_DIR/Keychains/" 2>> "$LOG_FILE"
    
    # SSH keys
    print_status "Backing up SSH keys..."
    if [ -d "$HOME/.ssh" ]; then
        rsync -av --progress "$HOME/.ssh" "$BACKUP_DIR/SSH_Keys/" 2>> "$LOG_FILE"
    fi
    
    # Fonts
    print_status "Backing up fonts..."
    rsync -av --progress "$HOME/Library/Fonts" "$BACKUP_DIR/Fonts/" 2>> "$LOG_FILE"
    sudo rsync -av --progress "/Library/Fonts" "$BACKUP_DIR/Fonts/" 2>> "$LOG_FILE"
    sudo rsync -av --progress "/System/Library/Fonts" "$BACKUP_DIR/Fonts/" 2>> "$LOG_FILE"
}

# Backup scripts and automation
backup_scripts() {
    print_status "Backing up scripts and automation..."
    
    # User scripts
    if [ -d "$HOME/Scripts" ]; then
        rsync -av --progress "$HOME/Scripts" "$BACKUP_DIR/Scripts/" 2>> "$LOG_FILE"
    fi
    
    # Automator workflows
    if [ -d "$HOME/Library/Services" ]; then
        rsync -av --progress "$HOME/Library/Services" "$BACKUP_DIR/Scripts/" 2>> "$LOG_FILE"
    fi
    
    # AppleScripts
    if [ -d "$HOME/Library/Scripts" ]; then
        rsync -av --progress "$HOME/Library/Scripts" "$BACKUP_DIR/Scripts/" 2>> "$LOG_FILE"
    fi
}

# Create backup manifest
create_manifest() {
    print_status "Creating backup manifest..."
    
    MANIFEST_FILE="$BACKUP_DIR/backup_manifest.txt"
    
    cat > "$MANIFEST_FILE" << EOF
MacBook Complete Backup Manifest
===============================
Backup Date: $(date)
Source: $(hostname)
User: $(whoami)
External Disk: $EXTERNAL_DISK
Backup Directory: $BACKUP_DIR

Backup Contents:
- User Data: Documents, Desktop, Downloads, Pictures, Movies, Music, etc.
- Applications: All installed applications
- System Data: Preferences, settings, configurations
- Keychains: Saved passwords and certificates
- SSH Keys: SSH authentication keys
- Fonts: All installed fonts
- Scripts: User scripts and automation

Backup Size: $(du -sh "$BACKUP_DIR" | cut -f1)

Important Notes:
- This backup contains ALL your personal data
- Keep this external disk safe and secure
- Test restore process before factory reset
- Some system files may require admin privileges to restore

Restore Instructions:
1. After factory reset, connect this external disk
2. Run the restore script: ./restore_from_external.sh
3. Follow the restore prompts carefully
4. Reinstall applications from App Store or original sources

EOF

    print_status "Manifest created: $MANIFEST_FILE"
}

# Create restore script
create_restore_script() {
    print_status "Creating restore script..."
    
    RESTORE_SCRIPT="$BACKUP_DIR/restore_from_external.sh"
    
    cat > "$RESTORE_SCRIPT" << 'EOF'
#!/bin/bash

# MacBook Restore from External Disk
# This script restores your MacBook from external disk backup

BACKUP_DIR="$(dirname "$0")"
LOG_FILE="$BACKUP_DIR/restore.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  MacBook Restore Tool${NC}"
    echo -e "${BLUE}================================${NC}"
}

# Check if backup exists
check_backup() {
    if [ ! -d "$BACKUP_DIR" ]; then
        print_error "Backup directory not found: $BACKUP_DIR"
        exit 1
    fi
    
    print_status "Backup found: $BACKUP_DIR"
}

# Restore user data
restore_user_data() {
    print_status "Restoring user data..."
    
    if [ -d "$BACKUP_DIR/User_Data" ]; then
        rsync -av --progress "$BACKUP_DIR/User_Data/" "$HOME/" 2>> "$LOG_FILE"
        print_status "User data restored"
    else
        print_warning "User data directory not found"
    fi
}

# Restore applications
restore_applications() {
    print_status "Restoring applications..."
    
    if [ -d "$BACKUP_DIR/Applications" ]; then
        # User applications
        if [ -d "$BACKUP_DIR/Applications/Applications" ]; then
            rsync -av --progress "$BACKUP_DIR/Applications/Applications/" "$HOME/Applications/" 2>> "$LOG_FILE"
        fi
        
        # System applications (requires sudo)
        print_warning "Restoring system applications requires admin privileges"
        sudo rsync -av --progress "$BACKUP_DIR/Applications/Applications/" "/Applications/" 2>> "$LOG_FILE"
        
        print_status "Applications restored"
    else
        print_warning "Applications directory not found"
    fi
}

# Restore preferences and settings
restore_preferences() {
    print_status "Restoring preferences and settings..."
    
    if [ -d "$BACKUP_DIR/Preferences" ]; then
        rsync -av --progress "$BACKUP_DIR/Preferences/" "$HOME/Library/Preferences/" 2>> "$LOG_FILE"
        print_status "Preferences restored"
    fi
    
    if [ -d "$BACKUP_DIR/Keychains" ]; then
        rsync -av --progress "$BACKUP_DIR/Keychains/" "$HOME/Library/Keychains/" 2>> "$LOG_FILE"
        print_status "Keychains restored"
    fi
    
    if [ -d "$BACKUP_DIR/SSH_Keys" ]; then
        rsync -av --progress "$BACKUP_DIR/SSH_Keys/" "$HOME/.ssh/" 2>> "$LOG_FILE"
        chmod 700 "$HOME/.ssh"
        chmod 600 "$HOME/.ssh/id_*"
        print_status "SSH keys restored"
    fi
}

# Restore fonts
restore_fonts() {
    print_status "Restoring fonts..."
    
    if [ -d "$BACKUP_DIR/Fonts" ]; then
        rsync -av --progress "$BACKUP_DIR/Fonts/" "$HOME/Library/Fonts/" 2>> "$LOG_FILE"
        sudo rsync -av --progress "$BACKUP_DIR/Fonts/" "/Library/Fonts/" 2>> "$LOG_FILE"
        print_status "Fonts restored"
    fi
}

# Restore scripts
restore_scripts() {
    print_status "Restoring scripts..."
    
    if [ -d "$BACKUP_DIR/Scripts" ]; then
        rsync -av --progress "$BACKUP_DIR/Scripts/" "$HOME/Scripts/" 2>> "$LOG_FILE"
        print_status "Scripts restored"
    fi
}

# Main restore function
main() {
    print_header
    
    print_warning "This will restore your MacBook from external disk backup"
    print_warning "Make sure you have admin privileges for system files"
    
    read -p "Continue with restore? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_status "Restore cancelled"
        exit 0
    fi
    
    check_backup
    
    restore_user_data
    restore_applications
    restore_preferences
    restore_fonts
    restore_scripts
    
    print_status "Restore completed!"
    print_status "Check restore log: $LOG_FILE"
    print_warning "You may need to restart your MacBook for all changes to take effect"
}

main "$@"
EOF

    chmod +x "$RESTORE_SCRIPT"
    print_status "Restore script created: $RESTORE_SCRIPT"
}

# Verify backup integrity
verify_backup() {
    print_status "Verifying backup integrity..."
    
    # Check if all directories were created
    REQUIRED_DIRS=("User_Data" "Applications" "System_Data" "Preferences" "Keychains" "SSH_Keys" "Fonts" "Scripts")
    
    for dir in "${REQUIRED_DIRS[@]}"; do
        if [ -d "$BACKUP_DIR/$dir" ]; then
            print_status "✓ $dir directory exists"
        else
            print_warning "✗ $dir directory missing"
        fi
    done
    
    # Calculate backup size
    BACKUP_SIZE=$(du -sh "$BACKUP_DIR" | cut -f1)
    print_status "Total backup size: $BACKUP_SIZE"
    
    # Check available space on external disk
    REMAINING_SPACE=$(df -h "$EXTERNAL_DISK" | awk 'NR==2 {print $4}')
    print_status "Remaining space on external disk: $REMAINING_SPACE"
}

# Main function
main() {
    print_header
    
    print_warning "This will backup ALL your MacBook files and apps to external disk"
    print_warning "Make sure you have enough space on your external disk"
    print_warning "This process may take several hours depending on your data size"
    
    read -p "Continue with backup? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_status "Backup cancelled"
        exit 0
    fi
    
    check_external_disk
    create_backup_structure
    
    print_status "Starting backup process..."
    print_status "Log file: $LOG_FILE"
    
    backup_user_data
    backup_applications
    backup_system_data
    backup_scripts
    
    create_manifest
    create_restore_script
    verify_backup
    
    print_status "Backup completed successfully!"
    print_status "Backup location: $BACKUP_DIR"
    print_status "Log file: $LOG_FILE"
    print_warning "Keep this external disk safe - it contains ALL your data!"
    print_warning "Test the restore script before factory reset: $BACKUP_DIR/restore_from_external.sh"
}

# Run main function
main "$@"

