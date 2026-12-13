"""Paths and file listings shared by the tests."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VAULT = ROOT / "vault"
EXTRAS = ROOT / "extras"
LOCAL_TERMS_FILE = ROOT / "tests" / "forbidden_terms.local.txt"
# ".git" is a directory in a clone and a file in a git worktree.
SKIPPED_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache"}


def files_under(directory: Path) -> list[Path]:
    """Every file below a directory, without version control data and caches."""
    return sorted(
        path for path in directory.rglob("*")
        if path.is_file()
        and not SKIPPED_PARTS.intersection(path.relative_to(directory).parts))


def run_script(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run a Python script without writing caches into the source tree."""
    return subprocess.run([sys.executable, "-B", str(script), *args],
                          capture_output=True, text=True, check=False)
