"""The reference vault is well formed: links and frontmatter."""
from __future__ import annotations

import re
import unittest

from tests.support import VAULT, files_under

# Every Markdown file in the vault needs frontmatter, folder READMEs included.
REQUIRED_KEYS = {"name", "description", "type", "importance"}
MARKDOWN_LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")
WIKI_LINK = re.compile(r"\[\[([^\]|#<]+)(?:\|[^\]]*)?\]\]")
CODE = re.compile(r"^(```|~~~)(?s:.*?)^\1|`[^`\n]*`", re.MULTILINE)


def markdown_files():
    """Yield (vault-relative name, path, text) for every Markdown file."""
    for path in files_under(VAULT):
        if path.suffix == ".md":
            yield (path.relative_to(VAULT).as_posix(), path,
                   path.read_text(encoding="utf-8"))


class VaultTest(unittest.TestCase):
    def test_links_point_to_existing_files(self):
        for name, path, text in markdown_files():
            prose = CODE.sub("", text)
            # Markdown links are relative to the file, wiki links to the vault.
            targets = [path.parent / link for link in MARKDOWN_LINK.findall(prose)
                       if ":" not in link and "{{" not in link]
            targets += [VAULT / f"{link}.md" for link in WIKI_LINK.findall(prose)]
            for target in targets:
                with self.subTest(file=name, target=target.name):
                    self.assertTrue(target.is_file())

    def test_every_markdown_file_has_frontmatter(self):
        for name, _, text in markdown_files():
            with self.subTest(file=name):
                self.assertTrue(text.startswith("---\n"), "no frontmatter")
                header = text[4:].split("\n---\n", 1)[0]
                keys = {line.split(":", 1)[0] for line in header.splitlines()}
                self.assertEqual(REQUIRED_KEYS - keys, set())


if __name__ == "__main__":
    unittest.main()
