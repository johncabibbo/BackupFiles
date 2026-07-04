#!/opt/homebrew/opt/python@3.12/libexec/bin/python3
#
# =============================================================================
# Filename: backup.py
# Project: Backup
# Version: 4.7
# Last Modified Date: 2026-04-01
# Maintainer: Cloud Box 9 Inc.
# -----------------------------------------------------------------------------
# Description:
#   JSON-driven folder backup system for Mac/Linux environments.
#   Each profile defines its own source folders, destination paths, and zip
#   options. Logging, profile listing, and interactive selection are supported.
#   Designed for deployment in ~/Documents/script/backup.
#   Now integrated with CB9Lib for enhanced UI, colors, and utilities.
#
# -----------------------------------------------------------------------------
# New in Version 4.7:
#   • After backup completes, press Enter → summary screen → press Enter → exit.
#     Prevents accidental re-run from returning to the menu after a backup.
#   • run_backup() now returns a result dict (profile_id, success, timing, etc.)
#   • Added show_backup_summary() to display the post-run report.
#
# New in Version 4.6:
#   • Status bar shows ✓ (green) for phases that completed successfully and
#     ❌ (red) for phases that failed, matching SyncDocs/Backup42 pattern.
#   • Added _done_phases / _failed_phases module globals (sets of phase indices).
#   • Added _build_phase_bar(active_phase) helper; used by both
#     _draw_exec_header and _update_exec_status.
#   • Added _mark_phase(phase_idx, success) helper.
#   • Phase results tracked: File Copy (loop completion), Zipping (zip_folder
#     return), AWS S3 (s3_push_zip return), Cleanup (inside s3_push_zip).
#   • Globals reset at the start of each run_backup() call.
#
# New in Version 4.5:
#   • Fixed activity output appearing on the phase bar line: replaced \033[s/\033[u
#     (cursor save/restore) in _update_exec_status and _update_exec_end_time with
#     explicit absolute addressing; after each frozen-row update, cursor is moved
#     to the bottom of the scroll region so subsequent print() calls land correctly
#     in the scroll area below the dashes line
#   • Fixed _draw_exec_header to use direct ANSI escapes (\033[r \033[2J \033[H)
#     instead of clear_screen() to avoid subprocess buffering races that corrupt
#     cursor position inside the scroll region
#
# Previous Version 4.4:
#   • Added log_separator() helper; called after log_footer() to write a plain
#     dash separator line between jobs in the log file
#
# New in Version 4.3:
#   • Added [L] Log menu item: opens the configured log file in the default
#     editor (same pattern as [E] Edit); shows error message if file not found
#
# Previous Version 4.2:
#   • Fixed arrow keys exiting the script instead of navigating the menu:
#     get_key() and collect_input() now use os.read(fd, 1) instead of
#     sys.stdin.read(1) to bypass Python's I/O buffer. The old code consumed
#     all 3 bytes of an arrow sequence (\x1b[A) into Python's buffer, leaving
#     the fd empty so select() timed out and returned bare \x1b (= ESC/exit).
#   • select() timeout increased from 100 ms to 150 ms for safer ESC detection
#   • Added closing dashes line below "Option: " prompt (ANSI cursor reposition)
#
# Previous Version 4.1:
#   • Added phase status bar to execution header (row 7):
#     File Copy | Zipping | AWS S3 | Cleanup
#     Active phase is shown in bright cyan + underlined; others are dimmed
#   • _update_exec_status(phase) rewrites row 7 in-place using ANSI cursor save/restore
#   • run_backup() calls _update_exec_status() at the start of each phase
#   • EXEC_HEADER_ROWS increased from 7 to 8; --- separator moved to row 8
#
# Previous Version 4.0:
#   • S3 push after zip: when s3Push.enabled=true and profile zip=true, the
#     newly created ZIP is uploaded to s3Push.bucket/s3Push.folder via boto3
#     using credentials from backupConfig.json
#   • Folder is auto-created in S3 (zero-byte marker) if it does not exist
#   • If s3Push.deleteZipBackups=true, local zip is deleted after upload
#   • boto3/botocore imported at startup; graceful skip with message if absent
#
# Previous Version 3.9:
#   • Fixed ESC key not working: get_key() now uses select() with a 100 ms
#     timeout after reading \x1b — bare ESC returns immediately instead of
#     blocking indefinitely waiting for a second byte
#   • After a backup completes, prompt now reads "Backup complete. Press Enter
#     to continue..." instead of the generic "Press Enter to return to menu..."
#   • Exit screen (copyright + closing = line) now reliably displays on ESC
#     and Q since ESC handling is no longer blocked
#
# Previous Version 3.8:
#   • Stationary execution header: while a backup runs, the top 7 lines are
#     frozen (ANSI scroll region) showing Executing / Start Time / End Time
#   • End Time updates in-place when backup completes
#   • Scroll region resets to full screen after backup finishes
#   • Removed redundant clear_screen()+header() calls before run_backup()
#
# Previous Version 3.7:
#   • Fixed Q+Enter requiring two presses: collect_input() now holds raw mode
#     open for the entire input session instead of toggling it per character via
#     get_key(), preventing Enter from being lost in cooked-mode buffering
#   • Replaced custom show_exit_screen() with CB9Lib exit_screen() — now shows
#     the correct closing = separator line per CB9 standard
#   • Added exit_screen to CB9Lib imports; renamed internal helper to do_exit()
#   • ESC from collect_input() now calls do_exit() (same as menu-level ESC)
#
# Previous Version 3.6:
#   • Added successAudio/failureAudio support via config file
#   • Reads sound paths from backupConfig.json; falls back to audio/ folder defaults
#   • Plays success sound after each backup completes via CB9Lib play_sound()
#
# Previous Version 3.5:
#   • Renamed config key deleteAfterZip → deleteBackupFolderAfterZip
#   • Old key still accepted as fallback for backward compatibility
#
# Previous Version 3.4:
#   • [I] now shows info for the currently selected (highlighted) profile
#   • [I #] still works for direct access by number
#   • Updated legend: [I] Info instead of [I #] Info
#
# Previous Version 3.3:
#   • Renamed config file to backupConfig.json (CB9Lib standard)
#   • Hybrid input: ESC/arrows react instantly, letters/numbers wait for Enter
#   • Added "Option: " prompt per CB9Lib standard
#   • Multi-digit profile selection (1-99+)
#   • Updated copyright to 2026
#
# Previous Version 3.2:
#   • Added "extensions" filter for source folders
#   • Format: {"path": "/path", "recursive": 0, "extensions": [".cnf", ".conf"]}
#   • Only files matching specified extensions are backed up
#   • Optional field - if not specified, all files are backed up
#
# Previous Version 3.1:
#   • Added "desc" field support for profile descriptions
#   • SHIFT+NUMBER keys display detailed profile information
#   • Enhanced documentation viewing without running backups
#
# Previous Version 3.0:
#   • BREAKING CHANGE: sourceFolders now supports per-source recursive settings
#   • New format: {"path": "/path/to/folder", "recursive": 1}
#   • Backward compatible: still accepts old string format
#   • Each source folder can have its own recursive setting
#   • Old profile-level "recursive" field removed in new format
#
# Previous Version 2.9:
#   • Added "recursive" field to profiles (0 = non-recursive, 1 = recursive)
#   • Recursive mode includes all subdirectories and files
#   • Non-recursive mode only copies top-level files
#   • Defaults to non-recursive if field not specified
#
# Previous Version 2.8:
#   • Multiple source folders now backed up into single timestamped folder
#   • Each source creates a subfolder using sanitized path name
#   • Single ZIP file contains all sources (when zip enabled)
#   • Single source behavior unchanged (no subfolder created)
#
# Previous Version 2.7:
#   • Changed backup to non-recursive (only copies files at top level)
#   • Subdirectories are no longer backed up
#   • Only files directly in the source folder are copied
#
# Previous Version 2.6:
#   • Switched to single-keypress input with get_key() function
#   • Instant response navigation (no Enter key needed)
#   • Removed [I <ID>] Profile info option for streamlined interface
#   • Removed [V] View config option
#   • Simplified legend: [1-9] Backup  [E] Edit  [Q] Quit
#   • Only numeric selection (1-9) supported, removed text ID lookup
#   • Consistent UX with backupMySQL and showAliases projects
#   • Added profile-specific rolling logs (backup-{profileId}.log)
#   • Integrated CB9Lib log_header() and log_footer() functions
#
# Previous Version 2.5:
#   • Enhanced UI with brighter profile colors and bold formatting
#   • Added [E] Edit option to open backup.json in default editor
#   • Simplified profile display (combined source/dest on one line)
#   • Removed extra separator lines for cleaner layout
#   • Dynamic terminal width for menu separators
#
# Previous Version 2.4:
#   • Integrated CB9Lib package for colors, UI, and utilities
#   • Enhanced color system with automatic TTY detection
#   • Improved file/folder operations using CB9Lib utilities
#   • Better logging and timestamp generation
#   • Consistent Cloud Box 9 branding across all functions
#
# -----------------------------------------------------------------------------
# Dependencies:
#   • CB9Lib - Cloud Box 9 Python Library (colors, UI, file utilities)
#   • Python 3.10+
# -----------------------------------------------------------------------------
# Copyright © 2026 Cloud Box 9 Inc. All rights reserved.
# =============================================================================

