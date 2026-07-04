# Backup v3.5 — Project Info (Technical Reference)

**Project:** Backup
**Version:** 3.5
**Filename:** `backup.py`
**Maintainer:** Cloud Box 9 Inc.
**Last Updated:** 2026-03-17
**Location:** `~/Documents/script/backup`

---

## Architecture

The script is a single-file Python application driven by a JSON configuration file (`backupConfig.json`). It uses CB9Lib for terminal UI, colors, logging utilities, and file operations.

**Entry point:**
- Interactive mode when no CLI arguments are passed
- Command-line mode when profile name or `list`/`info` argument is passed

---

## Dependencies

| Dependency | Description |
|------------|-------------|
| CB9Lib | Cloud Box 9 Python Library — colors, UI, file utilities, logging |
| Python 3.10+ | Required |
| `os`, `sys`, `shutil` | Standard file/path operations |
| `termios`, `tty` | Raw terminal input for single-keypress navigation |
| `datetime` | Timestamp generation |

**CB9Lib imports used:**
```python
from CB9Lib import (
    get_width, clear_screen, header, footerMenu,
    color_text, RED, GREEN, YELLOW, CYAN, MAGENTA, WHITE, BOLD, BRIGHT_YELLOW,
    load_json_config, save_json_config,
    ensure_folder, folder_exists, file_exists,
    write_log, get_timestamp, log_header, log_footer
)
```

---

## Core Functions

| Function | Description |
|----------|-------------|
| `get_key()` | Captures single keypress; handles arrow-key escape sequences |
| `collect_input(first_char)` | Buffers remaining input after first character until Enter; ESC exits |
| `load_backup_config()` | Loads `backupConfig.json` via CB9Lib `load_json_config()` |
| `ensure_log_file(log_path)` | Creates log file with header if it does not exist |
| `log_message(log_path, message)` | Writes a timestamped message to the log file |
| `timestamped_folder_name(profile_id)` | Generates `YYYY-MM-DD-HHMMSS_ProfileID` folder name |
| `sanitize_source_path(source_path)` | Converts a path to a safe subfolder name (slashes → underscores) |
| `file_matches_extensions(filename, extensions)` | Returns `True` if filename matches any extension in the list (or list is empty) |
| `copy_folder(...)` | Copies source files to destination; supports recursive/non-recursive and extension filters |
| `zip_folder(folder_path, zip_name)` | Creates ZIP archive using `shutil.make_archive` |
| `delete_folder(folder_path)` | Removes folder using `shutil.rmtree` |
| `run_backup(profile, log_file)` | Orchestrates copy → zip → delete logic for a profile |
| `shorten_path(path)` | Replaces home directory prefix with `~` for display |
| `display_profiles(profiles, ...)` | Renders the profile list with CB9Lib colors and arrow selection |
| `show_profile_info(profiles, identifier, ...)` | Displays profile details matching by ID or name (CLI mode) |
| `show_profile_detail(profile)` | Full-screen profile detail view for the interactive menu |
| `show_exit_screen()` | Clears screen, shows exit message and copyright, calls `sys.exit(0)` |
| `interactive_menu(config)` | Interactive single-keypress CLI menu with arrow navigation |

---

## Input Model

The script uses a **hybrid input model**:

| Key | Behavior |
|-----|----------|
| `ESC` | Exits immediately (raw mode, no Enter needed) |
| `↑` / `↓` | Moves menu selection instantly (raw mode) |
| `Enter` | Runs selected profile |
| All other keys | Buffered until Enter is pressed (via `collect_input()`) |

This allows arrow navigation and multi-digit input (e.g., profile `12`) simultaneously.

---

## Backup Flow

