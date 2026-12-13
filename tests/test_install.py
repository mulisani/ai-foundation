"""Simulate an installation from ai-foundation.md alone, as an agent would do it."""
from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from tests.support import ROOT, run_script

FOUNDATION = ROOT / "ai-foundation.md"
HEADING = "### FILE: "
PLACEHOLDERS = {
    "{{USER_NAME}}": "Test User",
    "{{ASSISTANT_NAME}}": "Test Assistant",
    "{{WORKING_LANGUAGE}}": "English",
    "{{TIMEZONE}}": "Asia/Kolkata",  # a fixed +05:30 offset, with no daylight saving
    "{{VAULT_PATH}}": "/tmp/test-vault",
}
REQUIRED_KEYS = ("id", "ts", "agent", "op", "target", "reason", "evidence")


def embedded_files(text: str) -> dict[str, str]:
    """Extract the files the way the setup protocol describes it.

    Layout: heading line, one empty line, an opening fence, the content and a
    closing line that is exactly the opening fence.
    """
    lines = text.splitlines(keepends=True)
    files: dict[str, str] = {}
    index = 0
    while index < len(lines):
        if not lines[index].startswith(HEADING):
            index += 1
            continue
        path = lines[index][len(HEADING):].strip()
        if lines[index + 1] != "\n":
            raise AssertionError(f"{path}: no empty line after the heading")
        fence = lines[index + 2].rstrip("\n")
        if not re.fullmatch(r"`{3,}", fence):
            raise AssertionError(f"{path}: no opening fence")
        start = index + 3
        end = start
        while lines[end].rstrip("\n") != fence:
            end += 1
        files[path] = "".join(lines[start:end])
        index = end + 1
    return files


def fill_placeholders(content: str) -> str:
    for placeholder, value in PLACEHOLDERS.items():
        content = content.replace(placeholder, value)
    return content


class InstallSimulationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        base = Path(cls.temporary.name)
        cls.vault, cls.tools = base / "vault", base / "vault-tools"
        files = embedded_files(FOUNDATION.read_text(encoding="utf-8"))
        for shown_path, content in files.items():
            if shown_path.startswith("extras/"):
                target = cls.tools / shown_path.removeprefix("extras/")
            else:
                target = cls.vault / shown_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(fill_placeholders(content), encoding="utf-8")
        cls.files = files

    def script(self, name: str, *args: str):
        return run_script(self.tools / "scripts" / name, *args)

    def test_both_trees_were_extracted(self):
        self.assertIn("rules/INDEX.md", self.files)
        self.assertIn("extras/scripts/audit_append.py", self.files)

    def test_no_placeholder_remains(self):
        for tree in (self.vault, self.tools):
            for path in tree.rglob("*"):
                if path.is_file():
                    with self.subTest(path=str(path)):
                        self.assertNotRegex(path.read_text(encoding="utf-8"), r"\{\{[A-Z_]+\}\}")

    def test_indexes_are_current_on_a_fresh_install(self):
        result = self.script("build_indexes.py", "--check", str(self.vault))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_vault_check_passes_without_template_flag(self):
        result = self.script("vault_check.py", str(self.vault))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_audit_entry_has_required_keys_and_offset(self):
        result = self.script(
            "audit_append.py", "--vault", str(self.vault), "--agent", "orchestrator",
            "--op", "TAKEOVER", "--target", "MEMORY.md", "--target", "/tmp/outside.md",
            "--reason", "install test", "--evidence", "unit test",
            "--timezone", PLACEHOLDERS["{{TIMEZONE}}"])
        self.assertEqual(result.returncode, 0, result.stderr)
        entry = Path(result.stdout.strip()).read_text(encoding="utf-8")
        self.assertTrue(entry.startswith("- id: AUD-ORCHESTRATOR-"))
        for key in REQUIRED_KEYS:
            self.assertRegex(entry, rf"(?m)^(- |  ){key}:")
        self.assertRegex(entry, r'(?m)^  ts: "\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+05:30"$')
        self.assertIn('    - "MEMORY.md"', entry)
        self.assertIn('    - "/tmp/outside.md"', entry)
        # The vault must stay clean after the first audit entry.
        check = self.script("vault_check.py", str(self.vault))
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)


if __name__ == "__main__":
    unittest.main()
