from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from validate_repository import (
    extract_markdown_destinations,
    resolve_local_target,
    target_exists,
    validate_repository,
)


class MarkdownExtractionTests(unittest.TestCase):
    def test_extracts_inline_and_reference_links(self) -> None:
        tick = chr(96)
        fence = tick * 3
        markdown = (
            "[inline](docs/spec.md)\n"
            "[reference][ref]\n"
            "[ref]: ../README.md\n"
            + tick + "[inline code](not-a-link.md)" + tick + "\n"
            + fence + "markdown\n[code fence](also-not-a-link.md)\n" + fence + "\n"
            + "https://example.com/a.md\n"
        )
        self.assertEqual(
            extract_markdown_destinations(markdown),
            ["docs/spec.md", "../README.md"],
        )

    def test_ignores_anchor_only_and_external_targets_when_resolving(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "README.md"
            source.write_text("# root", encoding="utf-8")
            self.assertIsNone(resolve_local_target(root, source, "#section"))
            self.assertIsNone(resolve_local_target(root, source, "https://example.com"))


class RepositoryValidationTests(unittest.TestCase):
    def test_valid_repository_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "docs").mkdir()
            (root / "docs" / "spec.md").write_text("# spec", encoding="utf-8")
            (root / "data.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
            (root / "README.md").write_text(
                "[spec](docs/spec.md)\n[data](data.json)\n", encoding="utf-8"
            )
            result = validate_repository(root)
            self.assertEqual(result.markdown_files, 2)
            self.assertEqual(result.relative_targets, 2)
            self.assertEqual(result.json_files, 1)
            self.assertEqual(result.missing_targets, [])
            self.assertEqual(result.invalid_json, [])

    def test_missing_target_and_invalid_json_fail(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("[missing](absent.md)", encoding="utf-8")
            (root / "broken.json").write_text('{"bad":', encoding="utf-8")
            result = validate_repository(root)
            self.assertEqual(len(result.missing_targets), 1)
            self.assertEqual(len(result.invalid_json), 1)

    def test_parent_path_escape_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            root.mkdir()
            (Path(temp) / "outside.md").write_text("# outside", encoding="utf-8")
            (root / "README.md").write_text("[escape](../outside.md)", encoding="utf-8")
            result = validate_repository(root)
            self.assertEqual(len(result.missing_targets), 1)
            self.assertIn("outside repository", result.missing_targets[0].resolved)

    def test_directory_link_requires_readme_or_index(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            docs = root / "docs"
            docs.mkdir()
            self.assertFalse(target_exists(docs))
            (docs / "index.md").write_text("# docs", encoding="utf-8")
            self.assertTrue(target_exists(docs))


if __name__ == "__main__":
    unittest.main()
