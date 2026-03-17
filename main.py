#!/usr/bin/env python3
"""
Simple LinkedIn + Instagram blocker for macOS hosts file.

Commands:
- disable: block LinkedIn and Instagram immediately
- enable: unblock LinkedIn and Instagram immediately
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import sys
from pathlib import Path

HOSTS_PATH = Path("/etc/hosts")
BLOCK_START = "# BEGIN NO-LINKEDIN"
BLOCK_END = "# END NO-LINKEDIN"
BLOCKED_HOSTS = [
    "linkedin.com",
    "www.linkedin.com",
    "m.linkedin.com",
    "www.linkedin.cn",
    "www.linkedinbusiness.com",
    "static.licdn.com",
    "instagram.com",
    "www.instagram.com",
    "m.instagram.com",
    "l.instagram.com",
    "static.cdninstagram.com",
]


def build_block_section() -> str:
    lines = [BLOCK_START]
    for host in BLOCKED_HOSTS:
        lines.append(f"127.0.0.1 {host}")
        lines.append(f"::1 {host}")
    lines.append(BLOCK_END)
    return "\n".join(lines)


def strip_existing_block(content: str) -> str:
    start_idx = content.find(BLOCK_START)
    if start_idx == -1:
        return content

    end_idx = content.find(BLOCK_END, start_idx)
    if end_idx == -1:
        # If marker is corrupted, remove from start marker onward.
        return content[:start_idx].rstrip() + "\n"

    end_idx += len(BLOCK_END)
    before = content[:start_idx].rstrip()
    after = content[end_idx:].lstrip("\n")
    merged = "\n".join(part for part in [before, after] if part)
    return merged + ("\n" if merged else "")


def get_existing_block(content: str) -> str | None:
    start_idx = content.find(BLOCK_START)
    if start_idx == -1:
        return None

    end_idx = content.find(BLOCK_END, start_idx)
    if end_idx == -1:
        return None

    end_idx += len(BLOCK_END)
    return content[start_idx:end_idx]


def backup_hosts_file(path: Path) -> Path:
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = Path(f"{path}.bak.{ts}")
    shutil.copy2(path, backup_path)
    return backup_path


def read_hosts_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_hosts_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def is_blocked(content: str) -> bool:
    return BLOCK_START in content and BLOCK_END in content


def require_write_access(path: Path) -> None:
    if os.access(path, os.W_OK):
        return

    print(
        "No write access to /etc/hosts. Re-run with sudo, for example:\n"
        "  sudo python3 main.py disable\n"
        "  sudo python3 main.py enable",
        file=sys.stderr,
    )
    raise PermissionError("Missing write access to /etc/hosts")


def disable_linkedin(path: Path, dry_run: bool) -> None:
    content = read_hosts_file(path)
    block_section = build_block_section()
    existing_block = get_existing_block(content)

    if existing_block == block_section:
        print("LinkedIn and Instagram are already disabled.")
        return

    updated = strip_existing_block(content).rstrip("\n")
    if updated:
        updated = f"{updated}\n\n{block_section}\n"
    else:
        updated = f"{block_section}\n"

    if dry_run:
        print("Dry run: would disable LinkedIn and Instagram now.")
        return

    require_write_access(path)
    backup = backup_hosts_file(path)
    write_hosts_file(path, updated)
    print(f"LinkedIn and Instagram disabled. Backup created at: {backup}")


def enable_linkedin(path: Path, dry_run: bool) -> None:
    content = read_hosts_file(path)
    if not is_blocked(content):
        print("LinkedIn and Instagram are already enabled.")
        return

    updated = strip_existing_block(content)
    if dry_run:
        print("Dry run: would enable LinkedIn and Instagram now.")
        return

    require_write_access(path)
    backup = backup_hosts_file(path)
    write_hosts_file(path, updated)
    print(f"LinkedIn and Instagram enabled. Backup created at: {backup}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Enable/disable LinkedIn and Instagram instantly."
    )
    parser.add_argument(
        "command",
        choices=["disable", "enable"],
        help="disable blocks LinkedIn now, enable unblocks it",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without editing /etc/hosts",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.command == "disable":
            disable_linkedin(HOSTS_PATH, args.dry_run)
        else:
            enable_linkedin(HOSTS_PATH, args.dry_run)
    except FileNotFoundError:
        print(f"Could not find hosts file: {HOSTS_PATH}", file=sys.stderr)
        return 1
    except PermissionError:
        return 1
    except OSError as exc:
        print(f"Failed to update {HOSTS_PATH}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
