# Backup v3.5 — User Manual

**Project:** Backup
**Version:** 3.5
**Maintainer:** Cloud Box 9 Inc.
**Last Updated:** 2026-03-17

---

## Table of Contents

1. [Overview](#overview)
2. [Running the Script](#running-the-script)
3. [Interactive Menu](#interactive-menu)
4. [Keyboard Reference](#keyboard-reference)
5. [Configuration File](#configuration-file)
6. [Profile Fields Reference](#profile-fields-reference)
7. [Source Folder Format](#source-folder-format)
8. [Multiple Source Folders](#multiple-source-folders)
9. [Backup Naming Convention](#backup-naming-convention)
10. [JSON Examples](#json-examples)
11. [Logging](#logging)
12. [Crontab Backup Utility](#crontab-backup-utility)
13. [Notes & Behavior](#notes--behavior)

---

## Overview

Backup is a JSON-driven folder backup system that uses profiles to define what to back up, where to back it up, and how (recursive, ZIP, etc.). It is designed for deployment at `~/Documents/script/backup` and integrates with CB9Lib for terminal UI, colors, and utilities.

---

## Running the Script

```bash
# Interactive menu (default)
python3 backup.py

# List all profiles
python3 backup.py list

# View details for a specific profile
python3 backup.py info "Profile ID"
python3 backup.py info "Profile Name"

# Run a backup directly (non-interactive)
python3 backup.py "Profile ID"
python3 backup.py "Profile Name"
```

---

## Interactive Menu

When launched without arguments, the script shows the interactive menu:

```
=================================================================================
 Backup v3.5  [Available Backup Profiles]
=================================================================================

▶ 1. Backup Documents      | All Necessary Folders (devNotes, script, sites...)
     ~/Documents → /Volumes/YOUR_BACKUP_DRIVE/backup/backupCode2026
---------------------------------------------------------------------------------
  2. Script Folder         | Scripts Folder on MyMac & Zip
     ~/Documents/script → /Volumes/YOUR_BACKUP_DRIVE/backup/backupCode2026
---------------------------------------------------------------------------------
  3. Sites Folder          | Sites Folder on MyMac & Zip
     ~/Documents/sites → /Volumes/YOUR_BACKUP_DRIVE/backup/backupCode2026
---------------------------------------------------------------------------------
[↑/↓] Select  [Enter] Run  [I] Info  [E] Edit  [Q/ESC] Quit
---------------------------------------------------------------------------------
Option:
```

---

## Keyboard Reference

| Key | Action |
|-----|--------|
| `↑` / `↓` | Move selection up/down (instant, no Enter needed) |
| `Enter` | Run backup for the selected profile |
| `I` + Enter | Show info for the currently selected profile |
| `I #` + Enter | Show info for profile number `#` (e.g., `I 3`) |
| `E` + Enter | Open `backupConfig.json` in default editor |
| `Q` + Enter | Quit |
| `ESC` | Exit immediately (no Enter needed) |
| `1`–`99` + Enter | Run backup for that profile number directly |

---

## Configuration File

**File:** `backupConfig.json`

The config file contains global settings and the list of backup profiles.

### Top-Level Fields

| Field | Type | Description |
|-------|------|-------------|
| `project` | string | Project name |
| `version` | string | Config version |
| `logFile` | string | Path to main log file. Supports `~` |
| `ignoreFiles` | array of strings | File/folder names to skip during backup |
| `profiles` | array of objects | List of backup profiles |

**Example:**
```json
{
  "project": "Backup",
  "version": "3.5",
  "logFile": "~/Documents/logs/backup.log",
  "ignoreFiles": [".DS_Store", ".git", ".localized", ".gitattributes"],
  "profiles": [ ... ]
}
```

---

## Profile Fields Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `profileId` | string | Yes | Unique identifier. Used in CLI commands and log file names |
| `name` | string | Yes | Short display name |
| `desc` | string | No | Longer description shown in the info screen |
| `destinationFolder` | string | Yes | Primary backup destination. Falls back to `altDestinationFolder` if unavailable |
| `altDestinationFolder` | string | Yes | Fallback destination when primary is not available |
| `sourceFolders` | array | Yes | Source folders to back up. See [Source Folder Format](#source-folder-format) |
| `zip` | integer (0/1) | No | `1` = create ZIP file of backup folder. Default: `0` |
| `deleteBackupFolderAfterZip` | integer (0/1) | No | `1` = delete folder after ZIP. Only applies when `zip = 1`. Default: `0` |
| `recursive` | integer (0/1) | No | **Deprecated.** Profile-level fallback recursive setting. Use per-source `recursive` instead |

---

## Source Folder Format

Each entry in `sourceFolders` is an object with these fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `path` | string | Yes | Path to the source folder. Supports `~` |
| `recursive` | integer (0/1) | Yes | `0` = top-level files only. `1` = include all subdirectories |
| `extensions` | array of strings | No | If set, only files matching these extensions are copied (e.g., `[".cnf", ".conf"]`) |

**New format (v3.0+):**
```json
"sourceFolders": [
  {"path": "~/Documents", "recursive": 0},
  {"path": "~/Documents/script", "recursive": 1},
  {"path": "~/", "recursive": 0, "extensions": [".cnf", ".conf"]}
]
```

**Old string format (still supported for backward compatibility):**
```json
"sourceFolders": ["~/Documents/script"]
```
When using the old format, the profile-level `recursive` field is used as the default.

---

## Multiple Source Folders

When a profile has more than one entry in `sourceFolders`, all sources are backed up into a **single timestamped folder**. Each source gets its own subfolder named using its sanitized path.

**Example with 3 sources:**

```
2025-11-03-143022_Backup-Documents/
  ├── Users_youruser_Documents/          (top-level files only)
  ├── Users_youruser_Documents_script/   (all files & subdirectories)
  └── Users_youruser_Documents_sites/    (all files & subdirectories)
```

If `zip = 1`, a single ZIP file is created containing all sources:
```
2025-11-03-143022_Backup-Documents.zip
```

**Single source** folders copy files directly without creating a subfolder.

---

## Backup Naming Convention

Each backup uses the format: `YYYY-MM-DD-HHMMSS_ProfileID`

Examples:
```
2026-03-17-143022_Script-Folder
2026-03-17-143022_Script-Folder.zip
```

---

## JSON Examples

### Example 1: Single Source, ZIP + Delete Folder

```json
{
  "profileId": "MyDocs",
  "name": "My Documents Backup",
  "destinationFolder": "/Volumes/Backup/MyBackups",
  "altDestinationFolder": "~/LocalBackups",
  "sourceFolders": [{"path": "~/Documents", "recursive": 1}],
  "zip": 1,
  "deleteBackupFolderAfterZip": 1
}
```

Result: Recursive backup, zipped, original folder deleted. Only the `.zip` file remains.

---

### Example 2: Multiple Sources with Mixed Recursive Settings

```json
{
  "profileId": "MixedBackup",
  "name": "Mixed Recursive Backup",
  "destinationFolder": "/Volumes/Backup/MixedBackups",
  "altDestinationFolder": "~/LocalBackups",
  "sourceFolders": [
    {"path": "~/Documents", "recursive": 0},
    {"path": "~/Documents/script", "recursive": 1},
    {"path": "~/Documents/sites", "recursive": 1}
  ],
  "zip": 1,
  "deleteBackupFolderAfterZip": 1
}
```

Result: One backup folder with three subfolders, each with its own recursive mode. ZIP created, folder deleted.

---

### Example 3: Extension Filter (Config Files Only)

```json
{
  "profileId": "ConfigFiles",
  "name": "MySQL Config Files",
  "destinationFolder": "/Volumes/Backup/Configs",
  "altDestinationFolder": "~/LocalBackups",
  "sourceFolders": [
    {"path": "~/", "recursive": 0, "extensions": [".cnf", ".conf"]}
  ],
  "zip": 0,
  "deleteBackupFolderAfterZip": 0
}
```

Result: Only `.cnf` and `.conf` files from the home directory are backed up. No ZIP.

---

### Example 4: Single Source, No ZIP

```json
{
  "profileId": "Photos",
  "name": "Photo Archive",
  "destinationFolder": "/Volumes/Photos/Backup",
  "altDestinationFolder": "~/PhotoBackup",
  "sourceFolders": [{"path": "~/Pictures", "recursive": 0}],
  "zip": 0,
  "deleteBackupFolderAfterZip": 0
}
```

Result: Top-level files from Pictures folder only. No ZIP. Folder kept.

---

## Logging

| Log File | Description |
|----------|-------------|
| `~/Documents/logs/backup.log` | Main log — general messages |
| `~/Documents/logs/backup-{profileId}.log` | Per-profile rolling log |

Each backup job logs:
- Start time, profile ID, and active destination
- Copy failures (successes are silent to reduce log size)
- ZIP creation path
- Folder deletion (if `deleteBackupFolderAfterZip = 1`)
- Completion time

---

## Crontab Backup Utility

`backupCrontab.sh` is a separate CB9-compliant Bash utility that backs up the current user's crontab to a timestamped text file.

**Usage:**
```bash
./backupCrontab.sh <backup-folder>
```

**Example:**
```bash
./backupCrontab.sh ~/Documents/backups
```

**Output file format:** `YYYY-MM-DD_HHMM_Cron.txt`

**Example output:**
```
================================================================================
 backupCrontab.sh v1.2
================================================================================

Backup Directory:  ~/Documents/backups
Output File:       2026-03-17_1430_Cron.txt
--------------------------------------------------------------------------------

✓ Crontab backed up successfully
  ~/Documents/backups/2026-03-17_1430_Cron.txt

--------------------------------------------------------------------------------
Copyright © 2026 Cloud Box 9 Inc. All rights reserved.
```

**If called without arguments**, a usage screen is displayed:
```
================================================================================
 backupCrontab.sh v1.2
================================================================================

Usage:
  ./backupCrontab.sh <backup-folder>

Example:
  ./backupCrontab.sh ~/Documents/backups

Output:
  <backup-folder>/YYYY-MM-DD_HHMM_Cron.txt
```

**Requirements:** Bash, `crontab`, `tput`, `mkdir` (standard system utilities)

---

## Notes & Behavior

- **Recursive modes:**
  - `recursive: 0` — only top-level files are copied (no subdirectories)
  - `recursive: 1` — all files and subdirectories are copied
- **Destination fallback:** If `destinationFolder` does not exist or is unavailable (e.g., external drive unplugged), the script automatically uses `altDestinationFolder`
- **Source folders are never modified or deleted**
- **`ignoreFiles`** entries are skipped in both file copies and directory traversal
- **Backward compatibility:**
  - Old string format for `sourceFolders` is still accepted
  - Old config key `deleteAfterZip` is still accepted as a fallback for `deleteBackupFolderAfterZip`
- The JSON config file must be UTF-8 encoded
- Only one backup folder is created per profile execution (single timestamp)

---

Copyright © 2026 Cloud Box 9 Inc. All rights reserved.