import os
import sys
import shutil
import select
import termios
import tty
from datetime import datetime
import time

try:
    import boto3
    from botocore.exceptions import ClientError
    _BOTO3_AVAILABLE = True
except ImportError:
    _BOTO3_AVAILABLE = False

# CB9Lib imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # bundled CB9Lib (self-contained)
from CB9Lib import (
    get_width, clear_screen, header, footerMenu, exit_screen, pause,
    color_text, RED, GREEN, YELLOW, CYAN, MAGENTA, WHITE, BOLD, BRIGHT_YELLOW, DIM, UNDERLINE, RESET,
    load_json_config, save_json_config,
    ensure_folder, folder_exists, file_exists,
    write_log, get_timestamp, log_header, log_footer,
    get_project_sound, play_sound
)

# -----------------------------------------------------------------------------
# Constants
# -----------------------------------------------------------------------------

VERSION = "v4.7"
SCRIPT_NAME = "Backup"
EXEC_HEADER_ROWS = 8  # Number of frozen lines in the execution status header

# Phase indices for the status bar
PHASE_COPY    = 0
PHASE_ZIP     = 1
PHASE_S3      = 2
PHASE_CLEANUP = 3
EXEC_PHASES   = ['File Copy', 'Zipping', 'AWS S3', 'Cleanup']

_done_phases   = set()  # Phase indices that completed successfully (show ✓)
_failed_phases = set()  # Phase indices that completed with errors  (show ❌)
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))

_DEFAULT_SOUND_SUCCESS = os.path.join(SCRIPT_DIR, "audio", "success.mp3")
_DEFAULT_SOUND_FAILURE = os.path.join(SCRIPT_DIR, "audio", "failure.wav")

# -----------------------------------------------------------------------------
# Utility Functions
# -----------------------------------------------------------------------------

