#!/opt/homebrew/bin/bash
#
# =============================================================================
# Filename: backupCrontab.sh
# Project: Backup
# Version: 1.4
# Last Modified Date: 2026-03-30
# Maintainer: Cloud Box 9 Inc.
# -----------------------------------------------------------------------------
# Description:
#   Creates a timestamped backup of the current user's crontab to a folder
#   defined in backupCrontabConfig.json. Output file is named
#   YYYY-MM-DD_HHMM_Cron.txt.
#
# Usage:
#   ./backupCrontab.sh
#
# Config file: backupCrontabConfig.json (same directory as this script)
#   backupDir — destination folder for crontab backups
#
# -----------------------------------------------------------------------------
# Revision History:
# -----------------------------------------------------------------------------
# v1.4 (2026-03-30)
#   • After backup file is created, compress it to a .zip and delete the .txt copy
#
# v1.3 (2026-03-28)
#   • Replaced command-line argument with backupCrontabConfig.json config file
#   • backupDir is now read from config instead of passed as $1
#
# v1.2 (2026-03-17)
#   • CB9 compliant: dynamic terminal width, color output, styled header/footer
#   • Added usage screen when called without arguments
#   • Added exit screen with copyright
#
# v1.1 (2025-10-21)
#   • Initial version — timestamped crontab backup to specified folder
# =============================================================================

VERSION="v1.4"
SCRIPT_NAME="backupCrontab.sh"

# Location of this script (for finding the config file)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_FILE="${SCRIPT_DIR}/backupCrontabConfig.json"

# -----------------------------------------------------------------------------
# Colors
# -----------------------------------------------------------------------------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
DIM='\033[2m'
NC='\033[0m'

# -----------------------------------------------------------------------------
# Terminal width
# -----------------------------------------------------------------------------
COLS=$(tput cols 2>/dev/null || echo 80)
SEP=$(printf '%*s' "$COLS" '' | tr ' ' '=')
DIV=$(printf '%*s' "$COLS" '' | tr ' ' '-')

# -----------------------------------------------------------------------------
# show_header — prints the CB9-style title bar
# -----------------------------------------------------------------------------
show_header() {
    clear
    echo -e "${WHITE}${SEP}${NC}"
    printf "${WHITE} %s %s${NC}\n" "$SCRIPT_NAME" "$VERSION"
    echo -e "${WHITE}${SEP}${NC}"
    echo ""
}

# -----------------------------------------------------------------------------
# show_exit — exit screen with copyright
# -----------------------------------------------------------------------------
show_exit() {
    show_header
    echo -e "${CYAN}${SCRIPT_NAME} exiting...${NC}"
    echo ""
    echo -e "${GREEN}Copyright © 2026 Cloud Box 9 Inc. All rights reserved.${NC}"
    echo ""
    echo -e "${WHITE}${SEP}${NC}"
    exit 0
}

# -----------------------------------------------------------------------------
# Load config
# -----------------------------------------------------------------------------
if [ ! -f "$CONFIG_FILE" ]; then
    show_header
    echo -e "${RED}Error: Config file not found:${NC} ${CONFIG_FILE}"
    echo ""
    echo -e "${DIM}${DIV}${NC}"
    echo -e "${GREEN}Copyright © 2026 Cloud Box 9 Inc. All rights reserved.${NC}"
    echo ""
    echo -e "${WHITE}${SEP}${NC}"
    exit 1
fi

BACKUP_DIR=$(python3 -c "
import json, os
cfg = json.load(open('${CONFIG_FILE}'))
print(os.path.expanduser(cfg.get('backupDir', '')))
")

if [ -z "$BACKUP_DIR" ]; then
    show_header
    echo -e "${RED}Error: backupDir not set in config file.${NC}"
    echo ""
    echo -e "${DIM}${DIV}${NC}"
    echo -e "${GREEN}Copyright © 2026 Cloud Box 9 Inc. All rights reserved.${NC}"
    echo ""
    echo -e "${WHITE}${SEP}${NC}"
    exit 1
fi

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
TIMESTAMP=$(date +"%Y-%m-%d_%H%M")
FILENAME="${TIMESTAMP}_Cron.txt"
FULLPATH="${BACKUP_DIR}/${FILENAME}"
ZIPNAME="${TIMESTAMP}_Cron.zip"
ZIPPATH="${BACKUP_DIR}/${ZIPNAME}"

show_header

echo -e "${WHITE}Config File:     ${NC} ${CONFIG_FILE}"
echo -e "${WHITE}Backup Directory:${NC} ${BACKUP_DIR}"
echo -e "${WHITE}Output File:     ${NC} ${ZIPNAME}"
echo -e "${DIM}${DIV}${NC}"
echo ""

# Ensure backup directory exists
mkdir -p "$BACKUP_DIR"

# Perform backup
crontab -l > "$FULLPATH" 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Crontab exported${NC}"
    echo -e "  ${DIM}${FULLPATH}${NC}"

    # Compress to zip and delete the original
    zip -j "$ZIPPATH" "$FULLPATH" > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        rm "$FULLPATH"
        echo -e "${GREEN}✓ Compressed and original deleted${NC}"
        echo -e "  ${DIM}${ZIPPATH}${NC}"
    else
        echo -e "${RED}✗ Error: Compression failed — original file kept${NC}"
    fi
else
    echo -e "${RED}✗ Error: No crontab found or backup failed${NC}"
fi

echo ""
echo -e "${DIM}${DIV}${NC}"
echo -e "${GREEN}Copyright © 2026 Cloud Box 9 Inc. All rights reserved.${NC}"
echo ""
echo -e "${WHITE}${SEP}${NC}"
