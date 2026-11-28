#!/usr/bin/env python3
"""Validate repository JSON syntax and relative Markdown target paths.

This validator intentionally uses only the Python standard library. It does not
claim to validate Markdown heading anchors, raw HTML links, external URLs,
JSON Schema semantics, application behavior, or trading strategy behavior.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

FENCE_START = re.compile(r"^\\s{0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)\`+[^\`\\n]*?\`+(?!`)")
INLINE_LINK = re.compile(
    r"!?" + r"\\[[^\\]]*\\]\\(\\s*(?:<([^>\\n]+)>|((?:\\\\.|[^\\s)])+))"
)
REFERENCE_LINK = re.compile(
    r"^[ \\t]{0,3}\\[[^\\]]+\\]:[ \\t]*(?:<([^>\\n]+)>|([^\\s]+))",
    re.MULTILINE,
)


@dataclass(frozen=True)
class LinkIssue:
    source: str
    destination: str
    resolved: str


@dataclass
class ValidationResult:
    markdown_files: int = 0
    relative_targets: int = 0
    missing_targets: list[LinkIssue] | None = None
    json_files: int = 0
    invalid_json: list[tuple[str, str]] | None = None

    def __post_init__(self) -> None:
        if self.missing_targets is None:
            self.missing_targets = []
        if self.invalid_json is None:
            self.invalid_json = []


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

    return "\\n".join(kept)


def extract_markdown_destinations(markdown: str) -> list[str]:
    """Extract simple inline and reference-style Markdown destinations."""
    text = strip_code_regions(markdown)
    destinations: list[str] = []

    for match in INLINE_LINK.finditer(text):
        destinations.append(match.group(1) or match.group(2))

    for match in REFERENCE_LINK.finditer(text):
        destinations.append(match.group(1) or match.group(2))

    # Markdown backslash escapes are not part of a URL/path component.
    return [
        re.sub(r"\\\\([\\\\\`*_{}\\[\\]()#+.!|>])", r"\\1", item).strip()
        for item in destinations
    ]


def resolve_local_target(
    repository_root: Path, source_file: Path, destination: str
) -> Path | None:
    """Return a local target candidate, or None for non-local links."""
    destination = destination.strip().strip("<>")
    if not destination or destination.startswith("#"):
        return None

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
    for source in markdown_paths:
        try:
            text = source.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            result.missing_targets.append(
                LinkIssue(
                    source=str(source.relative_to(root)),
                    destination="[read error]",
                    resolved=str(exc),
                )
            )
            continue

        for destination in extract_markdown_destinations(text):
            target = resolve_local_target(root, source, destination)
            if target is None:
                continue

            result.relative_targets += 1
            try:
                resolved = str(target.relative_to(root))
            except ValueError:
                resolved = f"[outside repository] {target}"

            if resolved.startswith("[outside repository]") or not target_exists(target):
                result.missing_targets.append(
                    LinkIssue(
                        source=str(source.relative_to(root)),
                        destination=destination,
                        resolved=resolved,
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
    print(f"Relative Markdown targets: {result.relative_targets}")
    print(f"JSON files parsed: {result.json_files}")
    print(f"Missing relative targets: {len(result.missing_targets)}")
    print(f"Invalid JSON files: {len(result.invalid_json)}")

    for issue in result.missing_targets:
        print(
            f"MISSING: {issue.source} -> {issue.destination} "
            f"(resolved: {issue.resolved})"
        )
    for path, error in result.invalid_json:
        print(f"INVALID JSON: {path}: {error}")

    if result.missing_targets or result.invalid_json:
        print("RESULT: FAIL")
        return 1

    print("RESULT: PASS")
    print(
        "Scope: path existence and JSON syntax only; anchors, raw HTML links, "
        "external URLs, schemas and runtime behavior are not validated."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
