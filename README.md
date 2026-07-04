# Backup v3.5

JSON-driven folder backup system for Mac/Linux environments. Each profile defines its own source folders, destination paths, recursive settings, extension filters, and ZIP options. Supports interactive menu, command-line usage, and profile-specific logging.

**Project:** Backup
**Version:** 3.5
**Maintainer:** Cloud Box 9 Inc.
**Last Updated:** 2026-03-17

---

## Quick Start

```bash
# Interactive menu
python3 backup.py

# List all profiles
python3 backup.py list

# Run a backup directly
python3 backup.py "Script Folder"

# View profile details
python3 backup.py info "Script Folder"
```

---

## Features

- **Profile-based backups** — define multiple backup profiles in a single JSON config
- **Per-source recursive control** — each source folder has its own `recursive` setting
- **Extension filtering** — optionally restrict a source to specific file extensions
- **Multiple source folders** — all backed up into one timestamped folder with subfolders per source
- **ZIP compression** — optionally zip the backup folder
- **Delete after ZIP** — optionally remove the backup folder after zipping
- **Fallback destinations** — if primary destination is unavailable, falls back to `altDestinationFolder`
- **Profile-specific logs** — separate log file per profile in `~/Documents/logs/`
- **Interactive menu** — arrow-key navigation, single-keypress commands
- **Crontab backup** — separate utility to back up the user's crontab to a timestamped file

---

## Requirements

**backup.py:**
- Python 3.10+
- CB9Lib (Cloud Box 9 Python Library)
- Standard library: `os`, `sys`, `shutil`, `termios`, `tty`, `datetime`

**backupCrontab.sh:**
- Bash (`/opt/homebrew/bin/bash` or `/bin/bash`)
- macOS / Linux
- `crontab`, `tput`, `mkdir` (standard system utilities)

---

## Project Files

| File | Description |
|------|-------------|
| `backup.py` | Main script |
| `backupConfig.json` | Configuration file (profiles, log path, ignore list) |
| `backupCrontab.sh` | Bash utility to back up the current user's crontab |
| `README.md` | This file |
| `USER_MANUAL.md` | Full usage guide and JSON config reference |
| `CHANGE_LOG.md` | Version history |
| `PROJECT_INFO.md` | Technical reference for developers |

---

## Configuration

Edit `backupConfig.json` to define profiles. Press `[E]` in the interactive menu to open the file in your default editor.

See [USER_MANUAL.md](USER_MANUAL.md) for full config documentation.

---

## Crontab Backup Utility

`backupCrontab.sh` backs up the current user's crontab to a timestamped text file.

```bash
./backupCrontab.sh ~/Documents/backups
# Output: ~/Documents/backups/2026-03-17_1430_Cron.txt
```

Run without arguments to see usage help.

---

## Logs

| Log File | Description |
|----------|-------------|
| `~/Documents/logs/backup.log` | Main log file |
| `~/Documents/logs/backup-{profileId}.log` | Per-profile log |

---

## License

Copyright © 2026 Cloud Box 9 Inc. All rights reserved.
