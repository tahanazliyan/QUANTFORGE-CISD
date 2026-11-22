"""Unit tests for the Phase 5B-4 typed index and fail-closed bundle gate."""
from __future__ import annotations

import unittest
from collections import defaultdict

from cross_record_resolver import CrossRecordResolver


def empty_bundle():
    return {
        "bundle_id": "cross-record-test",
        "bundle_version": "1.0.0",
        "generated_at": "2026-11-22T00:00:00Z",
        "registry_artifacts": [],
        "dataset_manifests": [],
        "source_revision_indexes": [],
        "coverage_ledgers": [],
        "source_observations": [],
        "source_capability_profiles": [],
        "source_admission_assessments": [],
        "source_synchronization_assessments": [],
        "validation_context_requests": [],
        "validation_contexts": [],
        "domain_events": [],
        "model_qualifications": [],
    }


class CrossRecordResolverTests(unittest.TestCase):
    def make_resolver(self, bundle=None):
        return CrossRecordResolver(bundle or empty_bundle(), {}, {})

    def test_exact_duplicate_typed_key_is_idempotent(self):
        record = {
            "artifact_type": "CALENDAR",
            "artifact_id": "calendar-1",
            "artifact_version": "1.0.0",
            "content_hash": "a" * 64,
        }
        resolver = self.make_resolver()
        resolver.bundle["registry_artifacts"] = [record, dict(record)]
        resolver.build_indexes()
        self.assertEqual(len(resolver.index), 1)
        self.assertEqual(sum(resolver.duplicates.values()), 1)
        self.assertEqual(resolver.findings, [])

    def test_conflicting_immutable_key_fails_closed(self):
        first = {
            "artifact_type": "CALENDAR",
            "artifact_id": "calendar-1",
            "artifact_version": "1.0.0",
            "content_hash": "a" * 64,
            "artifact_body": {"timezone": "Etc/UTC"},
        }
        second = {
            "artifact_type": "CALENDAR",
            "artifact_id": "calendar-1",
            "artifact_version": "1.0.0",
            "content_hash": "b" * 64,
            "artifact_body": {"timezone": "Europe/Berlin"},
        }
        resolver = self.make_resolver()
        resolver.bundle["registry_artifacts"] = [first, second]
        resolver.build_indexes()
        self.assertEqual(len(resolver.findings), 1)
        self.assertEqual(resolver.findings[0]["code"], "IMMUTABLE_KEY_CONFLICT")

    def test_reference_hash_must_match_exact_target(self):
        resolver = self.make_resolver()
        resolver.index[("CALENDAR", "calendar-1", "1.0.0")] = {"content_hash": "a" * 64}
        self.assertIsNone(resolver.resolve("CALENDAR", "calendar-1", "1.0.0", "b" * 64, "/test/ref"))
        self.assertEqual(resolver.findings[-1]["code"], "REFERENCE_HASH_MISMATCH")

    def test_missing_reference_is_blocked_not_guessed(self):
        resolver = self.make_resolver()
        self.assertIsNone(resolver.resolve("POLICY", "policy-missing", "1.0.0", "c" * 64, "/test/policy"))
        self.assertEqual(resolver.findings[-1]["severity"], "BLOCKER")
        self.assertEqual(resolver.findings[-1]["code"], "REFERENCE_NOT_FOUND")

    def test_empty_bundle_cannot_pass_vacuously(self):
        resolver = self.make_resolver()
        report = resolver.run()
        self.assertEqual(report["overall_status"], "CROSS_RECORD_VALIDATION_BLOCKED")
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("CONTEXT_REQUEST_REQUIRED", codes)
        self.assertIn("VALIDATION_CONTEXT_REQUIRED", codes)

    def test_report_id_is_stable_for_same_input(self):
        first = self.make_resolver().run()
        second = self.make_resolver().run()
        self.assertEqual(first["report_id"], second["report_id"])
        self.assertEqual(first["findings"], second["findings"])


if __name__ == "__main__":
    unittest.main()