def get_key():
    """Capture single keypress; handle arrow-key escape sequences gracefully.

    Uses os.read(fd, 1) to bypass Python's I/O buffer so that select() can
    accurately detect remaining bytes of an escape sequence. Without this,
    Python's buffered stdin consumes all 3 bytes of \x1b[A at once, leaving
    the fd empty — select then times out and returns bare \x1b (= ESC/exit).
    Uses select() with a 150 ms timeout after reading ESC so a bare ESC press
    returns immediately instead of blocking.
    """
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = os.read(fd, 1).decode('utf-8', errors='replace')
        if ch == "\x1b":
            # Peek: if another byte arrives within 150 ms it's an escape sequence
            ready, _, _ = select.select([fd], [], [], 0.15)
            if ready:
                next1 = os.read(fd, 1).decode('utf-8', errors='replace')
                if next1 == "[":
                    next2 = os.read(fd, 1).decode('utf-8', errors='replace')
                    ch = f"\x1b[{next2}"
                else:
                    ch = "\x1b" + next1
            # else: bare ESC — ch stays "\x1b"
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def timestamped_folder_name(profile_id):
    """Generate timestamped folder name using CB9Lib timestamp."""
    return get_timestamp().replace("-", "_").replace("_", "-", 2) + "_" + profile_id

def sanitize_source_path(source_path):
    """Convert source path to a safe folder name by replacing special chars."""
    # Expand ~ to full path
    expanded = os.path.expanduser(source_path)
    # Remove leading slash and replace remaining slashes with underscores
    sanitized = expanded.lstrip('/').replace('/', '_')
    return sanitized

def ensure_log_file(log_path):
    """Ensure log file exists with header."""
    log_path_expanded = os.path.expanduser(log_path)
    ensure_folder(os.path.dirname(log_path_expanded))
    if not file_exists(log_path_expanded):
        with open(log_path_expanded, "w", encoding="utf-8") as f:
            f.write("------------------------------------------------------------\n")
            f.write(f"Backup Log created {datetime.now()}\n")
            f.write("------------------------------------------------------------\n")

def log_message(log_path, message):
    """Write log message to file using CB9Lib."""
    log_path_expanded = os.path.expanduser(log_path)
    log_line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n"
    with open(log_path_expanded, "a", encoding="utf-8") as f:
        f.write(log_line)

def log_separator(log_path):
    """Write a blank line + dash separator + blank line between jobs."""
    try:
        log_path_expanded = os.path.expanduser(log_path)
        with open(log_path_expanded, "a", encoding="utf-8") as f:
            f.write("\n" + "-" * 80 + "\n\n")
    except Exception:
        pass

# -----------------------------------------------------------------------------
# Load JSON Configuration
# -----------------------------------------------------------------------------

def load_backup_config():
    """Load backupConfig.json configuration using CB9Lib."""
    config_path = os.path.join(os.path.dirname(__file__), "backupConfig.json")
    return load_json_config(config_path)

# -----------------------------------------------------------------------------
# Folder Copy Logic
# -----------------------------------------------------------------------------

def file_matches_extensions(filename, extensions):
    """Check if filename matches any of the specified extensions.

    Args:
        filename: The filename to check
        extensions: List of extensions (e.g., [".cnf", ".conf"]) or None for all files

    Returns:
        True if file matches an extension or extensions is None/empty
    """
    if not extensions:
        return True
    return any(filename.lower().endswith(ext.lower()) for ext in extensions)


def copy_folder(source_folder, dest_folder, ignore_files, log_file, subfolder_name=None, recursive=False, extensions=None):
    """Copy folder contents with ignore list, using CB9Lib utilities.

    Args:
        source_folder: Source directory to copy from
        dest_folder: Destination directory to copy to
        ignore_files: List of filenames to skip
        log_file: Path to log file
        subfolder_name: Optional subfolder to create within dest_folder for this source
        recursive: If True, copy subdirectories recursively. If False, only copy top-level files.
        extensions: Optional list of file extensions to include (e.g., [".cnf", ".conf"])
    """
    # If subfolder is specified, create it within dest_folder
    if subfolder_name:
        dest_folder = os.path.join(dest_folder, subfolder_name)

    ensure_folder(dest_folder)

    if recursive:
        # Recursive mode: copy entire directory tree
        for root, dirs, files in os.walk(source_folder):
            # Filter out ignored directories
            dirs[:] = [d for d in dirs if d not in ignore_files]

            rel_path = os.path.relpath(root, source_folder)
            dest_dir = os.path.join(dest_folder, rel_path) if rel_path != '.' else dest_folder
            ensure_folder(dest_dir)

            for file_name in files:
                if file_name in ignore_files:
                    continue

                # Check extension filter
                if not file_matches_extensions(file_name, extensions):
                    continue

                src_file = os.path.join(root, file_name)
                dest_file = os.path.join(dest_dir, file_name)

                try:
                    shutil.copy(src_file, dest_file)
                    # log_message(log_file, f"Copied {src_file} → {dest_file}")
                except Exception as e:
                    log_message(log_file, f"[SKIPPED] {src_file} → {dest_file} ({e})")
    else:
        # Non-recursive mode: only copy files at the top level
        try:
            items = os.listdir(source_folder)
        except Exception as e:
            log_message(log_file, f"[ERROR] Cannot read source folder {source_folder}: {e}")
            return

        for item_name in items:
            if item_name in ignore_files:
                continue

            src_path = os.path.join(source_folder, item_name)
            dest_path = os.path.join(dest_folder, item_name)

            # Only copy files, not directories
            if os.path.isfile(src_path):
                # Check extension filter
                if not file_matches_extensions(item_name, extensions):
                    continue

                try:
                    shutil.copy(src_path, dest_path)
                    # log_message(log_file, f"Copied {src_path} → {dest_path}")
                except Exception as e:
                    log_message(log_file, f"[SKIPPED] {src_path} → {dest_path} ({e})")

# -----------------------------------------------------------------------------
# ZIP and Delete Logic
# -----------------------------------------------------------------------------

def zip_folder(folder_path, zip_name):
    shutil.make_archive(zip_name, 'zip', folder_path)
    return f"{zip_name}.zip"

def delete_folder(folder_path):
    try:
        shutil.rmtree(folder_path)
    except Exception as e:
        print(f"Warning: Unable to delete folder {folder_path}: {e}")

