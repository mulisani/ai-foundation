#!/usr/bin/env python3
"""Check a vault: frontmatter, links, indexes, placeholders and lost history.

Read-only. Exit code 0 means clean, 1 means findings, 2 means it could not run.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from fnmatch import fnmatch
from pathlib import Path

from build_indexes import read_frontmatter, stale_indexes

REQUIRED_KEYS = ("name", "type", "importance", "decay_after")
APPEND_ONLY = ("audit/*.yaml", "working/inbox.md", "working/*-inbox.md",
               "working/*-outbox.md", "semantic/decisions.md")
FENCED_BLOCK = re.compile(r"^(`{3,}|~{3,}).*?^\1[`~]*[ \t]*$", re.MULTILINE | re.DOTALL)
INLINE_CODE = re.compile(r"`[^`\n]*`")
MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
WIKI_LINK = re.compile(r"\[\[([^\]|#]+)[^\]]*\]\]")
PLACEHOLDER = re.compile(r"\{\{[A-Z_]+\}\}")


def vault_files(vault: Path) -> list[Path]:
    return sorted(
        path for path in vault.rglob("*")
        if path.suffix in (".md", ".yaml") and path.is_file()
        and not any(part.startswith(".") for part in path.relative_to(vault).parts))


def check_frontmatter(relative: str, path: Path) -> list[str]:
    fields = read_frontmatter(path)
    if not fields:
        return [f"{relative}: missing or unterminated frontmatter"]
    findings = [f"{relative}: frontmatter lacks '{key}'"
                for key in REQUIRED_KEYS if key not in fields]
    # Template skeletons hold <angle bracket> values on purpose.
    value = fields.get("importance", "")
    if value and not value.startswith("<"):
        try:
            valid = 0.0 <= float(value) <= 1.0
        except ValueError:
            valid = False
        if not valid:
            findings.append(f"{relative}: importance must be a number from 0.0 to 1.0")
    return findings


def check_links(vault: Path, relative: str, path: Path, text: str) -> list[str]:
    prose = INLINE_CODE.sub("", FENCED_BLOCK.sub("", text))
    targets = [t.split("#")[0] for t in MARKDOWN_LINK.findall(prose) if ":" not in t]
    targets += [t.strip() for t in WIKI_LINK.findall(prose)]
    findings = []
    for target in targets:
        if not target or "<" in target or "{{" in target:
            continue
        candidates = [base / name for base in (path.parent, vault)
                      for name in (target, f"{target}.md")]
        if not any(candidate.exists() for candidate in candidates):
            findings.append(f"{relative}: broken link '{target}'")
    return findings


def git(vault: Path, *args: str) -> bytes | None:
    """Return the output of a git command, or None if it cannot run."""
    try:
        result = subprocess.run(["git", "-C", str(vault), *args],
                                capture_output=True, check=False)
    except OSError:
        return None
    return result.stdout if result.returncode == 0 else None


def check_history(vault: Path, allowed: list[str]) -> list[str]:
    """Compare append-only files with git HEAD: committed text must still be there."""
    listing = git(vault, "ls-tree", "-r", "-z", "--name-only", "HEAD")
    if listing is None:
        print("note: no git history (needs a git repository with a commit); "
              "append-only check skipped", file=sys.stderr)
        return []
    findings = []
    for relative in listing.decode("utf-8", errors="replace").split("\0"):
        if relative in allowed or not any(fnmatch(relative, p) for p in APPEND_ONLY):
            continue
        before = git(vault, "show", f"HEAD:./{relative}")
        path = vault / relative
        if before is None:
            findings.append(f"{relative}: cannot read the committed version")
        elif not path.exists():
            findings.append(f"{relative}: append-only file was removed")
        elif not path.read_bytes().startswith(before):
            findings.append(f"{relative}: append-only file lost or rewrote committed text")
    return findings


def run_checks(vault: Path, template: bool, allow_shrink: list[str]) -> list[str]:
    findings = []
    for path in vault_files(vault):
        relative = path.relative_to(vault).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix == ".md":
            findings += check_frontmatter(relative, path)
            findings += check_links(vault, relative, path, text)
        if not template and PLACEHOLDER.search(text):
            found = ", ".join(sorted(set(PLACEHOLDER.findall(text))))
            findings.append(f"{relative}: unreplaced placeholder {found}")
    findings += [f"{path.relative_to(vault).as_posix()}: index is out of date"
                 for path in stale_indexes(vault)]
    return findings + check_history(vault, allow_shrink)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("vault", nargs="?", default=os.environ.get("VAULT_PATH"),
                        help="vault root (default: $VAULT_PATH)")
    parser.add_argument("--template", action="store_true",
                        help="allow unreplaced placeholders (an uninstalled template)")
    parser.add_argument("--allow-shrink", action="append", default=[], metavar="PATH",
                        help="append-only file that was rotated on purpose (repeatable)")
    args = parser.parse_args(argv)
    if not args.vault:
        parser.error("give the vault path or set VAULT_PATH")
    vault = Path(args.vault).expanduser()
    if not (vault / "rules" / "INDEX.md").is_file():
        print(f"error: not a vault (no rules/INDEX.md): {vault}", file=sys.stderr)
        return 2

    try:
        findings = run_checks(vault, args.template, args.allow_shrink)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    print(f"{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
