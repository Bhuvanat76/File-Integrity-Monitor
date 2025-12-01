#!/usr/bin/env python3
"""
monitor.py
File Integrity Monitor (argparse-enabled)
Usage examples:
  python3 monitor.py -p example_files
  python3 monitor.py -p example_files,/tmp/file.txt -a sha512 -i 2
  python3 monitor.py -p example_files --export-snapshot baseline.txt
"""

import argparse
import hashlib
import os
import time
from datetime import datetime

# -------- Configuration (change if needed) --------
HISTORY_FILE = "hashes_history.txt"  # where changes are logged
POLL_INTERVAL = 1                     # default seconds between checks

# -------- Helper Functions --------
def compute_hash(file_path, algo="sha256"):
    """
    Compute hash of a given file using hashlib.
    Uses chunked reads to be memory-friendly.
    """
    h = hashlib.new(algo)
    with open(file_path, "rb") as fh:
        while True:
            chunk = fh.read(8192)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def get_files_from_paths(paths):
    """
    Given a list of paths (files or directories), return a sorted list of file paths.
    Sorting keeps results deterministic between runs.
    """
    result = []
    for p in paths:
        if os.path.isfile(p):
            result.append(os.path.abspath(p))
        elif os.path.isdir(p):
            for root, _, files in os.walk(p):
                for name in files:
                    result.append(os.path.abspath(os.path.join(root, name)))
        else:
            print(f"[Warning] Path not found or invalid: {p}")
    return sorted(result)

def log_change(file_path, old_hash, new_hash, history_file="hashes_history.txt"):
    """
    Append a timestamped change entry to HISTORY_FILE.
    """
    entry = f"{datetime.now().isoformat()} | {file_path} | {old_hash} -> {new_hash}\n"
    with open(history_file, "a") as hf:
        hf.write(entry)

# -------- CLI ----------
def parse_args():
    parser = argparse.ArgumentParser(description="File Integrity Monitor")
    parser.add_argument(
        "-p", "--paths", required=True,
        help="Comma-separated file/folder paths to monitor (e.g. example_files,/tmp/file.txt)"
    )
    parser.add_argument(
        "-a", "--algo", default="sha256",
        choices=["sha256", "sha1", "md5", "sha512"],
        help="Hash algorithm (default: sha256)"
    )
    parser.add_argument(
        "-i", "--interval", type=float, default=POLL_INTERVAL,
        help=f"Polling interval in seconds (default: {POLL_INTERVAL})"
    )
    parser.add_argument(
        "-H", "--history-file", default=HISTORY_FILE,
        help=f"History log file (default: {HISTORY_FILE})"
    )
    parser.add_argument(
        "--export-snapshot", nargs='?', const="current_hashes.txt",
        help="Export current hashes to a file (optional filename) and exit"
    )
    return parser.parse_args()

# -------- Main Program --------
def main():
    args = parse_args()

    # parse CLI args
    paths = [p.strip() for p in args.paths.split(",") if p.strip()]
    algo = args.algo
    poll_interval = args.interval
    history_file = args.history_file

    # build initial file list and compute hashes
    files = get_files_from_paths(paths)
    if not files:
        print("No files found to monitor. Exiting.")
        return

    file_hashes = {}
    for f in files:
        try:
            file_hashes[f] = compute_hash(f, algo)
        except Exception as e:
            print(f"[Error] Could not hash {f}: {e}")

    # If requested, export snapshot and exit (baseline)
    if args.export_snapshot is not None:
        snapshot_name = args.export_snapshot or "current_hashes.txt"
        with open(snapshot_name, "w") as out:
            for f, h in file_hashes.items():
                out.write(f"{h}  {f}\n")
        print(f"Exported current hashes to {snapshot_name}. Exiting.")
        return

    # Print initial hashes
    print("\nInitial hashes:")
    for f, h in file_hashes.items():
        print(f"{f}: {h}")

    # Monitoring loop
    print("\nMonitoring for changes (press Ctrl+C to stop)...")
    try:
        while True:
            time.sleep(poll_interval)
            current_files = get_files_from_paths(paths)

            # handle deleted files
            for f in list(file_hashes.keys()):
                if f not in current_files:
                    print(f"\n[DELETED] {f}")
                    log_change(f, file_hashes[f], "<deleted>", history_file)
                    del file_hashes[f]

            # handle new or changed files
            for f in current_files:
                if f not in file_hashes:
                    # new file discovered
                    try:
                        new_h = compute_hash(f, algo)
                        file_hashes[f] = new_h
                        print(f"\n[NEW FILE] {f}")
                        print(f"Hash: {new_h}")
                        log_change(f, "<new>", new_h, history_file)
                    except Exception as e:
                        print(f"[Error] Could not hash new file {f}: {e}")
                    continue

                # existing file: check hash
                try:
                    new_h = compute_hash(f, algo)
                except Exception as e:
                    print(f"[Error] Could not hash {f}: {e}")
                    continue
                old_h = file_hashes[f]
                if new_h != old_h:
                    print(f"\n[CHANGED] {f}")
                    print(f"Old: {old_h}")
                    print(f"New: {new_h}")
                    log_change(f, old_h, new_h, history_file)
                    file_hashes[f] = new_h

    except KeyboardInterrupt:
        print("\nStopping monitor. Changes are logged in", history_file)

if __name__ == "__main__":
    main()