# -----------------------------------------------------------------------------
# Execution Status Header (frozen ANSI scroll region)
# -----------------------------------------------------------------------------

def _format_run_time(dt):
    """Format a datetime as CB9-style time: 2:34:05 pm."""
    hour = dt.hour % 12 or 12
    ampm = 'am' if dt.hour < 12 else 'pm'
    return f"{hour}:{dt.minute:02d}:{dt.second:02d} {ampm}"


def _draw_exec_header(profile_id, start_time_str):
    """Clear screen, draw 8-line frozen execution header, set ANSI scroll region.

    Header layout (rows 1-8):
      ====...               (row 1)
       Backup vX.Y          (row 2)
      ====...               (row 3)
       Executing : <id>     (row 4)
       Start Time: <time>   (row 5)
       End Time  : Running  (row 6)
       File Copy | Zipping | AWS S3 | Cleanup  (row 7)
      ----...               (row 8)
    Rows 9 → terminal height scroll freely.
    """
    width = get_width()
    sep_eq   = "=" * width
    sep_dash = "-" * width
    # Build initial status bar (no phase active yet)
    status_bar = f"  {_build_phase_bar(-1)}"
    # Use direct ANSI escapes instead of clear_screen() to avoid subprocess
    # buffering races that corrupt cursor position inside the scroll region.
    sys.stdout.write("\033[r")    # reset any active scroll region
    sys.stdout.write("\033[2J")   # erase entire display
    sys.stdout.write("\033[H")    # cursor to home (row 1, col 1)
    sys.stdout.flush()
    print(sep_eq)
    print(f" Backup {VERSION}")
    print(sep_eq)
    print(f" Executing : {profile_id}")
    print(f" Start Time: {start_time_str}")
    print(f" End Time  : Running...")
    print(status_bar)
    print(sep_dash)
    # Set scroll region: rows 9 to terminal height
    term_rows = shutil.get_terminal_size().lines
    sys.stdout.write(f"\033[{EXEC_HEADER_ROWS + 1};{term_rows}r")
    sys.stdout.write(f"\033[{EXEC_HEADER_ROWS + 1};1H")
    sys.stdout.flush()


def _update_exec_end_time(end_time_str):
    """Overwrite row 6 (End Time) of the frozen header in-place.

    Uses explicit absolute addressing instead of cursor save/restore to avoid
    terminal incompatibilities with \\033[s/\\033[u inside scroll regions.
    """
    term_rows = shutil.get_terminal_size().lines
    sys.stdout.write("\033[6;1H")                   # jump to row 6
    sys.stdout.write("\033[2K")                      # clear line
    sys.stdout.write(f" End Time  : {end_time_str}")
    sys.stdout.write(f"\033[{term_rows};1H")         # return cursor to bottom of scroll area
    sys.stdout.flush()


def _build_phase_bar(active_phase):
    """Build the phase bar string with ✓/❌/active/pending indicators.

    active_phase: phase index (0-3), or -1 for no active phase.
    """
    parts = []
    for i, name in enumerate(EXEC_PHASES):
        if i in _done_phases:
            parts.append(f"{GREEN}✓ {name}{RESET}")
        elif i in _failed_phases:
            parts.append(f"{RED}❌ {name}{RESET}")
        elif i == active_phase:
            parts.append(f"{CYAN}{UNDERLINE}{name}{RESET}")
        else:
            parts.append(f"{DIM}{name}{RESET}")
    return "  |  ".join(parts)


def _mark_phase(phase_idx, success):
    """Mark a phase as done (✓) or failed (❌) and refresh the status bar."""
    global _done_phases, _failed_phases
    if success:
        _done_phases.add(phase_idx)
    else:
        _failed_phases.add(phase_idx)
    _update_exec_status(phase_idx)  # Redraw — done/failed check takes precedence over active


def _update_exec_status(active_phase):
    """Rewrite row 7 (status bar) highlighting the currently active phase.

    active_phase: one of PHASE_COPY, PHASE_ZIP, PHASE_S3, PHASE_CLEANUP, or -1.
    Active phase: bright cyan + underlined.  Done: green ✓.  Failed: red ❌.

    Uses explicit absolute addressing instead of cursor save/restore to avoid
    terminal incompatibilities with \\033[s/\\033[u that caused activity output
    to appear on the same line as the phase bar.  After updating row 7, the
    cursor is placed at the bottom of the scroll region so subsequent print()
    calls land in the scroll area, not in the frozen header.
    """
    bar = _build_phase_bar(active_phase)
    term_rows = shutil.get_terminal_size().lines
    sys.stdout.write("\033[7;1H")                # jump to row 7
    sys.stdout.write("\033[2K")                  # clear line
    sys.stdout.write(f" {bar}")                  # write phase bar
    sys.stdout.write(f"\033[{term_rows};1H")     # return cursor to bottom of scroll area
    sys.stdout.flush()


def _reset_exec_header():
    """Reset scroll region to full screen; move cursor below the header."""
    sys.stdout.write("\033[r")                              # reset scroll region
    sys.stdout.write(f"\033[{EXEC_HEADER_ROWS + 2};1H")   # position below header
    sys.stdout.flush()


# -----------------------------------------------------------------------------
# S3 Push
# -----------------------------------------------------------------------------

