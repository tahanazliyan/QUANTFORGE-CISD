from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from validate_repository import (
    extract_anchor_ids,
    extract_html_destinations,
    extract_markdown_destinations,
    github_heading_slug,
    resolve_local_target,
    target_exists,
    validate_repository,
)


class MarkdownExtractionTests(unittest.TestCase):
    def test_detects_bare_http_autolinks_without_duplicate_markdown_or_html_links(self) -> None:
        markdown = (
            "Plain URL https://example.org/plain.\n"
            "[linked](https://example.org/linked)\n"
            '<a href="https://example.org/html">html</a>\n'
        )
        destinations = extract_markdown_destinations(markdown)
        self.assertIn("https://example.org/plain", destinations)
        self.assertIn("https://example.org/linked", destinations)
        self.assertEqual(destinations.count("https://example.org/linked"), 1)
        self.assertNotIn("https://example.org/html", destinations)

    def test_bare_http_autolinks_inside_inline_and_fenced_code_are_ignored(self) -> None:
        fence = chr(96) * 3
        tick = chr(96)
        markdown = (
            "Visible https://example.org/visible.\n"
            + tick + "https://example.org/inline" + tick + "\n"
            + fence + "text\nhttps://example.org/fenced\n" + fence + "\n"
        )
        urls = [
            item for item in extract_markdown_destinations(markdown)
            if item.startswith("https://")
        ]
        self.assertEqual(urls, ["https://example.org/visible"])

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
            ["docs/spec.md", "../README.md", "https://example.com/a.md"],
        )

    def test_does_not_treat_cpp_lambda_template_as_empty_label_markdown_link(self) -> None:
        source = "auto countArray = [](QSpan<const USHORT> groups) {"
        self.assertEqual(extract_markdown_destinations(source), [])

    def test_ignores_anchor_only_and_external_targets_when_resolving(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "README.md"
            source.write_text("# root", encoding="utf-8")
            self.assertEqual(resolve_local_target(root, source, "#section"), source.resolve())
            self.assertIsNone(resolve_local_target(root, source, "https://example.com"))



class HtmlAndAnchorTests(unittest.TestCase):
    def test_extracts_raw_html_href_and_src(self) -> None:
        destinations, anchor_ids = extract_html_destinations(
            '<a href="docs/spec.md#scope" id="top">scope</a>\n'
            '<img src="../assets/diagram.svg" />'
        )
        self.assertEqual(destinations, ["docs/spec.md#scope", "../assets/diagram.svg"])
        self.assertIn("top", anchor_ids)

    def test_ignores_html_and_markdown_links_inside_fences(self) -> None:
        fence = chr(96) * 3
        markdown = (
            fence + "html\n<a href='missing.html'>x</a>\n" + fence + "\n"
            "[valid](README.md)\n"
        )
        self.assertEqual(extract_markdown_destinations(markdown), ["README.md"])
        self.assertEqual(extract_html_destinations(markdown)[0], [])

    def test_heading_slug_keeps_unicode_and_normalizes_punctuation(self) -> None:
        self.assertEqual(
            github_heading_slug("3. قواعد و قراردادها (CISD)"),
            "3-قواعد-و-قراردادها-cisd",
        )

    def test_headings_inside_fenced_code_are_not_anchors(self) -> None:
        fence = chr(96) * 3
        markdown = (
            "# Visible\n" + fence + "markdown\n"
            "# Hidden heading\n" + fence + "\n"
        )
        anchors = extract_anchor_ids(markdown)
        self.assertIn("visible", anchors)
        self.assertNotIn("hidden-heading", anchors)

    def test_heading_slugs_include_duplicate_suffix_and_explicit_ids(self) -> None:
        anchors = extract_anchor_ids(
            "# Overview\n## Overview\n## Custom title {#stable-id}\n"
            '<div id="html-anchor"></div>\n'
        )
        self.assertIn("overview", anchors)
        self.assertIn("overview-1", anchors)
        self.assertIn("stable-id", anchors)
        self.assertIn("html-anchor", anchors)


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

    def test_valid_repository_passes_with_markdown_and_html_links(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            docs = root / "docs"
            docs.mkdir()
            (docs / "spec.md").write_text("# Scope\n", encoding="utf-8")
            (root / "data.json").write_text(json.dumps({"ok": True}), encoding="utf-8")
            (root / "README.md").write_text(
                "[spec](docs/spec.md#scope)\n"
                '<a href="docs/spec.md#scope">scope</a>\n'
                '<img src="data.json" />\n'
                "[outside](https://example.com/reference)\n"
                "Bare URL https://example.org/bare.\n"
                '<a href="https://example.net/html">external</a>\n',
                encoding="utf-8",
            )
            result = validate_repository(root)
            self.assertEqual(result.markdown_files, 2)
            self.assertEqual(result.relative_targets, 3)
            self.assertEqual(result.html_targets, 3)
            self.assertEqual(result.external_targets, 3)
            self.assertEqual(result.json_files, 1)
            self.assertEqual(result.missing_targets, [])
            self.assertEqual(result.invalid_anchors, [])
            self.assertEqual(result.invalid_json, [])

    def test_bad_heading_fragment_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "docs").mkdir()
            (root / "docs" / "spec.md").write_text("# Actual heading\n", encoding="utf-8")
            (root / "README.md").write_text("[bad](docs/spec.md#missing-heading)\n", encoding="utf-8")
            result = validate_repository(root)
            self.assertEqual(len(result.invalid_anchors), 1)
            self.assertIn("anchor not found", result.invalid_anchors[0].reason)

    def test_bad_raw_html_fragment_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text('<a href="#missing-id">broken</a>\n', encoding="utf-8")
            result = validate_repository(root)
            self.assertEqual(len(result.invalid_anchors), 1)

    def test_missing_target_and_invalid_json_fail(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("[missing](absent.md)", encoding="utf-8")
            (root / "broken.json").write_text('{"bad":', encoding="utf-8")
            result = validate_repository(root)
            self.assertEqual(len(result.missing_targets), 1)
            self.assertEqual(len(result.invalid_json), 1)

    def test_missing_raw_html_target_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text(
                '<img src="missing.svg" />\n', encoding="utf-8"
            )
            result = validate_repository(root)
            self.assertEqual(len(result.missing_targets), 1)
            self.assertEqual(result.missing_targets[0].reason, "target does not exist")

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
