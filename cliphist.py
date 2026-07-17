#!/usr/bin/env python3
"""cliphist — Clipboard history tracker for macOS. Zero dependencies, pure Python stdlib."""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time

HIST_DIR = os.path.expanduser("~/.cliphist")
HIST_FILE = os.path.join(HIST_DIR, "history.jsonl")

running = True


def _ensure_dir():
    os.makedirs(HIST_DIR, exist_ok=True)


def _get_clipboard():
    """Get current clipboard content via pbpaste."""
    try:
        result = subprocess.run(["pbpaste"], capture_output=True, text=True,
                                timeout=2)
        if result.returncode == 0:
            return result.stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    return None


def cmd_watch(args):
    """Monitor clipboard for changes, store history."""
    global running

    def handle_signal(signum, frame):
        global running
        running = False
        print("\nStopping clipboard watch...")

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    _ensure_dir()
    last = _get_clipboard()

    print(f"Watching clipboard (max {args.max} entries). Press Ctrl+C to stop.")

    while running:
        current = _get_clipboard()
        if current is not None and current != last and current.strip():
            last = current
            timestamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime())
            entry = {"timestamp": timestamp, "text": current}

            with open(HIST_FILE, "a") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

            # Truncate if needed
            _truncate(args.max)
            print(f"[{timestamp}] {current[:80]}{'...' if len(current) > 80 else ''}")

        time.sleep(0.5)


def _read_history():
    """Read all history entries from newest to oldest."""
    _ensure_dir()
    entries = []
    if os.path.exists(HIST_FILE):
        with open(HIST_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
    entries.reverse()
    return entries


def _truncate(max_entries):
    """Keep only the last max_entries in history."""
    _ensure_dir()
    if not os.path.exists(HIST_FILE):
        return
    with open(HIST_FILE, "r") as f:
        lines = f.readlines()
    if len(lines) > max_entries:
        with open(HIST_FILE, "w") as f:
            f.writelines(lines[-max_entries:])


def cmd_list(args):
    """Show recent clipboard entries."""
    entries = _read_history()
    limit = min(args.limit, len(entries))
    entries = entries[:limit]

    if args.format == "json":
        print(json.dumps(entries, indent=2, ensure_ascii=False))
    else:
        if not entries:
            print("No clipboard history.")
            return
        for i, entry in enumerate(entries):
            idx = limit - 1 - i
            text_preview = entry["text"][:100]
            if len(entry["text"]) > 100:
                text_preview += "..."
            print(f"[{idx}] {entry['timestamp']} | {text_preview}")


def cmd_search(args):
    """Search clipboard history."""
    entries = _read_history()
    query = args.query.lower()
    matches = []
    for i, entry in enumerate(entries):
        if query in entry["text"].lower():
            matches.append({"index": len(entries) - 1 - i, **entry})

    if args.format == "json":
        print(json.dumps(matches, indent=2, ensure_ascii=False))
    else:
        if not matches:
            print(f"No matches for '{args.query}'.")
            return
        for m in matches:
            text_preview = m["text"][:100]
            if len(m["text"]) > 100:
                text_preview += "..."
            # Highlight match
            print(f"[{m['index']}] {m['timestamp']} | {text_preview}")


def cmd_clear(args):
    """Wipe clipboard history."""
    _ensure_dir()
    if os.path.exists(HIST_FILE):
        os.remove(HIST_FILE)
    if args.format == "json":
        print(json.dumps({"cleared": True}))
    else:
        print("Clipboard history cleared.")


def cmd_get(args):
    """Print the Nth most recent clipboard entry."""
    entries = _read_history()
    idx = args.index
    if idx < 0 or idx >= len(entries):
        print(f"Error: index {idx} out of range (0-{len(entries) - 1}).",
              file=sys.stderr)
        sys.exit(1)

    entry = entries[len(entries) - 1 - idx]

    if args.format == "json":
        print(json.dumps(entry, indent=2, ensure_ascii=False))
    else:
        print(entry["text"])


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=["text", "json"], default="text",
                        help="Output format (default: text)")

    p = argparse.ArgumentParser(
        description="cliphist — Clipboard history tracker for macOS. Zero deps."
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_watch = sub.add_parser("watch", parents=[common],
                              help="Monitor clipboard for changes")
    sp_watch.add_argument("--max", type=int, default=100,
                          help="Maximum history entries (default: 100)")

    sp_list = sub.add_parser("list", parents=[common],
                             help="Show recent clipboard entries")
    sp_list.add_argument("--limit", type=int, default=20,
                         help="Number of entries to show (default: 20)")

    sp_search = sub.add_parser("search", parents=[common],
                               help="Search clipboard history")
    sp_search.add_argument("query", help="Search query (case-insensitive)")

    sp_clear = sub.add_parser("clear", parents=[common],
                              help="Wipe clipboard history")

    sp_get = sub.add_parser("get", parents=[common],
                            help="Print the Nth most recent entry")
    sp_get.add_argument("index", type=int, help="Index of entry (0 = most recent)")

    args = p.parse_args()

    if args.cmd == "watch":
        cmd_watch(args)
    elif args.cmd == "list":
        cmd_list(args)
    elif args.cmd == "search":
        cmd_search(args)
    elif args.cmd == "clear":
        cmd_clear(args)
    elif args.cmd == "get":
        cmd_get(args)


if __name__ == "__main__":
    main()