def s3_push_zip(zip_file_path, s3_cfg, profile_log):
    """Upload a ZIP file to S3 and optionally delete the local copy.

    Creates the target folder (zero-byte key) in the bucket if it does not
    already exist.  Reads credentials directly from s3_cfg so no ~/.aws config
    is required.

    Returns True on success, False on any error.
    """
    if not _BOTO3_AVAILABLE:
        msg = "boto3 not installed — S3 push skipped. Run: pip install boto3"
        log_message(profile_log, msg)
        print(color_text(f"  {msg}", fg=RED))
        return False

    bucket       = s3_cfg.get("bucket", "")
    folder       = s3_cfg.get("folder", "").strip("/")
    region       = s3_cfg.get("region", "us-east-1")
    key_id       = s3_cfg.get("aws_access_key_id", "")
    secret       = s3_cfg.get("aws_secret_access_key", "")
    delete_local = s3_cfg.get("deleteZipBackups", False)

    filename   = os.path.basename(zip_file_path)
    folder_key = f"{folder}/"
    object_key = f"{folder}/{filename}"

    try:
        client = boto3.client(
            "s3",
            region_name=region,
            aws_access_key_id=key_id,
            aws_secret_access_key=secret,
        )

        # Ensure the folder marker exists in the bucket
        try:
            client.head_object(Bucket=bucket, Key=folder_key)
        except ClientError as e:
            if e.response["Error"]["Code"] in ("404", "NoSuchKey"):
                client.put_object(Bucket=bucket, Key=folder_key, Body=b"")
                msg = f"S3: Created folder s3://{bucket}/{folder_key}"
                log_message(profile_log, msg)
                print(color_text(f"  S3: Created folder s3://{bucket}/{folder}/", fg=CYAN))
            else:
                raise

        # Upload the zip file
        file_size = os.path.getsize(zip_file_path)
        log_message(profile_log, f"S3: Uploading {filename} ({file_size:,} bytes) → s3://{bucket}/{object_key}")
        print(color_text(f"  S3: Uploading {filename} ({file_size:,} bytes)...", fg=CYAN))

        client.upload_file(zip_file_path, bucket, object_key)

        log_message(profile_log, f"S3: Upload complete → s3://{bucket}/{object_key}")
        print(color_text(f"  S3: Upload complete → s3://{bucket}/{object_key}", fg=GREEN))

        # Phase 4: Cleanup — delete local zip if configured
        if delete_local:
            _update_exec_status(PHASE_CLEANUP)
            os.remove(zip_file_path)
            log_message(profile_log, f"S3: Deleted local zip: {zip_file_path}")
            print(color_text(f"  S3: Deleted local zip: {filename}", fg=GREEN))
            _mark_phase(PHASE_CLEANUP, True)

        return True

    except Exception as e:
        msg = f"S3 push failed: {e}"
        log_message(profile_log, msg)
        print(color_text(f"  {msg}", fg=RED))
        return False


# -----------------------------------------------------------------------------
# Run Backup
# -----------------------------------------------------------------------------

def run_backup(profile, log_file):
    """Run backup for a profile using CB9Lib utilities."""
    profile_id = profile["profileId"]
    source_folders = profile["sourceFolders"]
    dest_folder = os.path.expanduser(profile["destinationFolder"])
    alt_folder = os.path.expanduser(profile["altDestinationFolder"])
    zip_enabled = profile.get("zip", 0)
    delete_after_zip = profile.get("deleteBackupFolderAfterZip", profile.get("deleteAfterZip", 0))
    profile_recursive = profile.get("recursive", 0)  # Profile-level default

    # Use per-profile log if enabled in config, otherwise write to main log
    if config.get("perProfileLogs", 0):
        profile_log = os.path.expanduser(f"~/Documents/log/backup-{profile_id}.log")
    else:
        profile_log = os.path.expanduser(log_file)

    # Reset phase status tracking for this run
    global _done_phases, _failed_phases
    _done_phases   = set()
    _failed_phases = set()

    # Draw frozen execution header and set scroll region
    start_dt = datetime.now()
    _draw_exec_header(profile_id, _format_run_time(start_dt))

    # Log header at start of backup job
    log_header(f"Backup {profile_id}", VERSION, profile_log)

    active_dest = dest_folder if folder_exists(dest_folder) else alt_folder
    log_message(profile_log, f"Starting backup for {profile_id} → {active_dest}")
    print(color_text(f"\nBacking up → {active_dest}", fg=YELLOW, style=BOLD))

    # Create one timestamped backup folder for all sources
    backup_name = timestamped_folder_name(profile_id)
    output_path = os.path.join(active_dest, backup_name)
    ensure_folder(output_path)

    # Determine if we need subfolders (multiple sources)
    use_subfolders = len(source_folders) > 1

    # Phase 1: File Copy
    _update_exec_status(PHASE_COPY)
    _copy_had_errors = False

    # Process each source folder
    for source_item in source_folders:
        # Support both old format (string) and new format (object with path and recursive)
        if isinstance(source_item, str):
            # Old format: string path, use profile-level recursive setting
            source_path = source_item
            source_recursive = profile_recursive
            source_extensions = None
        else:
            # New format: object with path, per-source recursive setting, and optional extensions
            source_path = source_item.get("path", source_item.get("sourcePath", ""))
            source_recursive = source_item.get("recursive", profile_recursive)
            source_extensions = source_item.get("extensions", None)

        # Expand ~ in source path
        expanded_source = os.path.expanduser(source_path)

        if not folder_exists(expanded_source):
            log_message(profile_log, f"Source folder not found: {source_path}")
            _copy_had_errors = True
            continue

        mode = "recursive" if source_recursive else "non-recursive"
        ext_info = f" [{', '.join(source_extensions)}]" if source_extensions else ""

        # If multiple sources, create subfolder for each source
        if use_subfolders:
            subfolder_name = sanitize_source_path(source_path)
            log_message(profile_log, f"Backing up {source_path} ({mode}{ext_info}) → {subfolder_name}/")
            print(f"  Copying {source_path} ({mode}{ext_info}) → {subfolder_name}/")
            copy_folder(expanded_source, output_path, config["ignoreFiles"], profile_log, subfolder_name, source_recursive, source_extensions)
        else:
            # Single source: copy directly into backup folder
            log_message(profile_log, f"Backing up {source_path} ({mode}{ext_info})")
            print(f"  Copying {source_path} ({mode}{ext_info})")
            copy_folder(expanded_source, output_path, config["ignoreFiles"], profile_log, None, source_recursive, source_extensions)

    _mark_phase(PHASE_COPY, not _copy_had_errors)

    # Phase 2: Zipping
    created_zip_file = None
    if zip_enabled:
        _update_exec_status(PHASE_ZIP)
        zip_path = os.path.join(active_dest, backup_name)
        zip_file = zip_folder(output_path, zip_path)
        created_zip_file = zip_file
        _mark_phase(PHASE_ZIP, zip_file is not None)
        if zip_file:
            log_message(profile_log, f"Zipped backup to {zip_file}")
            print(color_text(f"Created ZIP: {os.path.basename(zip_file)}", fg=GREEN))
        if delete_after_zip:
            delete_folder(output_path)
            log_message(profile_log, f"Deleted backup folder after zip: {output_path}")
            print(color_text("Deleted backup folder after zip", fg=GREEN))

    # Phase 3: AWS S3 push
    s3_cfg     = config.get("s3Push", {})
    s3_enabled = s3_cfg.get("enabled", False)
    s3_success = None
    if created_zip_file and s3_enabled:
        _update_exec_status(PHASE_S3)
        print(color_text("\nPushing to S3...", fg=YELLOW, style=BOLD))
        s3_success = s3_push_zip(created_zip_file, s3_cfg, profile_log)
        _mark_phase(PHASE_S3, s3_success)

    log_message(profile_log, f"Backup completed for {profile_id}\n")
    print(color_text(f"\nBackup completed for {profile_id}", fg=GREEN, style=BOLD))
    play_sound(get_project_sound(SCRIPT_NAME, 'successAudio', sound_success))

    # Log footer at end of backup job
    log_footer(f"Backup {profile_id}", VERSION, profile_log)
    log_separator(profile_log)

    # Update frozen header with actual end time, then restore full scroll region
    end_dt = datetime.now()
    _update_exec_end_time(_format_run_time(end_dt))
    _reset_exec_header()

    return {
        'profile_id':   profile_id,
        'active_dest':  active_dest,
        'start_dt':     start_dt,
        'end_dt':       end_dt,
        'copy_success': not _copy_had_errors,
        'zip_enabled':  bool(zip_enabled),
        'zip_success':  (created_zip_file is not None) if zip_enabled else None,
        's3_enabled':   s3_enabled,
        's3_success':   s3_success,
    }

