"""ai-foundation.md is up to date and embeds every source file."""
from __future__ import annotations

import re
import unittest

from tests.support import EXTRAS, ROOT, VAULT, files_under, run_script

OUTPUT = ROOT / "ai-foundation.md"
EMBEDDED_FILE = re.compile(
    r"^### FILE: (?P<path>.+)\n\n(?P<fence>`{3,})\n(?P<content>(?s:.*?))^(?P=fence)\n",
    re.MULTILINE)


class BuildTest(unittest.TestCase):
    def test_output_is_up_to_date(self):
        result = run_script(ROOT / "tools" / "build_foundation.py", "--check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_every_source_file_is_embedded_once_and_unchanged(self):
        expected = {path.relative_to(VAULT).as_posix(): path
                    for path in files_under(VAULT)}
        expected |= {path.relative_to(ROOT).as_posix(): path
                     for path in files_under(EXTRAS)}
        embedded = [(match["path"], match["content"]) for match
                    in EMBEDDED_FILE.finditer(OUTPUT.read_text(encoding="utf-8"))]

        self.assertEqual(sorted(path for path, _ in embedded), sorted(expected))
        for path, content in embedded:
            with self.subTest(path=path):
                self.assertEqual(content, expected[path].read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
