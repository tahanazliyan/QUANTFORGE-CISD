from __future__ import annotations

import stat
import tempfile
import unittest
import zipfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prepare_package import PackageValidationError, prepare_archive


class PreparePackageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.archive = self.root / "package.zip"
        self.output = self.root / "output"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _write_zip(self, entries: list[tuple[zipfile.ZipInfo | str, bytes]]) -> None:
        with zipfile.ZipFile(self.archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            for info, data in entries:
                bundle.writestr(info, data)

    def test_valid_package_is_extracted_and_hashed(self) -> None:
        self._write_zip([("docs/closeout.md", b"verified text"), ("SHA256SUMS", b"abc  docs/closeout.md\n")])
        report = prepare_archive(self.archive, self.output, commit_sha="a" * 40, event_name="push")
        extracted = self.output / "payload/docs/closeout.md"
        self.assertEqual(extracted.read_bytes(), b"verified text")
        self.assertTrue((self.output / "source/package.zip").is_file())
        self.assertEqual(report["regular_file_count"], 2)
        self.assertEqual(report["review_status"], "NOT_REVIEWED")
        self.assertEqual(report["payload_execution"], "NOT_PERFORMED")

    def test_path_traversal_is_rejected(self) -> None:
        self._write_zip([("../escape.txt", b"no")])
        with self.assertRaises(PackageValidationError):
            prepare_archive(self.archive, self.output, commit_sha="b" * 40, event_name="push")
        self.assertFalse((self.root / "escape.txt").exists())

    def test_symlink_entry_is_rejected(self) -> None:
        link = zipfile.ZipInfo("payload-link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        self._write_zip([(link, b"target.txt")])
        with self.assertRaises(PackageValidationError):
            prepare_archive(self.archive, self.output, commit_sha="c" * 40, event_name="push")

    def test_case_colliding_paths_are_rejected(self) -> None:
        self._write_zip([("Readme.txt", b"one"), ("README.TXT", b"two")])
        with self.assertRaises(PackageValidationError):
            prepare_archive(self.archive, self.output, commit_sha="d" * 40, event_name="push")

    def test_file_directory_ancestry_conflict_is_rejected(self) -> None:
        self._write_zip([("folder", b"file"), ("folder/child.txt", b"child")])
        with self.assertRaises(PackageValidationError):
            prepare_archive(self.archive, self.output, commit_sha="e" * 40, event_name="push")

    def test_case_colliding_implicit_directory_components_are_rejected(self) -> None:
        self._write_zip([("Folder/first.txt", b"one"), ("folder/second.txt", b"two")])
        with self.assertRaises(PackageValidationError):
            prepare_archive(self.archive, self.output, commit_sha="f" * 40, event_name="push")


if __name__ == "__main__":
    unittest.main()