# -----------------------------------------------------------------------------
# Display Profiles / Menu
# -----------------------------------------------------------------------------

def shorten_path(path):
    """Replace the user's home directory with ~ for cleaner display."""
    return path.replace(os.path.expanduser("~"), "~")

def display_profiles(profiles, show_header=True, selected_index=0):
    """Display all available backup profiles using CB9Lib colors."""
    if show_header:
        header("Backup", VERSION, "Available Backup Profiles")

    width = get_width()

    for i, profile in enumerate(profiles):
        # Extract first source path (handles both string and object format)
        first_source = profile['sourceFolders'][0]
        if isinstance(first_source, str):
            first_source_path = first_source
        else:
            first_source_path = first_source.get('path', first_source.get('sourcePath', ''))

        if i == selected_index:
            arrow = color_text("▶", fg=BRIGHT_YELLOW, style=BOLD)
            profile_num = color_text(str(i + 1), fg=BRIGHT_YELLOW, style=BOLD)
            profile_id = color_text(profile['profileId'], fg=BRIGHT_YELLOW, style=BOLD)
            profile_name = color_text(profile['name'], fg=BRIGHT_YELLOW, style=BOLD)
            print(f"{arrow} {profile_num}. {profile_id:20s} | {profile_name}")
            print(color_text(f"     {shorten_path(first_source_path)} → {shorten_path(profile['destinationFolder'])}", fg=BRIGHT_YELLOW))
        else:
            profile_num = color_text(str(i + 1), fg=BRIGHT_YELLOW, style=BOLD)
            profile_id = color_text(profile['profileId'], fg=BRIGHT_YELLOW, style=BOLD)
            profile_name = color_text(profile['name'], fg=WHITE, style=BOLD)
            print(f"  {profile_num}. {profile_id:20s} | {profile_name}")
            print(f"     {shorten_path(first_source_path)} → {shorten_path(profile['destinationFolder'])}")

        if i < len(profiles) - 1:
            print("-" * width)

# -----------------------------------------------------------------------------
# Profile Info Display
# -----------------------------------------------------------------------------

def show_profile_info(profiles, identifier, show_header=True):
    """Display detailed profile information using CB9Lib colors."""
    if show_header:
        header("Backup", VERSION, "Available Backup Profiles")

    matched = None
    for profile in profiles:
        if profile["profileId"].lower() == identifier.lower() or profile["name"].lower() == identifier.lower():
            matched = profile
            break

    if matched:
        print(color_text(f"\nProfile Information: {matched['name']}", fg=YELLOW, style=BOLD))
        print("------------------------------------------------------------------------------")
        print(f"Profile ID:      {color_text(matched['profileId'], fg=CYAN)}")
        print(f"Name:            {matched['name']}")

        # Display source folders with their recursive settings and extensions
        print(f"Source Folders:")
        profile_recursive = matched.get('recursive', 0)
        for source_item in matched['sourceFolders']:
            if isinstance(source_item, str):
                source_path = source_item
                source_recursive = profile_recursive
                source_extensions = None
            else:
                source_path = source_item.get('path', source_item.get('sourcePath', ''))
                source_recursive = source_item.get('recursive', profile_recursive)
                source_extensions = source_item.get('extensions', None)

            mode = color_text('[R]' if source_recursive else '[NR]', fg=CYAN)
            ext_info = color_text(f" {source_extensions}", fg=YELLOW) if source_extensions else ""
            print(f"  {mode} {shorten_path(source_path)}{ext_info}")

        print(f"Destination:     {shorten_path(matched['destinationFolder'])}")
        print(f"Alt Destination: {shorten_path(matched['altDestinationFolder'])}")
        print(f"ZIP Enabled:     {color_text('Yes' if matched.get('zip', 0) else 'No', fg=GREEN if matched.get('zip', 0) else RED)}")
        _del = matched.get("deleteBackupFolderAfterZip", matched.get("deleteAfterZip", 0))
        print(f"Delete Backup Folder After:    {color_text('Yes' if _del else 'No', fg=GREEN if _del else RED)}")
        print("------------------------------------------------------------------------------")
    else:
        print(color_text(f"Profile not found: {identifier}", fg=RED))

