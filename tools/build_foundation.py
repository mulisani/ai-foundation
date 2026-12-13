#!/usr/bin/env python3
"""Assemble ai-foundation.md from the header, the vault and the extras.

Run without arguments to write the file, or with --check to verify that it is
up to date (exit code 1 if it is not, 2 if it cannot be built).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ROOT / "tools" / "foundation_header.md"
OUTPUT = ROOT / "ai-foundation.md"
FILE_MARKER = "### FILE: "
FOOTER = "END OF FOUNDATION\n"

VAULT_INTRO = """\
## Vault files

Paths are relative to the vault root.
"""
EXTRAS_INTRO = """\
## Optional extras

Install **nothing** from this section unless the user chose it in the interview.
Paths are relative to the template repository.
"""


class BuildError(Exception):
    """A source file cannot be embedded unambiguously."""


def source_files(directory: Path) -> list[Path]:
    """List the files to embed, in a stable order, without Python caches."""
    files = [path for path in directory.rglob("*")
             if path.is_file() and "__pycache__" not in path.parts]
    return sorted(files, key=lambda path: path.relative_to(directory).as_posix())


def fence_for(content: str) -> str:
    """Return a backtick fence longer than any backtick run in the content."""
    longest = max(map(len, re.findall(r"`+", content)), default=0)
    return "`" * max(3, longest + 1)


def embed(path: Path, shown_path: str) -> str:
    content = path.read_text(encoding="utf-8")
    # The marker must occur once per file, so that agents can count the files.
    if FILE_MARKER in content:
        raise BuildError(f"{path}: contains the reserved text '{FILE_MARKER}'")
    if not content.endswith("\n"):
        raise BuildError(f"{path}: must end with a newline")
    fence = fence_for(content)
    return f"{FILE_MARKER}{shown_path}\n\n{fence}\n{content}{fence}\n"


def build() -> str:
    """Return the complete text of ai-foundation.md."""
    vault = ROOT / "vault"
    extras = ROOT / "extras"
    parts = [HEADER.read_text(encoding="utf-8"), VAULT_INTRO]
    parts += [embed(path, path.relative_to(vault).as_posix())
              for path in source_files(vault)]
    parts.append(EXTRAS_INTRO)
    parts += [embed(path, path.relative_to(ROOT).as_posix())
              for path in source_files(extras)]
    parts.append(FOOTER)
    return "\n".join(parts)


def is_up_to_date(text: str) -> bool:
    return OUTPUT.is_file() and OUTPUT.read_bytes() == text.encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="do not write; fail if ai-foundation.md is stale")
    arguments = parser.parse_args()

    try:
        text = build()
    except (BuildError, OSError, UnicodeDecodeError) as error:
        print(f"cannot build: {error}", file=sys.stderr)
        return 2

    if not arguments.check:
        OUTPUT.write_bytes(text.encode("utf-8"))
        print(f"wrote {OUTPUT.name}")
        return 0
    if is_up_to_date(text):
        print(f"{OUTPUT.name} is up to date")
        return 0
    print(f"{OUTPUT.name} is stale: run python3 tools/build_foundation.py",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
