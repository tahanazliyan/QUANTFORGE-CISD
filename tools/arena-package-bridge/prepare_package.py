#!/usr/bin/env python3
"""Safely validate and extract one untrusted QUANTFORGE Arena ZIP package.

This utility only copies and extracts data. It never imports or executes payloads.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import stat
import sys
import unicodedata
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
MAX_MEMBERS = 5_000
MAX_MEMBER_BYTES = 100 * 1024 * 1024
MAX_TOTAL_BYTES = 250 * 1024 * 1024
MAX_COMPRESSION_RATIO = 200
ALLOWED_COMPRESSION = {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}
WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


class PackageValidationError(ValueError):
    """Raised when an archive violates the Arena transport policy."""


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validated_member_name(info: zipfile.ZipInfo) -> tuple[str, bool]:
    raw_name = getattr(info, "orig_filename", info.filename)
    if not raw_name or "\x00" in raw_name:
        raise PackageValidationError("ZIP member has an empty or NUL-containing name")
    if "\\" in raw_name or raw_name.startswith("/") or ":" in raw_name:
        raise PackageValidationError(f"ZIP member uses an unsafe path form: {raw_name!r}")
    if raw_name != unicodedata.normalize("NFC", raw_name):
        raise PackageValidationError(f"ZIP member name is not Unicode NFC-normalized: {raw_name!r}")

    is_dir = info.is_dir()
    candidate = raw_name[:-1] if is_dir and raw_name.endswith("/") else raw_name
    if not candidate or candidate.endswith("/"):
        raise PackageValidationError(f"ZIP member has an invalid directory path: {raw_name!r}")

    parts = candidate.split("/")
    if len(parts) > 20 or any(part in {"", ".", ".."} for part in parts):
        raise PackageValidationError(f"ZIP member contains an unsafe path segment: {raw_name!r}")
    for part in parts:
        if part.endswith((".", " ")) or any(ord(char) < 32 or char in '<>"|?*' for char in part):
            raise PackageValidationError(f"ZIP member is not portable across Windows filesystems: {raw_name!r}")
        if part.split(".", 1)[0].upper() in WINDOWS_RESERVED:
            raise PackageValidationError(f"ZIP member uses a reserved Windows name: {raw_name!r}")

    unix_mode = (info.external_attr >> 16) & 0xFFFF
    file_type = stat.S_IFMT(unix_mode)
    allowed_types = {0, stat.S_IFREG, stat.S_IFDIR}
    if file_type not in allowed_types:
        raise PackageValidationError(f"ZIP member is a symlink or special file: {raw_name!r}")
    if is_dir and file_type == stat.S_IFREG:
        raise PackageValidationError(f"ZIP directory entry has a regular-file mode: {raw_name!r}")
    if not is_dir and file_type == stat.S_IFDIR:
        raise PackageValidationError(f"ZIP file entry has a directory mode: {raw_name!r}")

    return "/".join(parts), is_dir


def _validate_members(infos: list[zipfile.ZipInfo]) -> tuple[list[tuple[zipfile.ZipInfo, str, bool]], int]:
    if not infos:
        raise PackageValidationError("ZIP archive contains no entries")
    if len(infos) > MAX_MEMBERS:
        raise PackageValidationError(f"ZIP contains too many entries: {len(infos)} > {MAX_MEMBERS}")

    validated: list[tuple[zipfile.ZipInfo, str, bool]] = []
    seen: dict[str, tuple[str, bool]] = {}
    regular_files: set[str] = set()
    implicit_directories: dict[str, str] = {}
    total_bytes = 0

    for info in infos:
        name, is_dir = _validated_member_name(info)
        key = name.casefold()

        # Windows filesystems are case-insensitive by default. Check every
        # directory component, including implicit parents absent from ZIP
        # directory entries, so Foo/a and foo/b cannot alias after extraction.
        parts = name.split("/")
        directory_parts = parts if is_dir else parts[:-1]
        prefix_parts: list[str] = []
        for part in directory_parts:
            prefix_parts.append(part)
            directory_name = "/".join(prefix_parts)
            directory_key = directory_name.casefold()
            previous_spelling = implicit_directories.setdefault(directory_key, directory_name)
            if previous_spelling != directory_name:
                raise PackageValidationError(
                    f"ZIP contains case-colliding directory components: "
                    f"{previous_spelling!r} and {directory_name!r}"
                )
        if key in seen:
            raise PackageValidationError(f"ZIP contains duplicate or case-colliding paths: {name!r}")
        seen[key] = (name, is_dir)

        if info.flag_bits & 0x1:
            raise PackageValidationError(f"Encrypted ZIP entries are not accepted: {name!r}")
        if info.compress_type not in ALLOWED_COMPRESSION:
            raise PackageValidationError(f"Unsupported ZIP compression method for {name!r}")
        if info.file_size < 0 or info.compress_size < 0:
            raise PackageValidationError(f"ZIP entry has invalid size metadata: {name!r}")
        if is_dir:
            if info.file_size != 0:
                raise PackageValidationError(f"ZIP directory entry contains data: {name!r}")
        else:
            if info.file_size > MAX_MEMBER_BYTES:
                raise PackageValidationError(f"ZIP member exceeds the size limit: {name!r}")
            total_bytes += info.file_size
            if info.file_size and (info.compress_size == 0 or info.file_size / info.compress_size > MAX_COMPRESSION_RATIO):
                raise PackageValidationError(f"ZIP member has an excessive compression ratio: {name!r}")
            regular_files.add(key)

        validated.append((info, name, is_dir))

    if not regular_files:
        raise PackageValidationError("ZIP archive contains no regular files")
    if total_bytes > MAX_TOTAL_BYTES:
        raise PackageValidationError(f"ZIP expanded size exceeds the limit: {total_bytes} > {MAX_TOTAL_BYTES}")

    # Reject file/directory ancestry collisions, including case-insensitive collisions.
    for info, name, is_dir in validated:
        parts = name.split("/")
        for index in range(1, len(parts)):
            parent_key = "/".join(parts[:index]).casefold()
            if parent_key in regular_files:
                raise PackageValidationError(f"ZIP file is also used as a parent directory: {name!r}")
        if not is_dir:
            descendant_prefix = name.casefold() + "/"
            if any(existing.startswith(descendant_prefix) for existing in seen):
                raise PackageValidationError(f"ZIP file conflicts with a child path: {name!r}")

    return validated, total_bytes


def prepare_archive(
    archive_path: Path,
    output_dir: Path,
    *,
    commit_sha: str,
    event_name: str,
) -> dict[str, Any]:
    archive_path = Path(archive_path)
    if archive_path.is_symlink():
        raise PackageValidationError("Package source must not be a symlink")
    archive_path = archive_path.resolve(strict=True)
    if not archive_path.is_file():
        raise PackageValidationError("Package source must be a regular file")
    if archive_path.suffix.lower() != ".zip":
        raise PackageValidationError("Package source must have a .zip extension")
    archive_size = archive_path.stat().st_size
    if archive_size <= 0 or archive_size > MAX_ARCHIVE_BYTES:
        raise PackageValidationError(f"ZIP file size is outside the permitted range: {archive_size} bytes")

    output_dir = Path(output_dir).resolve()
    if output_dir.exists():
        raise PackageValidationError(f"Output directory already exists: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=False)
    source_dir = output_dir / "source"
    payload_dir = output_dir / "payload"
    source_dir.mkdir()
    payload_dir.mkdir()

    archive_digest = _sha256_file(archive_path)
    member_records: list[dict[str, Any]] = []
    total_written = 0

    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            infos = archive.infolist()
            validated, declared_total = _validate_members(infos)
            corrupt_member = archive.testzip()
            if corrupt_member is not None:
                raise PackageValidationError(f"ZIP CRC validation failed for member: {corrupt_member}")

            for info, name, is_dir in validated:
                target = payload_dir.joinpath(*PurePosixPath(name).parts)
                resolved_target = target.resolve()
                if not resolved_target.is_relative_to(payload_dir.resolve()):
                    raise PackageValidationError(f"ZIP member resolves outside the extraction root: {name!r}")

                if is_dir:
                    target.mkdir(parents=True, exist_ok=True)
                    continue

                target.parent.mkdir(parents=True, exist_ok=True)
                digest = hashlib.sha256()
                written = 0
                with archive.open(info, "r") as source, target.open("xb") as destination:
                    while True:
                        chunk = source.read(1024 * 1024)
                        if not chunk:
                            break
                        written += len(chunk)
                        total_written += len(chunk)
                        if written > info.file_size or total_written > MAX_TOTAL_BYTES:
                            raise PackageValidationError("ZIP expanded data exceeded its validated size limits")
                        digest.update(chunk)
                        destination.write(chunk)
                if written != info.file_size:
                    raise PackageValidationError(f"ZIP member size mismatch after extraction: {name!r}")
                target.chmod(0o644)
                member_records.append({"path": name, "size_bytes": written, "sha256": digest.hexdigest()})

            if total_written != declared_total:
                raise PackageValidationError("Total extracted byte count does not match ZIP metadata")

    except (zipfile.BadZipFile, OSError, RuntimeError, EOFError) as exc:
        raise PackageValidationError(f"ZIP could not be safely validated or extracted: {type(exc).__name__}: {exc}") from exc

    copied_archive = source_dir / archive_path.name
    shutil.copyfile(archive_path, copied_archive)
    copied_archive.chmod(0o644)

    package_id = archive_path.stem
    report: dict[str, Any] = {
        "schema_version": "1.0.0",
        "package_id": package_id,
        "source_archive": archive_path.name,
        "archive_size_bytes": archive_size,
        "archive_sha256": archive_digest,
        "source_commit": commit_sha,
        "trigger_event": event_name,
        "validation": {
            "zip_structure": "PASS",
            "crc_integrity": "PASS",
            "path_safety": "PASS",
            "symlink_and_special_file_policy": "PASS",
            "extraction": "PASS",
        },
        "review_status": "NOT_REVIEWED",
        "acceptance_status": "NOT_ACCEPTED",
        "payload_execution": "NOT_PERFORMED",
        "regular_file_count": len(member_records),
        "expanded_bytes": total_written,
        "members": member_records,
    }
    (output_dir / "extraction-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--event", required=True)
    args = parser.parse_args()

    try:
        report = prepare_archive(
            args.archive,
            args.output_dir,
            commit_sha=args.commit,
            event_name=args.event,
        )
    except (PackageValidationError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"package_id={report['package_id']}")
    print(f"archive_sha256={report['archive_sha256']}")
    print(f"regular_file_count={report['regular_file_count']}")
    print(f"expanded_bytes={report['expanded_bytes']}")
    print("review_status=NOT_REVIEWED")
    print("acceptance_status=NOT_ACCEPTED")
    print("payload_execution=NOT_PERFORMED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