# -----------------------------------------------------------------------------
# Interactive Menu
# -----------------------------------------------------------------------------

def show_backup_summary(result):
    """Display the post-backup summary screen."""
    width      = get_width()
    profile_id = result['profile_id']
    active_dest = result['active_dest']
    start_dt   = result['start_dt']
    end_dt     = result['end_dt']
    duration   = end_dt - start_dt
    run_str    = str(duration).split('.')[0]
    start_str  = start_dt.strftime('%b %-d, %Y %-I:%M %p')
    end_str    = end_dt.strftime('%b %-d, %Y %-I:%M %p')

    clear_screen()
    header(SCRIPT_NAME, VERSION, "Backup Summary")
    print()
    print(f"  {color_text('BACKUP REPORT', fg=CYAN, style=BOLD)}")
    print("  " + "-" * (width - 4))
    print()
    print(f"  {color_text(profile_id, fg=BRIGHT_YELLOW, style=BOLD)}")
    print(f"  Destination: {color_text(shorten_path(active_dest), fg=DIM)}")
    print()

    copy_mark = "\u2705" if result['copy_success'] else "\u274c"
    print(f"    {copy_mark}  File Copy")

    if result['zip_enabled']:
        zip_mark = "\u2705" if result['zip_success'] else "\u274c"
        print(f"    {zip_mark}  Zipped")
    else:
        print(f"    \u29f9  Zip Disabled")

    if result['s3_enabled']:
        if result['s3_success'] is True:
            print(f"    \u2705  S3 Push")
        elif result['s3_success'] is False:
            print(f"    \u274c  S3 Push")
        else:
            print(f"    \u29f9  S3 Push Skipped")
    else:
        print(f"    \u29f9  S3 Disabled")

    print()
    print("  " + "-" * (width - 4))
    print()
    print(f"  Start Time:  {start_str}")
    print(f"  End Time:    {end_str}")
    print(f"  Run Time:    {run_str}")
    print()


def do_exit():
    """Display the CB9-standard exit screen and terminate."""
    exit_screen(SCRIPT_NAME, VERSION)
    sys.exit(0)


def collect_input(first_char: str = "") -> str:
    """Collect input characters until Enter, holding raw mode for the full
    session so a quickly-typed Enter is never lost between mode switches.
    Uses os.read(fd, 1) to bypass Python's I/O buffering."""
    input_str = first_char
    if first_char:
        print(first_char, end='', flush=True)

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        while True:
            ch = os.read(fd, 1).decode('utf-8', errors='replace')
            if ch == "\r" or ch == "\n":
                print()
                return input_str
            elif ch == "\x1b":  # ESC — exit immediately
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
                do_exit()
            elif ch == "\x7f" or ch == "\b":  # Backspace
                if input_str:
                    input_str = input_str[:-1]
                    print("\b \b", end='', flush=True)
            elif ch.isprintable():
                input_str += ch
                print(ch, end='', flush=True)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return input_str


def show_profile_detail(profile):
    """Display detailed profile information."""
    clear_screen()
    header("Backup", VERSION, "Profile Information")

    print(f"\n{color_text(profile.get('name', 'N/A'), fg=BRIGHT_YELLOW, style=BOLD)}")
    print(f"{color_text('ID: ' + profile.get('profileId', 'N/A'), fg=CYAN, style=BOLD)}\n")

    desc = profile.get("desc", "No description available.")
    print(f"{desc}\n")

    # Display source folders with their recursive settings and extensions
    print(f"{color_text('Source Folders:', fg=YELLOW, style=BOLD)}")
    profile_recursive = profile.get('recursive', 0)
    for source_item in profile['sourceFolders']:
        if isinstance(source_item, str):
            source_path = source_item
            source_recursive = profile_recursive
            source_extensions = None
        else:
            source_path = source_item.get('path', source_item.get('sourcePath', ''))
            source_recursive = source_item.get('recursive', profile_recursive)
            source_extensions = source_item.get('extensions', None)

        mode = color_text('[R]' if source_recursive else '[NR]', fg=CYAN)
        ext_info = color_text(f" {source_extensions}", fg=YELLOW) if source_extensions else ""
        print(f"  {mode} {shorten_path(source_path)}{ext_info}")

    print(f"\n{color_text('Destination:', fg=YELLOW, style=BOLD)} {shorten_path(profile.get('destinationFolder', 'N/A'))}")
    print(f"{color_text('Alt Destination:', fg=YELLOW, style=BOLD)} {shorten_path(profile.get('altDestinationFolder', 'N/A'))}")

    zip_status = color_text('Yes', fg=GREEN) if profile.get('zip', 0) else color_text('No', fg=RED)
    delete_status = color_text('Yes', fg=GREEN) if profile.get('deleteBackupFolderAfterZip', profile.get('deleteAfterZip', 0)) else color_text('No', fg=RED)

    print(f"{color_text('ZIP Enabled:', fg=YELLOW, style=BOLD)} {zip_status}")
    print(f"{color_text('Delete Backup Folder After:', fg=YELLOW, style=BOLD)} {delete_status}")

    input(color_text("\nPress Enter to return to menu...", fg=YELLOW))


