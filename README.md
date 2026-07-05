# Backup (Files)

**JSON-driven folder backup for macOS & Linux — with zipping, logging, and a friendly terminal UI.**

`backup.py` backs up folders based on **profiles** you define in a config file. Each profile lists its own source folders, destination (with a fallback), and zip options. Pick a profile from an interactive menu, watch a live per-phase status bar, and get a summary report when it's done. CB9Lib is bundled for the styled UI. A companion `backupCrontab.sh` helps you schedule unattended runs.

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Requirements](#requirements)
4. [Installation](#installation)
5. [Alias Setup — Run From Anywhere](#alias-setup--run-from-anywhere)
6. [Configuration](#configuration)
7. [Usage & Examples](#usage--examples)
8. [Scheduling with backupCrontab.sh](#scheduling-with-backupcrontabsh)
9. [Troubleshooting](#troubleshooting)
10. [License / Copyright](#license--copyright)

---

## Overview

Describe what to back up once, then run `backup.py` and choose a profile. The script copies your source folders to the destination, optionally zips the result, logs every run, and shows a summary screen so an accidental keypress can't silently re-run a backup.

---

## Features

- **Profile-based** — each profile has its own source folders, destination, and zip settings.
- **Fallback destinations** — automatically uses an alternate path when the primary drive isn't mounted.
- **Optional zipping** — archive the backup and (optionally) remove the raw copy afterward.
- **Live phase status** — ✓ / ❌ indicators for File Copy → Zipping → AWS S3 → Cleanup.
- **Logging** — every run appended to a log file, with a separator between jobs.
- **Post-run summary** — confirm before exit; no accidental re-runs.
- **Scheduling helper** — `backupCrontab.sh` installs/manages cron entries.

---

## Requirements

| Requirement | Notes |
|-------------|-------|
| **macOS / Linux** | Uses a Unix terminal for the UI. |
| **Python 3.10+** | CB9Lib is **bundled** — no separate install. |
| **AWS CLI** | Only if a profile pushes to S3. |

---

## Installation

```bash
git clone <REPOSITORY_URL> BackupFiles
cd BackupFiles
python3 backup.py
```

Everything needed ships in the folder (bundled `CB9Lib/`, `backupConfig.json`, docs).

---

## Alias Setup — Run From Anywhere

Launch from any directory by typing `backup`.

### macOS / Linux (zsh or bash)

Add to `~/.zshrc` or `~/.bashrc`:

```bash
alias backup='python3 ~/path/to/BackupFiles/backup.py'
```

Reload and run:

```bash
source ~/.zshrc
backup
```

**Alternative — symlink onto your `PATH`:**

```bash
chmod +x ~/path/to/BackupFiles/backup.py
ln -s ~/path/to/BackupFiles/backup.py /usr/local/bin/backup
```

> **Windows:** not supported natively — use **WSL** and the Linux steps.

---

## Configuration

Edit **`backupConfig.json`**. Each profile defines its own sources, destination, and zip behavior:

```json
{
  "profiles": [
    {
      "profileId": "docs",
      "name": "Documents",
      "sourceFolders": [
        { "path": "~/Documents", "recursive": true, "extensions": [] }
      ],
      "destinationFolder": "/Volumes/Backup/docs",
      "altDestinationFolder": "~/Backups/docs",
      "zip": 1,
      "deleteAfterZip": 0
    }
  ],
  "logFile": "~/Documents/log/backup.log"
}
```

| Key | Description |
|-----|-------------|
| `sourceFolders[]` | Paths to back up (`recursive`, optional `extensions` filter). |
| `destinationFolder` / `altDestinationFolder` | Primary and fallback destinations. |
| `zip` / `deleteAfterZip` | Create an archive / remove the raw copy after zipping. |
| `logFile` | Log file (or directory) path. |

---

## Usage & Examples

```bash
python3 backup.py
```

1. The menu lists your profiles.
2. Select one to run it.
3. Watch the phase status bar; when finished, press Enter for the summary, Enter again to exit.

---

## Scheduling with backupCrontab.sh

`backupCrontab.sh` (configured by `backupCrontabConfig.json`) installs cron entries so backups run unattended.

```bash
chmod +x ~/path/to/BackupFiles/backupCrontab.sh
~/path/to/BackupFiles/backupCrontab.sh
```

Edit `backupCrontabConfig.json` to set which profiles run and when.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| "Destination not accessible" | Mount the drive or rely on `altDestinationFolder`. |
| Nothing copied | Check `sourceFolders` paths and the `extensions` filter. |
| Colors/status bar garbled | Run in a real terminal (TTY), not a pipe. |
| Cron job doesn't run | Use absolute paths in the crontab and confirm `python3` location. |

---

## License / Copyright

---
**Version:** 4.7
**Author:** Cloud Box 9 Inc.
**Maintainer / Owner:** Cloud Box 9 Inc.
**Last Updated:** Jul 5, 2026

Copyright © 2026 Cloud Box 9 Inc. All rights reserved.