```
run_backup(profile)
  │
  ├── Determine active destination (primary or alt)
  ├── Create timestamped output folder: YYYY-MM-DD-HHMMSS_ProfileID/
  │
  ├── For each source in sourceFolders:
  │     ├── Resolve path (expand ~)
  │     ├── Read per-source recursive & extensions settings
  │     ├── If multiple sources → create subfolder per source
  │     └── copy_folder(source, dest, ignore, recursive, extensions)
  │
  ├── If zip = 1:
  │     ├── zip_folder(output_path)  → creates .zip
  │     └── If deleteBackupFolderAfterZip = 1:
  │           └── delete_folder(output_path)
  │
  └── Log completion
```

---

## Configuration Schema

```
backupConfig.json
├── project          (string)
├── version          (string)
├── logFile          (string, ~ supported)
├── ignoreFiles      (array of strings)
└── profiles         (array)
    └── profile
        ├── profileId                    (string, required)
        ├── name                         (string, required)
        ├── desc                         (string, optional)
        ├── destinationFolder            (string, required)
        ├── altDestinationFolder         (string, required)
        ├── sourceFolders                (array, required)
        │   └── source object
        │       ├── path                 (string, required)
        │       ├── recursive            (0|1, required)
        │       └── extensions           (array of strings, optional)
        ├── zip                          (0|1, optional, default 0)
        ├── deleteBackupFolderAfterZip   (0|1, optional, default 0)
        └── recursive                   (0|1, deprecated fallback)
```

---

## Backward Compatibility

| Old Format | New Format | Notes |
|------------|------------|-------|
| `sourceFolders: ["/path"]` (string array) | `sourceFolders: [{"path": "/path", "recursive": 1}]` | String format still accepted; uses profile-level `recursive` |
| `"deleteAfterZip": 1` | `"deleteBackupFolderAfterZip": 1` | Old key still read as fallback |
| Profile-level `"recursive"` field | Per-source `"recursive"` in each source object | Profile-level still used as fallback default |

---

## Log Files

| File | Description |
|------|-------------|
| `~/Documents/logs/backup.log` | Main log |
| `~/Documents/logs/backup-{profileId}.log` | Per-profile log, uses CB9Lib `log_header()` / `log_footer()` |

Log entries include:
- Backup start (profile ID + active destination)
- Copy failures only (successes silent)
- ZIP creation path
- Folder deletion events
- Backup completion

---

## CLI Usage

```
python3 backup.py                        → Interactive menu
python3 backup.py list                   → List all profiles
python3 backup.py <Name|ID>              → Run backup directly
python3 backup.py info <Name|ID>         → Show profile details
```

---

## Related Files

| File | Description |
|------|-------------|
| `backupConfig.json` | JSON configuration (profiles, log path, ignore list) |
| `backupCrontab.sh` | CB9-compliant Bash utility to back up the user's crontab to a timestamped file |

---

## backupCrontab.sh — Technical Reference

**Version:** 1.2
**Language:** Bash (`/opt/homebrew/bin/bash`)
**Requirements:** `crontab`, `tput`, `mkdir`

### Usage

```bash
./backupCrontab.sh <backup-folder>
```

### Functions

| Function | Description |
|----------|-------------|
| `show_header()` | Clears screen, prints CB9 `===` title bar with dynamic terminal width |
| `show_exit()` | Displays exit screen with copyright and calls `exit 0` |
| `show_usage()` | Displays usage/example screen and calls `exit 1` |
| `main` (inline) | Validates argument, creates backup directory, runs `crontab -l`, reports result |

### Output File Naming

```
YYYY-MM-DD_HHMM_Cron.txt
```
Example: `2026-03-17_1430_Cron.txt`

### CB9 Compliance

| Element | Implementation |
|---------|---------------|
| Header | Dynamic `tput cols` width, `===` border, script name + version |
| Colors | `RED`, `GREEN`, `YELLOW`, `CYAN`, `WHITE`, `DIM` via ANSI codes |
| Usage screen | Shown when called without arguments |
| Success/failure | Color-coded `✓` / `✗` result with file path |
| Copyright | Displayed at bottom of every screen |

---

Copyright © 2026 Cloud Box 9 Inc. All rights reserved.
