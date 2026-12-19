#!/usr/bin/env python3
"""Build a deduplicated, offline inventory of external Markdown/HTML URLs.

The script performs no network requests. Resource URLs are normalized by
lower-casing scheme/host and removing fragments, while preserving paths and
queries. This makes links to different anchors on the same page one resource.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from validate_repository import extract_html_destinations, extract_markdown_destinations

IGNORED_PARTS = {".git", ".venv", "venv", "node_modules", "__pycache__"}


def normalize_resource_url(destination: str) -> str | None:
    """Return a fragment-free HTTP(S) resource key, or None for non-web links."""
    parsed = urlsplit(destination.strip())
    scheme = parsed.scheme.lower()
    if scheme not in {"http", "https"} and not parsed.netloc:
        return None

    return urlunsplit(
        (scheme, parsed.netloc.lower(), parsed.path, parsed.query, "")
    )


def collect_external_url_inventory(repository_root: Path) -> tuple[int, dict[str, dict[str, object]]]:
    """Collect URL occurrences, resource keys and source files from Markdown."""
    root = repository_root.resolve()
    if not root.is_dir():
        raise ValueError(f"Repository root is not a directory: {root}")

    markdown_paths = sorted(
        path for path in root.rglob("*.md")
        if not IGNORED_PARTS.intersection(path.relative_to(root).parts)
    )

    total_occurrences = 0
    inventory: dict[str, dict[str, object]] = {}

    for source in markdown_paths:
        markdown = source.read_text(encoding="utf-8")
        markdown_destinations = extract_markdown_destinations(markdown)
        html_destinations, _ = extract_html_destinations(markdown)
        source_relative = source.relative_to(root).as_posix()

        for destination in [*markdown_destinations, *html_destinations]:
            destination = destination.strip()
            if not destination or destination.startswith(
                ("mailto:", "tel:", "data:", "javascript:")
            ):
                continue

            resource_key = normalize_resource_url(destination)
            if resource_key is None:
                continue

            total_occurrences += 1
            entry = inventory.setdefault(
                resource_key,
                {"occurrences": 0, "source_files": set()},
            )
            entry["occurrences"] = int(entry["occurrences"]) + 1
            source_files = entry["source_files"]
            assert isinstance(source_files, set)
            source_files.add(source_relative)

    return total_occurrences, inventory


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
        total, inventory = collect_external_url_inventory(args.root)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 2

    print("===== QUANTFORGE EXTERNAL URL INVENTORY (OFFLINE) =====")
    print(f"External URL occurrences: {total}")
    print(f"Unique resource URLs (fragments stripped): {len(inventory)}")

    for resource_url, entry in sorted(inventory.items()):
        source_files = sorted(entry["source_files"])
        print(
            f"URL: {resource_url} | occurrences={entry['occurrences']} "
            f"| source_files={len(source_files)}"
        )
        for source_file in source_files:
            print(f"  SOURCE: {source_file}")

    print("NETWORK REQUESTS: NONE")
    print("RESULT: INVENTORY COMPLETE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
