"""Unit tests for the Phase 5B-4 typed index and fail-closed bundle gate."""
from __future__ import annotations

import hashlib
import unittest
from collections import defaultdict

from evidence_hash_contract import canonical_projection_bytes
from cross_record_resolver import CrossRecordResolver, _coverage_counts, _scope_key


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
        "cisd_events": [],
        "sweep_events": [],
        "displacement_evidence": [],
        "fvg_events": [],
        "htf_bias_snapshots": [],
        "contract_artifacts": [],
    }


class CrossRecordResolverTests(unittest.TestCase):
    def make_resolver(self, bundle=None):
        return CrossRecordResolver(bundle or empty_bundle(), {}, {})

    def test_coverage_counts_are_recomputed_from_slot_and_closure_records(self):
        ledger = {
            "expected_slots": [
                {"disposition": "ADMITTED_REVISION"},
                {"disposition": "MISSING"},
                {"disposition": "UNAVAILABLE"},
                {"disposition": "QUARANTINED"},
                {"disposition": "UNRESOLVED"},
            ],
            "non_trading_intervals": [
                {"disposition": "SCHEDULED_CLOSURE"},
                {"disposition": "EVIDENCED_EXCEPTIONAL_CLOSURE"},
                {"disposition": "UNRESOLVED_NON_TRADING_INTERVAL"},
            ],
        }
        self.assertEqual(_coverage_counts(ledger), {
            "expected_slot_count": 5, "admitted_revision_count": 1, "missing_count": 1,
            "unavailable_count": 1, "quarantined_count": 1, "unresolved_count": 1,
            "scheduled_closure_count": 1, "exceptional_closure_count": 1,
            "unresolved_non_trading_interval_count": 1,
        })

    def test_coverage_scope_key_ignores_asserted_counts(self):
        first = {
            "source_feed_id": "feed-1", "instrument_id": "instrument-1", "timeframe": "M5",
            "market_time_start": "2026-11-22T00:00:00Z", "market_time_end": "2026-11-22T00:05:00Z",
            "interval_convention": "[start,end)", "calendar_artifact_refs": [],
            "instrument_specification_artifact_refs": [], "coverage_counts": {"expected_slot_count": 1},
        }
        second = dict(first)
        second["coverage_counts"] = {"expected_slot_count": 999}
        self.assertEqual(_scope_key(first), _scope_key(second))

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

    def test_manifest_versions_are_distinct_immutable_keys(self):
        first = {"manifest_id": "manifest-1", "manifest_version": "1.0.0"}
        second = {"manifest_id": "manifest-1", "manifest_version": "1.1.0"}
        resolver = self.make_resolver()
        resolver.bundle["dataset_manifests"] = [first, second]
        resolver.build_indexes()
        self.assertEqual(len(resolver.index), 2)
        self.assertEqual(resolver.findings, [])

    def test_source_evidence_schema_version_does_not_change_record_identity(self):
        first = {"observation_id": "observation-1", "record_schema_version": "1.0.0"}
        second = {"observation_id": "observation-1", "record_schema_version": "1.1.0"}
        resolver = self.make_resolver()
        resolver.bundle["source_observations"] = [first, second]
        resolver.build_indexes()
        self.assertEqual(len(resolver.index), 1)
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

    def test_content_reference_requires_exact_recipe_and_digest(self):
        record = {
            "observation_id": "observation-1",
            "observation_hash_recipe_version": "1.0.0",
            "content_hash": "a" * 64,
        }
        resolver = self.make_resolver()
        resolver.bundle["source_observations"] = [record]
        resolver.build_indexes()
        reference = {
            "record_type": "SOURCE_OBSERVATION",
            "record_id": "observation-1",
            "hash_recipe_version": "1.0.0",
            "content_hash": "a" * 64,
        }
        self.assertIs(resolver.resolve_content_reference(reference, "/test/observation"), record)

    def test_domain_event_can_resolve_by_typed_payload_id_or_event_id(self):
        event = {
            "envelope": {
                "event_id": "event-1",
                "event_type": "MSS_ROLE_ACCEPTED",
                "dataset_lineage_id": "lineage-1",
            },
            "payload": {"mss_role_id": "mss-role-1"},
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        typed_ref = {"record_type": "MSS_ROLE_ACCEPTED", "record_id": "mss-role-1"}
        event_ref = {"record_type": "MSS_ROLE_ACCEPTED", "record_id": "event-1"}
        self.assertIs(resolver.resolve_event_reference(typed_ref, "lineage-1"), event)
        self.assertIs(resolver.resolve_event_reference(event_ref, "lineage-1", exact_event_id=True), event)

    def test_contract_artifact_hash_is_exact_utf8_sha256(self):
        content = "RP-01 immutable contract text\n"
        record = {
            "contract_id": "RP01",
            "contract_version": "1.0.0",
            "content_format": "TEXT",
            "content_utf8": content,
            "content_hash": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        }
        resolver = self.make_resolver()
        self.assertEqual(record["content_hash"], "d327f2dae3af0b1ba93ae4eba71e33a25ee9043dbcd05b81369c53caac955550")
        self.assertTrue(resolver._validate_contract_artifact(record, "RP01", 0))
        self.assertEqual(resolver.findings, [])

    def test_contract_artifact_rejects_duplicate_json_members(self):
        content = '{"rule":1,"rule":2}'
        record = {
            "contract_id": "RP01", "contract_version": "1.0.0", "content_format": "JSON",
            "content_utf8": content, "content_hash": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        }
        resolver = self.make_resolver()
        self.assertFalse(resolver._validate_contract_artifact(record, "RP01", 0))
        self.assertIn("CONTRACT_ARTIFACT_JSON_INVALID", {item["code"] for item in resolver.findings})

    def test_source_event_bundle_hash_is_order_independent(self):
        events = [
            {"envelope": {"event_id": "event-2"}, "payload": {"value": 2}},
            {"envelope": {"event_id": "event-1"}, "payload": {"value": 1}},
        ]
        def expected_hash(records):
            ordered = sorted(records, key=lambda item: item["envelope"]["event_id"])
            projection = {
                "hash_recipe_version": "1.0.0", "record_type": "SOURCE_EVENT_BUNDLE",
                "bundle": {
                    "bundle_id": "cross-record-test", "bundle_version": "1.0.0",
                    "domain_events": ordered, "cisd_events": [], "sweep_events": [],
                    "displacement_evidence": [], "fvg_events": [], "htf_bias_snapshots": [],
                },
            }
            return hashlib.sha256(canonical_projection_bytes(projection)).hexdigest()
        digest = expected_hash(events)
        self.assertEqual(digest, "980c3165bc16871ed25ebaa8e79d2d3ffbb7703ff7d95829d0397fb7a6cf32d6")
        reference = {"bundle_id": "cross-record-test", "bundle_version": "1.0.0", "content_hash": digest}
        first_bundle = empty_bundle()
        first_bundle["domain_events"] = events
        second_bundle = empty_bundle()
        second_bundle["domain_events"] = list(reversed(events))
        first = self.make_resolver(first_bundle)
        second = self.make_resolver(second_bundle)
        self.assertTrue(first.resolve_source_event_bundle_reference(reference, "/test/source_bundle"))
        self.assertTrue(second.resolve_source_event_bundle_reference(reference, "/test/source_bundle"))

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
