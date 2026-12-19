from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from inventory_external_urls import (
    collect_external_url_inventory,
    normalize_resource_url,
)


class ExternalUrlInventoryTests(unittest.TestCase):
    def test_normalizes_scheme_host_and_removes_fragment(self) -> None:
        self.assertEqual(
            normalize_resource_url("HTTPS://Example.ORG/Docs#section"),
            "https://example.org/Docs",
        )
        self.assertIsNone(normalize_resource_url("mailto:test@example.org"))

    def test_deduplicates_resources_and_records_source_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            docs = root / "docs"
            docs.mkdir()
            (root / "README.md").write_text(
                "[one](https://Example.org/docs#one)\n"
                "[two](https://example.org/docs#two)\n"
                "Bare https://example.org/other?mode=1#top\n"
                '<a href="https://EXAMPLE.org/docs#html">HTML</a>\n'
                "`https://example.org/inline-code`\n"
                "```text\nhttps://example.org/fenced\n```\n",
                encoding="utf-8",
            )
            (docs / "reference.md").write_text(
                "https://example.org/docs#two\n"
                "![diagram](https://cdn.example.org/diagram.svg)\n",
                encoding="utf-8",
            )
            ignored = root / ".git"
            ignored.mkdir()
            (ignored / "README.md").write_text(
                "https://ignored.example.org/secret\n",
                encoding="utf-8",
            )

            total, inventory = collect_external_url_inventory(root)

            self.assertEqual(total, 6)
            self.assertEqual(
                set(inventory),
                {
                    "https://example.org/docs",
                    "https://example.org/other?mode=1",
                    "https://cdn.example.org/diagram.svg",
                },
            )
            docs_entry = inventory["https://example.org/docs"]
            self.assertEqual(docs_entry["occurrences"], 4)
            self.assertEqual(
                docs_entry["source_files"],
                {"README.md", "docs/reference.md"},
            )


if __name__ == "__main__":
    unittest.main()