def interactive_menu(config):
    """Interactive menu using CB9Lib UI components with hybrid input."""
    profiles = config["profiles"]
    config_path = os.path.join(os.path.dirname(__file__), "backupConfig.json")
    selected_index = 0

    while True:
        display_profiles(profiles, show_header=True, selected_index=selected_index)
        width = get_width()

        print("-" * width)
        legend = (
            color_text("[↑/↓]", fg=BRIGHT_YELLOW, style=BOLD) + " Select  " +
            color_text("[Enter]", fg=BRIGHT_YELLOW, style=BOLD) + " Run  " +
            color_text("[I]", fg=BRIGHT_YELLOW, style=BOLD) + " Info  " +
            color_text("[E]", fg=BRIGHT_YELLOW, style=BOLD) + " Edit  " +
            color_text("[L]", fg=BRIGHT_YELLOW, style=BOLD) + " Log  " +
            color_text("[Q/ESC]", fg=BRIGHT_YELLOW, style=BOLD) + " Quit"
        )
        print(legend)
        print("-" * width)
        # Print "Option: " then closing dashes on next line; reposition cursor after "Option: "
        sys.stdout.write(f"Option: \n{'-' * width}")
        sys.stdout.write("\033[1A\033[8C")   # cursor up 1 line, right 8 chars
        sys.stdout.flush()

        # Use get_key() for instant keypress detection
        k = get_key()

        # ESC exits immediately
        if k == "\x1b":
            do_exit()

        # Arrow keys for navigation (instant)
        elif k == "\x1b[A":  # Up arrow
            selected_index = (selected_index - 1) % len(profiles)
            continue
        elif k == "\x1b[B":  # Down arrow
            selected_index = (selected_index + 1) % len(profiles)
            continue

        # Enter runs selected profile
        elif k == "\r" or k == "\n":
            result = run_backup(profiles[selected_index], config["logFile"])
            input(color_text("\nBackup complete. Press Enter to continue...", fg=YELLOW))
            show_backup_summary(result)
            pause("  Press Enter to exit...")
            do_exit()

        # All other keys: collect full input then process
        else:
            user_input = collect_input(k).strip().lower()

            if not user_input:
                continue

            # Q quits
            if user_input == "q":
                do_exit()

            # Open log file
            elif user_input == "l":
                log_path = os.path.expanduser(config.get("logFile", ""))
                clear_screen()
                header("Backup", VERSION)
                if log_path and os.path.exists(log_path):
                    print(color_text(f"Opening {log_path} in default editor...", fg=YELLOW))
                    os.system(f'open "{log_path}"')
                else:
                    print(color_text(f"Log file not found: {log_path}", fg=RED))
                input(color_text("\nPress Enter to return to menu...", fg=YELLOW))

            # Edit config
            elif user_input == "e":
                clear_screen()
                header("Backup", VERSION)
                print(color_text(f"Opening {config_path} in default editor...", fg=YELLOW))
                os.system(f'open "{config_path}"')
                print(color_text("\nNote: Restart the script to load changes.", fg=CYAN))
                input(color_text("\nPress Enter to return to menu...", fg=YELLOW))

            # Info command: [I] = selected profile, [I #] = profile by number
            elif user_input == "i" or (user_input.startswith("i ") and user_input[2:].strip().isdigit()):
                if user_input == "i":
                    show_profile_detail(profiles[selected_index])
                else:
                    idx = int(user_input[2:].strip())
                    if 1 <= idx <= len(profiles):
                        show_profile_detail(profiles[idx - 1])
                    else:
                        clear_screen()
                        header("Backup", VERSION)
                        print(color_text(f"Invalid profile number: {idx}. Valid range: 1-{len(profiles)}", fg=RED))
                        input(color_text("\nPress Enter to return to menu...", fg=YELLOW))

            # Numeric selection
            elif user_input.isdigit():
                idx = int(user_input)
                if 1 <= idx <= len(profiles):
                    result = run_backup(profiles[idx - 1], config["logFile"])
                    input(color_text("\nBackup complete. Press Enter to continue...", fg=YELLOW))
                    show_backup_summary(result)
                    pause("  Press Enter to exit...")
                    do_exit()
                else:
                    clear_screen()
                    header("Backup", VERSION)
                    print(color_text(f"Invalid profile number: {idx}. Valid range: 1-{len(profiles)}", fg=RED))
                    input(color_text("\nPress Enter to return to menu...", fg=YELLOW))

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    config = load_backup_config()
    _s = config.get('successAudio', _DEFAULT_SOUND_SUCCESS)
    sound_success = _s if _s.startswith('http') else os.path.expanduser(_s)
    _f = config.get('failureAudio', _DEFAULT_SOUND_FAILURE)
    sound_failure = _f if _f.startswith('http') else os.path.expanduser(_f)
    ensure_log_file(config["logFile"])

    if len(sys.argv) == 1:
        interactive_menu(config)
    elif len(sys.argv) == 2:
        arg = sys.argv[1]
        if arg.lower() == "list":
            display_profiles(config["profiles"], show_header=True)
        elif arg.lower().startswith("info"):
            clear_screen()
            header("Backup", VERSION)
            print(color_text("Usage: python3 backup.py info <ProfileName|ID>", fg=YELLOW))
        else:
            matched = None
            for profile in config["profiles"]:
                if profile["profileId"].lower() == arg.lower() or profile["name"].lower() == arg.lower():
                    matched = profile
                    break
            if matched:
                run_backup(matched, config["logFile"])
            else:
                clear_screen()
                header("Backup", VERSION)
                print(color_text("Profile not found.", fg=RED))
    elif len(sys.argv) == 3 and sys.argv[1].lower() == "info":
        show_profile_info(config["profiles"], sys.argv[2], show_header=True)
    else:
        clear_screen()
        header("Backup", VERSION)
        print(color_text("Invalid arguments.", fg=RED))