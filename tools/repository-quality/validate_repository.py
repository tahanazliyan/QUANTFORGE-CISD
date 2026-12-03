#!/usr/bin/env python3
"""Validate local Markdown/HTML references, local anchors and JSON syntax.

This standard-library validator does not fetch external URLs or validate JSON
Schema semantics, application behavior, or trading strategy behavior.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

FENCE_START = re.compile(r"^\s{0,3}(\x60{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!\x60)\x60+[^\x60\n]*?\x60+(?!\x60)")
INLINE_LINK = re.compile(
    r"!?\[[^\]]*\]\(\s*(?:<([^>\n]+)>|((?:\\.|[^\s)])+))"
)
REFERENCE_LINK = re.compile(
    r"^[ \t]{0,3}\[[^\]]+\]:[ \t]*(?:<([^>\n]+)>|([^\s]+))",
    re.MULTILINE,
)
BARE_HTTP_URL = re.compile(r"(?<![A-Za-z0-9_])https?://[^\s<>]+", re.IGNORECASE)
HTML_ATTRIBUTE = re.compile(
    r"""\b(?:href|src)\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+)""",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class LinkIssue:
    source: str
    destination: str
    resolved: str
    reason: str = "missing target"


@dataclass
class ValidationResult:
    markdown_files: int = 0
    relative_targets: int = 0
    external_targets: int = 0
    html_targets: int = 0
    missing_targets: list[LinkIssue] = field(default_factory=list)
    invalid_anchors: list[LinkIssue] = field(default_factory=list)
    json_files: int = 0
    invalid_json: list[tuple[str, str]] = field(default_factory=list)


class AttributeParser(HTMLParser):
    """Extract href/src and id/name attributes from raw HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.destinations: list[str] = []
        self.anchor_ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._consume_attrs(attrs)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._consume_attrs(attrs)

    def _consume_attrs(self, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if value is None:
                continue
            key = key.lower()
            if key in {"href", "src"}:
                self.destinations.append(value.strip())
            elif key in {"id", "name"} and value.strip():
                self.anchor_ids.add(value.strip())


def strip_code_regions(markdown: str) -> str:
    """Remove fenced and inline code before extracting Markdown links."""
    kept: list[str] = []
    fence_char: str | None = None
    fence_length = 0

    for line in markdown.splitlines():
        fence_match = FENCE_START.match(line)
        if fence_char is not None:
            if fence_match:
                marker = fence_match.group(1)
                if marker[0] == fence_char and len(marker) >= fence_length:
                    fence_char = None
                    fence_length = 0
            continue

        if fence_match:
            marker = fence_match.group(1)
            fence_char = marker[0]
            fence_length = len(marker)
            continue

        kept.append(INLINE_CODE.sub("", line))

    return "\n".join(kept)



def extract_html_destinations(markdown: str) -> tuple[list[str], set[str]]:
    """Extract raw HTML href/src destinations and explicit anchor IDs."""
    parser = AttributeParser()
    parser.feed(re.sub(r"<!--[\s\S]*?-->", "", strip_code_regions(markdown)))
    parser.close()
    return parser.destinations, parser.anchor_ids


def _heading_plain_text(text: str) -> str:
    """Reduce common inline Markdown constructs to visible heading text."""
    text = html.unescape(text)
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[\x60*_~]", "", text)
    return text.strip()


def github_heading_slug(text: str) -> str:
    """Approximate GitHub's automatic heading slug for Unicode headings."""
    text = _heading_plain_text(text).lower()
    text = re.sub(r"[^\w\-\s]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", "-", text.strip())
    return re.sub(r"-+", "-", text)


def _lines_without_fenced_code(markdown: str) -> list[str]:
    """Return Markdown lines with fenced code blocks removed."""
    kept: list[str] = []
    fence_char: str | None = None
    fence_length = 0

    for line in markdown.splitlines():
        match = FENCE_START.match(line)
        if fence_char is not None:
            if match:
                marker = match.group(1)
                if marker[0] == fence_char and len(marker) >= fence_length:
                    fence_char = None
                    fence_length = 0
            continue
        if match:
            marker = match.group(1)
            fence_char = marker[0]
            fence_length = len(marker)
            continue
        kept.append(line)

    return kept


def extract_anchor_ids(markdown: str) -> set[str]:
    """Collect GitHub-style heading slugs and explicit HTML/Markdown IDs."""
    lines = _lines_without_fenced_code(markdown)
    anchors: set[str] = set()
    duplicates: dict[str, int] = {}
    _, html_ids = extract_html_destinations(markdown)
    anchors.update(html_ids)

    for index, line in enumerate(lines):
        match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
        heading_text = match.group(2) if match else None
        if heading_text is None and index + 1 < len(lines):
            if re.match(r"^\s{0,3}(=+|-+)\s*$", lines[index + 1]) and line.strip():
                heading_text = line.strip()
        if not heading_text:
            continue

        explicit = re.search(r"\s*\{#([^}]+)\}\s*$", heading_text)
        if explicit:
            anchors.add(explicit.group(1))
            heading_text = heading_text[:explicit.start()]

        slug = github_heading_slug(heading_text)
        if not slug:
            continue
        occurrence = duplicates.get(slug, 0)
        duplicates[slug] = occurrence + 1
        anchors.add(slug if occurrence == 0 else f"{slug}-{occurrence}")

    return anchors


def extract_markdown_destinations(markdown: str) -> list[str]:
    """Extract Markdown destinations and bare HTTP(S) autolinks."""
    text = strip_code_regions(markdown)
    destinations: list[str] = []

    for match in INLINE_LINK.finditer(text):
        destinations.append(match.group(1) or match.group(2))

    for match in REFERENCE_LINK.finditer(text):
        destinations.append(match.group(1) or match.group(2))

    # GFM-style bare URLs are auto-linked by GitHub but are not captured by
    # inline/reference link patterns. Remove syntax already handled elsewhere
    # so a Markdown link or raw HTML href/src is not counted twice here.
    bare_text = INLINE_LINK.sub("", text)
    bare_text = REFERENCE_LINK.sub("", bare_text)
    bare_text = HTML_ATTRIBUTE.sub("", bare_text)
    bare_text = re.sub(r"<[^>\n]*>", "", bare_text)

    for match in BARE_HTTP_URL.finditer(bare_text):
        destination = match.group(0).rstrip(".,;:!?")
        while destination.endswith(")") and destination.count("(") < destination.count(")"):
            destination = destination[:-1]
        if destination and destination not in destinations:
            destinations.append(destination)

    # Markdown backslash escapes are not part of a URL/path component.
    return [
        re.sub(r"\\([\\*_{}\[\]()#+.!|>])", r"\1", item).strip()
        for item in destinations
    ]

def resolve_local_target(
    repository_root: Path, source_file: Path, destination: str
) -> Path | None:
    """Return a local target candidate; anchor-only links resolve to source."""
    destination = destination.strip().strip("<>")
    if not destination:
        return None
    if destination.startswith("#"):
        return source_file.resolve()

    parsed = urlsplit(destination)
    if parsed.scheme or parsed.netloc:
        return None

    raw_path = unquote(parsed.path)
    if not raw_path:
        return None

    root = repository_root.resolve()
    source = source_file.resolve()
    candidate = (
        root / raw_path.lstrip("/")
        if raw_path.startswith("/")
        else source.parent / raw_path
    )
    return candidate.resolve(strict=False)


def target_exists(target: Path) -> bool:
    if target.is_file():
        return True
    if target.is_dir():
        return (target / "README.md").is_file() or (target / "index.md").is_file()
    return False


def validate_repository(repository_root: Path) -> ValidationResult:
    root = repository_root.resolve()
    if not root.is_dir():
        raise ValueError(f"Repository root is not a directory: {root}")

    result = ValidationResult()
    ignored_parts = {".git", ".venv", "venv", "node_modules", "__pycache__"}

    markdown_paths = sorted(
        path for path in root.rglob("*.md")
        if not ignored_parts.intersection(path.relative_to(root).parts)
    )
    json_paths = sorted(
        path for path in root.rglob("*.json")
        if not ignored_parts.intersection(path.relative_to(root).parts)
    )

    result.markdown_files = len(markdown_paths)
    anchor_cache: dict[Path, set[str]] = {}

    for source in markdown_paths:
        try:
            markdown = source.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            result.missing_targets.append(
                LinkIssue(
                    source=str(source.relative_to(root)),
                    destination="[read error]",
                    resolved=str(exc),
                    reason="source file unreadable",
                )
            )
            continue

        markdown_destinations = extract_markdown_destinations(markdown)
        html_destinations, source_html_ids = extract_html_destinations(markdown)
        result.html_targets += len(html_destinations)
        destinations = [(item, "markdown") for item in markdown_destinations]
        destinations.extend((item, "html") for item in html_destinations)
        source_relative = str(source.relative_to(root))
        anchor_cache[source.resolve()] = extract_anchor_ids(markdown) | source_html_ids

        for destination, link_kind in destinations:
            destination = destination.strip()
            if not destination:
                continue
            if destination.startswith(("mailto:", "tel:", "data:", "javascript:")):
                continue

            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc:
                if parsed.scheme.lower() in {"http", "https"} or parsed.netloc:
                    result.external_targets += 1
                continue

            result.relative_targets += 1
            target = resolve_local_target(root, source, destination)
            if target is None:
                continue

            try:
                resolved = str(target.relative_to(root))
            except ValueError:
                result.missing_targets.append(
                    LinkIssue(
                        source=source_relative,
                        destination=destination,
                        resolved=f"[outside repository] {target}",
                        reason="path escapes repository root",
                    )
                )
                continue

            if not target_exists(target):
                result.missing_targets.append(
                    LinkIssue(
                        source=source_relative,
                        destination=destination,
                        resolved=resolved,
                        reason="target does not exist",
                    )
                )
                continue

            if not parsed.fragment:
                continue

            anchor_file = target
            if anchor_file.is_dir():
                readme = anchor_file / "README.md"
                index = anchor_file / "index.md"
                anchor_file = readme if readme.is_file() else index
            if anchor_file is None or anchor_file.suffix.lower() != ".md":
                continue

            try:
                resolved_anchor_file = anchor_file.resolve()
                if resolved_anchor_file not in anchor_cache:
                    target_markdown = anchor_file.read_text(encoding="utf-8")
                    anchor_cache[resolved_anchor_file] = extract_anchor_ids(target_markdown)
                available_anchors = anchor_cache[resolved_anchor_file]
            except (OSError, UnicodeError) as exc:
                result.invalid_anchors.append(
                    LinkIssue(
                        source=source_relative,
                        destination=destination,
                        resolved=resolved,
                        reason=f"anchor target unreadable: {exc}",
                    )
                )
                continue

            fragment = unquote(parsed.fragment)
            if fragment and fragment not in available_anchors:
                result.invalid_anchors.append(
                    LinkIssue(
                        source=source_relative,
                        destination=destination,
                        resolved=resolved,
                        reason=f"anchor not found: #{fragment}",
                    )
                )

    result.json_files = len(json_paths)
    for json_path in json_paths:
        relative = str(json_path.relative_to(root))
        try:
            with json_path.open("r", encoding="utf-8") as handle:
                json.load(handle)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            result.invalid_json.append((relative, str(exc)))

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Repository root (default: current directory)",
    )
    args = parser.parse_args()

    try:
        result = validate_repository(args.root)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print("===== QUANTFORGE REPOSITORY QUALITY VALIDATION =====")
    print(f"Markdown files scanned: {result.markdown_files}")
    print(f"Relative Markdown/HTML targets: {result.relative_targets}")
    print(f"External HTTP(S) targets (not fetched): {result.external_targets}")
    print(f"Raw HTML href/src targets: {result.html_targets}")
    print(f"JSON files parsed: {result.json_files}")
    print(f"Missing relative targets: {len(result.missing_targets)}")
    print(f"Invalid local Markdown anchors: {len(result.invalid_anchors)}")
    print(f"Invalid JSON files: {len(result.invalid_json)}")

    for issue in result.missing_targets:
        print(
            f"MISSING: {issue.source} -> {issue.destination} "
            f"(resolved: {issue.resolved})"
        )
    for issue in result.invalid_anchors:
        print(
            f"INVALID ANCHOR: {issue.source} -> {issue.destination} "
            f"(resolved: {issue.resolved}; reason: {issue.reason})"
        )
    for path, error in result.invalid_json:
        print(f"INVALID JSON: {path}: {error}")

    if result.missing_targets or result.invalid_anchors or result.invalid_json:
        print("RESULT: FAIL")
        return 1

    print("RESULT: PASS")
    print(
        "Scope: local Markdown/HTML target existence, local Markdown anchor "
        "resolution and JSON syntax. External URL reachability, JSON Schema "
        "semantics and runtime behavior are not validated."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
