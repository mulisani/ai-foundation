#!/usr/bin/env python3
"""Append one audit entry to <vault>/audit/YYYY-MM-DD.yaml.

The timestamp is read from the system clock, the mandatory keys are enforced
and the file is only ever appended to. Needs a POSIX system (file locking).
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import json
import os
import re
import secrets
import sys
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

OPTIONAL_TEXT_FIELDS = ("method", "control", "notes", "rollback")
AGENT_NAME = re.compile(r"[A-Za-z0-9_-]+")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--vault", default=os.environ.get("VAULT_PATH"),
                        help="vault root (default: $VAULT_PATH)")
    parser.add_argument("--agent", required=True, help="role that did the write")
    parser.add_argument("--op", required=True, help="operation type, e.g. MEMORY_WRITE")
    parser.add_argument("--target", required=True, action="append",
                        help="file or directory written (repeatable)")
    parser.add_argument("--reason", required=True, help="why it was done")
    parser.add_argument("--evidence", required=True, help="command and result, or file read")
    for name in OPTIONAL_TEXT_FIELDS:
        parser.add_argument(f"--{name}")
    parser.add_argument("--importance", type=float, help="0.0 to 1.0")
    parser.add_argument("--timezone", default=os.environ.get("VAULT_TIMEZONE"),
                        help="IANA zone (default: $VAULT_TIMEZONE, else system local)")
    args = parser.parse_args(argv)

    if not args.vault:
        parser.error("give --vault or set VAULT_PATH")
    if not AGENT_NAME.fullmatch(args.agent):
        parser.error("--agent may contain only letters, digits, '_' and '-'")
    required = (args.op, args.reason, args.evidence, *args.target)
    if not all(value.strip() for value in required):
        parser.error("--op, --target, --reason and --evidence must not be empty")
    if args.importance is not None and not 0.0 <= args.importance <= 1.0:
        parser.error("--importance must be between 0.0 and 1.0")
    return args


def current_time(zone_name: str | None) -> dt.datetime:
    if not zone_name:
        return dt.datetime.now().astimezone()
    return dt.datetime.now(ZoneInfo(zone_name))


def quote(text: str) -> str:
    """A JSON string is also a valid YAML double-quoted scalar."""
    return json.dumps(text, ensure_ascii=False)


def format_entry(args: argparse.Namespace, now: dt.datetime) -> str:
    entry_id = "AUD-{}-{:%Y-%m-%d-%H%M%S}-{}".format(
        args.agent.upper(), now, secrets.token_hex(2))
    lines = [
        f"- id: {entry_id}",
        f"  ts: {quote(now.isoformat(timespec='seconds'))}",
        f"  agent: {args.agent}",
        f"  op: {quote(args.op)}",
        "  target:",
        *(f"    - {quote(target)}" for target in args.target),
        f"  reason: {quote(args.reason)}",
        f"  evidence: {quote(args.evidence)}",
    ]
    for name in OPTIONAL_TEXT_FIELDS:
        value = getattr(args, name)
        if value:
            lines.append(f"  {name}: {quote(value)}")
    if args.importance is not None:
        lines.append(f"  importance: {args.importance}")
    return "\n".join(lines) + "\n"


def is_standard_day_file(path: Path) -> bool:
    """A day file is a plain YAML list; anything else gets a companion file."""
    if not path.exists():
        return True
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip() and not line.startswith("#"):
            return line.startswith("- ")
    return True


def append_entry(path: Path, entry: str) -> None:
    """Append under an exclusive lock, so parallel writers cannot interleave."""
    descriptor = os.open(path, os.O_RDWR | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        size = os.fstat(descriptor).st_size
        if size and os.pread(descriptor, 1, size - 1) != b"\n":
            entry = "\n" + entry
        data = entry.encode("utf-8")
        while data:
            data = data[os.write(descriptor, data):]
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    vault = Path(args.vault).expanduser()
    if not vault.is_dir():
        print(f"error: vault is not a directory: {vault}", file=sys.stderr)
        return 2
    try:
        now = current_time(args.timezone)
        audit_dir = vault / "audit"
        audit_dir.mkdir(exist_ok=True)
        path = audit_dir / f"{now:%Y-%m-%d}.yaml"
        if not is_standard_day_file(path):
            path = audit_dir / f"{now:%Y-%m-%d}-{args.agent}.yaml"
        append_entry(path, format_entry(args, now))
    except ZoneInfoNotFoundError:
        print(f"error: unknown timezone: {args.timezone}", file=sys.stderr)
        return 2
    except (OSError, UnicodeError) as error:
        print(f"error: audit entry not written: {error}", file=sys.stderr)
        return 1
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
