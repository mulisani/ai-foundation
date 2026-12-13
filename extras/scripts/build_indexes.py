#!/usr/bin/env python3
"""Generate MEMORY.md and topics/index.md from the frontmatter of memory files.

Only the text between the two marker comments is generated; everything outside
them is kept. A file without markers gets the generated block appended.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

START = "<!-- generated:start -->"
END = "<!-- generated:end -->"
MEMORY_DIRS = ("semantic", "episodic", "procedural")
CORE_RULES = ("rules/INDEX.md", "rules/08-lessons.md")
MAX_EPISODES = 10
SECTION_ORDER = ("User profile", "Projects", "Facts", "Procedures",
                 "Behavior rules", "Agents", "Episodes")


def read_frontmatter(path: Path) -> dict[str, str]:
    """Read the flat `key: value` lines between the two leading `---` fences."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        key, separator, value = line.partition(":")
        if separator and not key.startswith((" ", "#")):
            fields[key.strip()] = value.split(" #")[0].strip().strip("\"'")
    return {}


def topics_of(fields: dict[str, str]) -> list[str]:
    raw = fields.get("topics", "").strip("[]")
    return [topic.strip().strip("\"'").lower() for topic in raw.split(",") if topic.strip()]


def section_of(relative: str, fields: dict[str, str]) -> str | None:
    """Return the MEMORY.md section of a file, or None if it is not listed."""
    parts = relative.split("/")
    if relative in CORE_RULES:
        return "Behavior rules"
    if parts[0] == "agents":
        return "Agents" if len(parts) == 3 and parts[2] == "agent.md" else None
    if parts[0] not in MEMORY_DIRS:
        return None
    # Folder READMEs outside semantic/ describe the folder; they are not memory.
    if parts[0] != "semantic" and parts[-1] == "README.md":
        return None
    if fields.get("type") == "user":
        return "User profile"
    if relative.startswith("semantic/projects/"):
        return "Projects"
    return {"semantic": "Facts", "episodic": "Episodes", "procedural": "Procedures"}[parts[0]]


def wiki_link(relative: str, fields: dict[str, str]) -> str:
    name = fields.get("name") or Path(relative).stem
    return f"[[{relative.removesuffix('.md')}|{name}]]"


def collect(vault: Path) -> list[tuple[str, str, dict[str, str]]]:
    """Return (section, relative path, frontmatter) for every listed file."""
    found = []
    for path in sorted(vault.rglob("*.md")):
        relative = path.relative_to(vault).as_posix()
        if any(part.startswith(".") for part in relative.split("/")):
            continue
        if relative.split("/")[0] not in (*MEMORY_DIRS, "agents", "rules"):
            continue
        fields = read_frontmatter(path)
        section = section_of(relative, fields)
        if section:
            found.append((section, relative, fields))
    return found


def memory_block(files: list[tuple[str, str, dict[str, str]]]) -> str:
    blocks = []
    for section in SECTION_ORDER:
        members = [(rel, fields) for name, rel, fields in files if name == section]
        if section == "Episodes":
            members.sort(key=lambda item: (item[1].get("created", ""), item[0]), reverse=True)
            members = members[:MAX_EPISODES]
        if not members:
            continue
        lines = [f"## {section}", ""]
        for relative, fields in members:
            hook = fields.get("description")
            lines.append(f"- {wiki_link(relative, fields)}" + (f" - {hook}" if hook else ""))
        blocks.append("\n".join(lines))
    blocks.append("## Topics\n\n- [[topics/index|Topic index]] - the same memory by topic")
    return "\n\n".join(blocks)


def topics_block(files: list[tuple[str, str, dict[str, str]]]) -> str:
    """List saved memory by topic; installed rules and roles are not listed."""
    by_topic: dict[str, list[str]] = {}
    for _, relative, fields in files:
        if relative.split("/")[0] not in MEMORY_DIRS:
            continue
        for topic in sorted(set(topics_of(fields))):
            by_topic.setdefault(topic, []).append(f"- {wiki_link(relative, fields)}")
    return "\n\n".join(
        f"## {topic}\n\n" + "\n".join(links) for topic, links in sorted(by_topic.items()))


def with_block(existing: str, body: str) -> str:
    """Put the generated body between the markers, keeping all other text."""
    block = f"{START}\n{body}\n{END}"
    start, end = existing.find(START), existing.find(END)
    if start == -1 and end == -1:
        return f"{existing.rstrip()}\n\n{block}\n" if existing.strip() else f"{block}\n"
    if start == -1 or end < start:
        raise ValueError("generation markers are damaged; fix them by hand")
    return existing[:start] + block + existing[end + len(END):]


def stale_indexes(vault: Path) -> dict[Path, str]:
    """Return the new content of every index that is out of date."""
    files = collect(vault)
    wanted = {
        vault / "MEMORY.md": memory_block(files),
        vault / "topics" / "index.md": topics_block(files),
    }
    stale = {}
    for path, body in wanted.items():
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        updated = with_block(existing, body)
        if updated != existing:
            stale[path] = updated
    return stale


def write_atomically(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("vault", nargs="?", default=os.environ.get("VAULT_PATH"),
                        help="vault root (default: $VAULT_PATH)")
    parser.add_argument("--check", action="store_true",
                        help="write nothing; exit 1 if an index is out of date")
    args = parser.parse_args(argv)
    if not args.vault:
        parser.error("give the vault path or set VAULT_PATH")
    vault = Path(args.vault).expanduser()
    if not (vault / "rules" / "INDEX.md").is_file():
        print(f"error: not a vault (no rules/INDEX.md): {vault}", file=sys.stderr)
        return 2

    try:
        stale = stale_indexes(vault)
        for path, content in stale.items():
            name = path.relative_to(vault).as_posix()
            if args.check:
                print(f"out of date: {name}")
            else:
                write_atomically(path, content)
                print(f"updated: {name}")
    except (OSError, UnicodeError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 1 if args.check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
