"""Smoke test of the extras scripts against a temporary copy of the vault."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.support import EXTRAS, VAULT, run_script

SCRIPTS = EXTRAS / "scripts"
SEARCH = EXTRAS / "search" / "vault_search.py"


class ExtrasTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.vault = Path(temporary.name) / "vault"
        shutil.copytree(VAULT, self.vault)

    def assert_runs(self, script: Path, *args: str) -> str:
        result = run_script(script, *args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_indexes_can_be_generated_and_checked(self):
        script = SCRIPTS / "build_indexes.py"
        self.assert_runs(script, str(self.vault))
        self.assert_runs(script, "--check", str(self.vault))
        self.assert_runs(SCRIPTS / "vault_check.py", "--template", str(self.vault))

    @unittest.skipUnless(os.name == "posix", "needs POSIX file locking")
    def test_audit_entries_are_appended(self):
        arguments = ("--vault", str(self.vault), "--agent", "orchestrator",
                     "--op", "MEMORY_WRITE", "--target", "semantic/example.md",
                     "--reason", "smoke test", "--evidence", "unit test")
        script = SCRIPTS / "audit_append.py"
        written = {self.assert_runs(script, *arguments).strip() for _ in range(2)}
        # Counted over all printed files, in case midnight passes between runs.
        entries = "".join(Path(path).read_text(encoding="utf-8") for path in written)
        self.assertEqual(entries.count("- id: "), 2)

    def test_keyword_search_finds_a_rule(self):
        output = self.assert_runs(SEARCH, "--vault", str(self.vault),
                                  "--no-embed", "audit")
        self.assertIn(".md:", output)

    def test_missing_vault_is_an_error(self):
        missing = str(self.vault / "missing")
        for script in ("build_indexes.py", "vault_check.py"):
            with self.subTest(script=script):
                result = run_script(SCRIPTS / script, missing)
                self.assertEqual(result.returncode, 2, result.stderr)

    def test_hook_settings_are_valid_json(self):
        settings = EXTRAS / "hooks" / "claude-code-settings.example.json"
        self.assertIn("hooks", json.loads(settings.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
