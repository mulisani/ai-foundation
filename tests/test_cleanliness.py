"""Published files are English and free of private terms.

The private terms are never stored in the repository. They are read from the
file named in $AI_FOUNDATION_FORBIDDEN_TERMS, or from the git-ignored file
tests/forbidden_terms.local.txt: one term per line, '#' starts a comment line,
'=term' matches a whole word, anything else matches as a substring.
"""
from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

from tests.support import LOCAL_TERMS_FILE, ROOT, files_under

# Letters of the source language, given as code points to keep this file clean.
FOREIGN_LETTERS = re.compile(
    "[" + "".join(map(chr, (0xE4, 0xF6, 0xE5))) + "]", re.IGNORECASE)


def terms_file() -> Path | None:
    named = os.environ.get("AI_FOUNDATION_FORBIDDEN_TERMS")
    if named:
        return Path(named)
    return LOCAL_TERMS_FILE if LOCAL_TERMS_FILE.is_file() else None


def term_pattern(line: str) -> re.Pattern[str]:
    if line.startswith("="):
        return re.compile(rf"(?<!\w){re.escape(line[1:])}(?!\w)", re.IGNORECASE)
    return re.compile(re.escape(line), re.IGNORECASE)


def locations_matching(patterns: list[re.Pattern[str]]) -> list[str]:
    """Return where any pattern occurs, in a file path or in a line of a file."""
    found = []
    for path in files_under(ROOT):
        if path == LOCAL_TERMS_FILE:
            continue
        relative = path.relative_to(ROOT).as_posix()
        lines = path.read_text(encoding="utf-8").splitlines()
        for number, text in [(0, relative), *enumerate(lines, start=1)]:
            if any(pattern.search(text) for pattern in patterns):
                found.append(f"{relative}:{number}")
    return found


class CleanlinessTest(unittest.TestCase):
    def test_no_foreign_letters(self):
        self.assertEqual(locations_matching([FOREIGN_LETTERS]), [])

    def test_no_forbidden_terms(self):
        source = terms_file()
        if source is None:
            self.skipTest("no private term list")
        # A named but unreadable list must fail, not pass silently.
        lines = [line.strip() for line
                 in source.read_text(encoding="utf-8").splitlines()]
        patterns = [term_pattern(line) for line in lines
                    if line and not line.startswith("#")]
        self.assertTrue(patterns, "the term list is empty")
        # Only locations are reported: a test log must not repeat the terms.
        self.assertEqual(locations_matching(patterns), [])


if __name__ == "__main__":
    unittest.main()
