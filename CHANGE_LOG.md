# Backup — Change Log

---

## backupCrontab.sh v1.2 — 2026-03-17

- CB9 compliant: dynamic terminal width, ANSI color output, styled header/footer
- Added usage screen when called without arguments
- Added exit screen with copyright
- Header displays script name and version in `===` border

## backupCrontab.sh v1.1 — 2025-10-21

- Initial version — timestamped crontab backup to specified folder

---

## v3.5 — 2026-03-17

- Renamed config key `deleteAfterZip` → `deleteBackupFolderAfterZip` for clarity
- Old key `deleteAfterZip` still accepted as a fallback for backward compatibility
- Updated all documentation to reflect the new key name

---

## v3.4 — 2026-03-17

- `[I]` now shows detailed info for the currently arrow-selected profile (no number needed)
- `[I #]` still works for direct access by profile number (e.g., `I 3`)
- Updated menu legend: `[I]` Info (was `[I #]` Info)

---

## v3.3 — 2026-03-17

- Renamed config file to `backupConfig.json` (CB9Lib naming standard)
- Implemented hybrid input: ESC and arrows react instantly; letters and numbers wait for Enter
- Added `Option:` prompt per CB9Lib input standard
- Multi-digit profile selection now supported (e.g., type `12` + Enter)
- Updated copyright to 2026

---

## v3.2 — 2026

- Added `extensions` filter for source folder objects
- Format: `{"path": "/path", "recursive": 0, "extensions": [".cnf", ".conf"]}`
- Only files matching specified extensions are backed up when the field is present
- Optional field — if not specified, all files are backed up

---

## v3.1 — 2025

- Added `desc` field support for profile descriptions
- Shift+Number keys display detailed profile information
- Enhanced documentation viewing without triggering backups

---

## v3.0 — 2025-11-03

**Breaking change:** `sourceFolders` now supports per-source recursive settings.

- New source object format: `{"path": "/path/to/folder", "recursive": 1}`
- Each source folder has its own independent `recursive` setting
- Old string format still accepted (uses profile-level `recursive` as fallback)
- Profile-level `recursive` field deprecated but still supported as a fallback default

---

## v2.9 — 2025-11-03

- Added `recursive` field to profiles (0 = non-recursive, 1 = recursive)
- Recursive mode copies all subdirectories and files
- Non-recursive mode copies only top-level files
- Defaults to non-recursive if field not specified

---

## v2.8 — 2025-11-03

- Multiple source folders are now backed up into a single timestamped folder
- Each source creates a subfolder using its sanitized path name
- Single ZIP file contains all sources (when zip is enabled)
- Single source behavior unchanged — no subfolder created

---

## v2.7 — 2025-11-03

- Changed backup to non-recursive by default (top-level files only)
- Subdirectories are no longer copied unless `recursive = 1` is set

---

## v2.6 — 2025-11-03

- Switched to single-keypress input using `get_key()`
- Instant response navigation — no Enter key required
- Removed `[I <ID>]` profile info option for streamlined interface
- Removed `[V]` View config option
- Simplified legend: `[1-9] Backup  [E] Edit  [Q] Quit`
- Added profile-specific rolling logs (`backup-{profileId}.log`)
- Integrated CB9Lib `log_header()` and `log_footer()` functions

---

## v2.5 — 2025-10-22

- Enhanced UI with brighter profile colors and bold formatting
- Added `[E]` Edit option to open config in default editor
- Simplified profile display (combined source/dest on one line)
- Dynamic terminal width used for menu separators

---

## v2.4 — 2025-10-21

- Integrated CB9Lib package for colors, UI, and utilities
- Enhanced color system with automatic TTY detection
- Consistent Cloud Box 9 branding across all functions

---

## v2.3 — 2025-10-15

- Updated documentation and menu improvements

---

## v2.2 — 2025-10-10

- Added `deleteAfterZip` option
- Added JSON viewer
- Introduced numbered menu interface

---

## v2.1 — 2025-10-08

- Renamed `backupProfiles` → `backup` in config structure

---

## v2.0 — 2025-10-07

- Initial release with JSON-driven backup profiles
