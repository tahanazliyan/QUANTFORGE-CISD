"""Unit tests for the Phase 5B-4 typed index and fail-closed bundle gate."""
from __future__ import annotations

import copy
import hashlib
import json
import unittest
from pathlib import Path
from collections import defaultdict

from evidence_hash_contract import canonical_projection_bytes, compute_record_content_hash
from cross_record_resolver import CrossRecordResolver, _coverage_counts, _scope_key, _revision_identity_matches
from build_cross_record_ready_smoke_bundle import build_bundle, build_model_qualified_bundle
from identity_contract import expected_event_id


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


class RevisionIdentityNormalizationTests(unittest.TestCase):
    def test_provider_issued_identity_requires_declared_provider_capability(self):
        index_identity = {"identity_type": "PROVIDER_ISSUED", "identity_value": "provider-r7"}
        self.assertTrue(_revision_identity_matches(
            {"provider_revision_id": "provider-r7"}, index_identity,
            {"revision_identity_capability": {"provider_revision_id_available": True}},
        ))
        self.assertFalse(_revision_identity_matches(
            {"provider_revision_id": "provider-r7"}, index_identity,
            {"revision_identity_capability": {"provider_revision_id_available": False}},
        ))

    def test_local_monotonic_identity_requires_exact_allocator_and_canonical_counter(self):
        profile = {"revision_identity_capability": {
            "provider_revision_id_available": False,
            "local_allocator_id": "adapter-counter-1",
            "allocator_version": "2.1.0",
        }}
        index_identity = {
            "identity_type": "LOCAL_MONOTONIC",
            "identity_value": "42",
            "allocator_version": "2.1.0",
        }
        self.assertTrue(_revision_identity_matches({"local_observation_revision": 42}, index_identity, profile))
        self.assertFalse(_revision_identity_matches({"local_observation_revision": 42}, {
            **index_identity, "allocator_version": "2.2.0"
        }, profile))
        self.assertFalse(_revision_identity_matches({"local_observation_revision": 42}, {
            **index_identity, "identity_value": "042"
        }, profile))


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


    def test_context_dependency_scope_includes_source_event_bundle_projection(self):
        bundle = empty_bundle()
        bundle["domain_events"] = [
            {"envelope": {"event_id": "projected-domain-event-1"}},
        ]
        request = {
            "source_event_bundle_refs": [{
                "bundle_id": "cross-record-test",
                "bundle_version": "1.0.0",
                "content_hash": "0" * 64,
            }],
        }
        resolver = self.make_resolver(bundle)
        context = {"component_resolutions": [{"component_id": "not-a-record-id"}]}
        dependency_ids = resolver._context_dependency_ids(context, request, {})
        self.assertIn("projected-domain-event-1", dependency_ids)
        self.assertNotIn("not-a-record-id", dependency_ids)


def make_event(event_id, event_type, payload, lineage="lineage-1"):
    return {
        "envelope": {
            "event_id": event_id, "event_type": event_type,
            "dataset_lineage_id": lineage, "availability_time": "2026-11-22T09:00:00Z",
        },
        "payload": payload,
    }


def make_bos_event_bundle():
    instrument = {"instrument_id": "instrument-1"}
    break_reference_policy = {
        "artifact_type": "POLICY", "artifact_id": "break-reference-policy", "artifact_version": "1.0.0",
        "registry_hash_recipe_version": "1.0.0", "content_hash": "b" * 64,
        "effective_from": "2026-01-01T00:00:00Z",
        "artifact_body": {
            "policy_id": "break-reference-policy", "policy_version": "1.0.0",
            "policy_family": "BREAK_REFERENCE_SELECTOR", "policy_schema_version": "1.0.0",
            "policy_body_schema_id": "qf-break-reference", "policy_body_schema_version": "1.0.0",
            "policy_body": {}, "dependency_refs": [],
        },
    }
    break_reference_policy_ref = {"policy_id": "break-reference-policy", "policy_version": "1.0.0"}
    continuation_policy = {
        "artifact_type": "POLICY", "artifact_id": "bos-continuation-policy", "artifact_version": "1.0.0",
        "registry_hash_recipe_version": "1.0.0", "content_hash": "c" * 64,
        "effective_from": "2026-01-01T00:00:00Z",
        "artifact_body": {
            "policy_id": "bos-continuation-policy", "policy_version": "1.0.0",
            "policy_family": "CONTINUATION_SELECTOR", "policy_schema_version": "1.0.0",
            "policy_body_schema_id": "qf-continuation", "policy_body_schema_version": "1.0.0",
            "policy_body": {}, "dependency_refs": [],
        },
    }
    continuation_policy_ref = {"policy_id": "bos-continuation-policy", "policy_version": "1.0.0"}
    protected_low = make_event("event-protected-low", "SWING_CONFIRMATION", {
        "swing_id": "swing-low-protected", "swing_type": "SWING_LOW", "instrument": instrument,
        "timeframe": "H1", "pivot_time": "2026-11-22T09:00:00Z",
        "confirmation_time": "2026-11-22T09:15:00Z",
    })
    continuation_high = make_event("event-continuation-high", "SWING_CONFIRMATION", {
        "swing_id": "swing-high-cont", "swing_type": "SWING_HIGH", "instrument": instrument,
        "timeframe": "H1", "pivot_time": "2026-11-22T10:15:00Z",
        "confirmation_time": "2026-11-22T10:30:00Z",
    })
    old_swing = make_event("event-old-swing", "SWING_CONFIRMATION", {
        "swing_id": "swing-high-old", "swing_type": "SWING_HIGH", "instrument": instrument,
        "timeframe": "H1", "pivot_time": "2026-11-22T09:30:00Z",
        "confirmation_time": "2026-11-22T09:50:00Z",
    })
    last_break = make_event("event-last-break", "STRUCTURAL_BREAK", {
        "structural_break_id": "last-break-1", "instrument": instrument, "timeframe": "H1",
        "break_direction": "BULLISH", "source_level_id": "swing-high-old",
        "source_swing_id": "swing-high-old", "source_level_type": "SWING_HIGH",
        "break_candle_revision_id": "last-break-candle", "break_candle_close_time": "2026-11-22T10:00:00Z",
    })
    bos_break = make_event("event-bos-break", "STRUCTURAL_BREAK", {
        "structural_break_id": "bos-break-1", "instrument": instrument, "timeframe": "H1",
        "break_direction": "BULLISH", "source_level_id": "swing-high-cont",
        "source_swing_id": "swing-high-cont", "source_level_type": "SWING_HIGH",
        "break_candle_revision_id": "bos-candle", "break_candle_close_time": "2026-11-22T11:00:00Z",
    })
    pre = make_event("event-bos-pre", "STRUCTURAL_TRANSITION_SNAPSHOT", {
        "transition_snapshot_id": "snapshot-bos-pre", "instrument": instrument, "timeframe": "H1",
        "structural_direction": "BULLISH", "as_of_time": "2026-11-22T10:00:00Z",
        "evaluation_cutoff": "2026-11-22T10:00:00Z", "transition_kind": "CONTINUATION",
        "source_break_event_ids": ["event-last-break"], "controlling_break_event_id": "event-last-break",
        "directional_state_epoch_id": "direction-bos-1", "protection_epoch_id": "protection-bos-1",
        "active_protected_level_id": "swing-low-protected", "reason_codes": [],
    })
    post = make_event("event-bos-post", "STRUCTURAL_TRANSITION_SNAPSHOT", {
        "transition_snapshot_id": "snapshot-bos-post", "instrument": instrument, "timeframe": "H1",
        "structural_direction": "BULLISH", "as_of_time": "2026-11-22T11:00:00Z",
        "evaluation_cutoff": "2026-11-22T12:00:00Z", "transition_kind": "CONTINUATION",
        "source_break_event_ids": ["event-bos-break"], "previous_snapshot_id": "snapshot-bos-pre",
        "controlling_break_event_id": "event-bos-break", "directional_state_epoch_id": "direction-bos-1",
        "protection_epoch_id": "protection-bos-1", "active_protected_level_id": "swing-low-protected",
        "reason_codes": [],
    })
    bos = make_event("event-bos-role", "BOS_ROLE", {
        "bos_role_id": "bos-role-1", "direction": "BULLISH",
        "source_structural_break_event_id": "event-bos-break", "continuation_swing_id": "swing-high-cont",
        "pre_transition_snapshot_id": "snapshot-bos-pre", "accepted_transition_snapshot_id": "snapshot-bos-post",
        "break_candle_revision_id": "bos-candle", "evaluation_cutoff": "2026-11-22T12:00:00Z",
        "continuation_policy_ref": continuation_policy_ref,
        "protection_update_outcome": "NO_STRENGTHENING_PROTECTED_ANCHOR",
        "previous_protected_level_id": "swing-low-protected", "new_protected_level_id": None,
    })
    consumption = make_event("event-bos-consumption", "CONSUMPTION_RECORDED", {
        "consumption_record_id": "consumption-bos-1", "consumed_object_type": "SWING",
        "consumed_object_id": "swing-high-cont", "purpose": "CONTINUATION_BOS",
        "consuming_event_id": "event-bos-role", "policy_ref": continuation_policy_ref,
        "directional_state_epoch_id": "direction-bos-1", "event_time": "2026-11-22T12:00:00Z",
        "reason_code": "BOS_CONTINUATION_CONSUMPTION",
    })
    last_break_consumption = make_event("event-last-break-consumption", "CONSUMPTION_RECORDED", {
        "consumption_record_id": "consumption-last-break", "consumed_object_type": "SWING",
        "consumed_object_id": "swing-high-old", "purpose": "STRUCTURAL_BREAK_REFERENCE",
        "consuming_event_id": "event-last-break", "policy_ref": break_reference_policy_ref,
        "event_time": "2026-11-22T10:00:00Z", "reason_code": "RAW_BREAK_REFERENCE_CONSUMPTION",
    })
    bos_break_consumption = make_event("event-bos-break-consumption", "CONSUMPTION_RECORDED", {
        "consumption_record_id": "consumption-bos-break", "consumed_object_type": "SWING",
        "consumed_object_id": "swing-high-cont", "purpose": "STRUCTURAL_BREAK_REFERENCE",
        "consuming_event_id": "event-bos-break", "policy_ref": break_reference_policy_ref,
        "event_time": "2026-11-22T11:00:00Z", "reason_code": "RAW_BREAK_REFERENCE_CONSUMPTION",
    })
    for item, available in ((protected_low, "2026-11-22T09:15:00Z"),
                            (old_swing, "2026-11-22T09:50:00Z"),
                            (continuation_high, "2026-11-22T10:30:00Z"),
                            (last_break, "2026-11-22T10:05:00Z"),
                            (last_break_consumption, "2026-11-22T10:06:00Z"),
                            (bos_break, "2026-11-22T11:00:00Z"),
                            (bos_break_consumption, "2026-11-22T11:01:00Z"),
                            (pre, "2026-11-22T10:00:00Z"),
                            (post, "2026-11-22T11:00:00Z"),
                            (bos, "2026-11-22T12:00:00Z"),
                            (consumption, "2026-11-22T12:00:00Z")):
        item["envelope"]["availability_time"] = available
    bundle = empty_bundle()
    bundle["registry_artifacts"] = [break_reference_policy, continuation_policy]
    bundle["domain_events"] = [
        protected_low, old_swing, continuation_high, last_break, last_break_consumption,
        bos_break, bos_break_consumption, pre, post, bos, consumption,
    ]
    return bundle


def make_bos_protection_update_bundle(new_pivot_time="2026-11-22T10:40:00Z", new_confirmation_time="2026-11-22T10:50:00Z"):
    bundle = make_bos_event_bundle()
    post = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-bos-post")
    bos = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-bos-role")
    post["payload"]["active_protected_level_id"] = "swing-low-new"
    post["payload"]["protection_epoch_id"] = "protection-bos-2"
    bos["payload"]["protection_update_outcome"] = "PROTECTION_UPDATED"
    bos["payload"]["new_protected_level_id"] = "swing-low-new"
    new_swing = make_event("event-protected-low-new", "SWING_CONFIRMATION", {
        "swing_id": "swing-low-new", "swing_type": "SWING_LOW",
        "instrument": {"instrument_id": "instrument-1"}, "timeframe": "H1",
        "pivot_time": new_pivot_time, "confirmation_time": new_confirmation_time,
    })
    new_swing["envelope"]["availability_time"] = new_confirmation_time
    bundle["domain_events"].append(new_swing)
    return bundle


def make_mss_event_bundle():
    instrument = {"instrument_id": "instrument-1"}
    pre_snapshot = make_event("event-pre", "STRUCTURAL_TRANSITION_SNAPSHOT", {
        "transition_snapshot_id": "snapshot-pre", "instrument": instrument, "timeframe": "H1",
        "structural_direction": "BEARISH", "as_of_time": "2026-11-22T08:00:00Z",
        "evaluation_cutoff": "2026-11-22T09:00:00Z", "transition_kind": "INITIALIZATION",
        "source_break_event_ids": [], "directional_state_epoch_id": "direction-1",
        "protection_epoch_id": "protection-1", "active_protected_level_id": "swing-high-1",
        "reason_codes": [],
    })
    accepted_snapshot = make_event("event-accepted-snapshot", "STRUCTURAL_TRANSITION_SNAPSHOT", {
        "transition_snapshot_id": "snapshot-accepted", "instrument": instrument, "timeframe": "H1",
        "structural_direction": "BULLISH", "as_of_time": "2026-11-22T09:00:00Z",
        "evaluation_cutoff": "2026-11-22T09:00:00Z", "transition_kind": "REVERSAL",
        "source_break_event_ids": ["event-break"], "previous_snapshot_id": "snapshot-pre",
        "controlling_break_event_id": "event-break", "directional_state_epoch_id": "direction-2",
        "protection_epoch_id": "protection-2", "active_protected_level_id": "swing-low-1",
        "reason_codes": [],
    })
    swing_high = make_event("event-swing-high", "SWING_CONFIRMATION", {
        "swing_id": "swing-high-1", "swing_type": "SWING_HIGH", "instrument": instrument, "timeframe": "H1",
        "pivot_time": "2026-11-22T07:00:00Z", "confirmation_time": "2026-11-22T07:15:00Z",
    })
    swing_low = make_event("event-swing-low", "SWING_CONFIRMATION", {
        "swing_id": "swing-low-1", "swing_type": "SWING_LOW", "instrument": instrument, "timeframe": "H1",
        "pivot_time": "2026-11-22T08:00:00Z", "confirmation_time": "2026-11-22T08:15:00Z",
    })
    structural_break = make_event("event-break", "STRUCTURAL_BREAK", {
        "structural_break_id": "break-1", "instrument": instrument, "timeframe": "H1",
        "break_direction": "BULLISH", "source_level_id": "swing-high-1",
        "source_swing_id": "swing-high-1", "source_level_type": "SWING_HIGH",
        "break_candle_revision_id": "candle-break-1", "break_candle_close_time": "2026-11-22T08:30:00Z",
    })
    candidate = make_event("event-candidate", "MSS_CANDIDATE", {
        "mss_candidate_id": "mss-candidate-1", "direction": "BULLISH",
        "source_structural_break_event_id": "event-break", "protected_level_id": "swing-high-1",
        "protected_swing_id": "swing-high-1", "protection_epoch_id": "protection-1",
        "pre_transition_snapshot_id": "snapshot-pre", "break_candle_revision_id": "candle-break-1",
        "evaluation_cutoff": "2026-11-22T09:00:00Z",
    })
    accepted = make_event("event-mss-accepted", "MSS_ROLE_ACCEPTED", {
        "mss_role_id": "mss-role-1", "mss_candidate_id": "mss-candidate-1", "direction": "BULLISH",
        "source_structural_break_event_id": "event-break", "protected_level_id": "swing-high-1",
        "protected_swing_id": "swing-high-1", "protection_epoch_id": "protection-1",
        "pre_transition_snapshot_id": "snapshot-pre", "accepted_transition_snapshot_id": "snapshot-accepted",
        "break_candle_revision_id": "candle-break-1", "evaluation_cutoff": "2026-11-22T09:00:00Z",
    })
    mss_policy = {
        "artifact_type": "POLICY", "artifact_id": "mss-policy", "artifact_version": "1.0.0",
        "registry_hash_recipe_version": "1.0.0", "content_hash": "a" * 64,
        "effective_from": "2026-01-01T00:00:00Z",
        "artifact_body": {
            "policy_id": "mss-policy", "policy_version": "1.0.0",
            "policy_family": "PROTECTED_LEVEL_SELECTOR", "policy_schema_version": "1.0.0",
            "policy_body_schema_id": "qf-protected-level", "policy_body_schema_version": "1.0.0",
            "policy_body": {}, "dependency_refs": [],
        },
    }
    mss_policy_ref = {"policy_id": "mss-policy", "policy_version": "1.0.0"}
    break_reference_policy = {
        "artifact_type": "POLICY", "artifact_id": "mss-break-reference-policy", "artifact_version": "1.0.0",
        "registry_hash_recipe_version": "1.0.0", "content_hash": "b" * 64,
        "effective_from": "2026-01-01T00:00:00Z",
        "artifact_body": {
            "policy_id": "mss-break-reference-policy", "policy_version": "1.0.0",
            "policy_family": "BREAK_REFERENCE_SELECTOR", "policy_schema_version": "1.0.0",
            "policy_body_schema_id": "qf-break-reference", "policy_body_schema_version": "1.0.0",
            "policy_body": {}, "dependency_refs": [],
        },
    }
    break_reference_policy_ref = {"policy_id": "mss-break-reference-policy", "policy_version": "1.0.0"}
    candidate["payload"]["mss_policy_ref"] = copy.deepcopy(mss_policy_ref)
    accepted["payload"]["mss_policy_ref"] = copy.deepcopy(mss_policy_ref)
    consumption = make_event("event-mss-consumption", "CONSUMPTION_RECORDED", {
        "consumption_record_id": "consumption-mss-1",
        "consumed_object_type": "PROTECTED_LEVEL",
        "consumed_object_id": "swing-high-1",
        "purpose": "PROTECTED_LEVEL_REVERSAL",
        "consuming_event_id": "event-candidate",
        "policy_ref": mss_policy_ref,
        "directional_state_epoch_id": "direction-1",
        "protection_epoch_id": "protection-1",
        "event_time": "2026-11-22T09:00:00Z",
        "reason_code": "MSS_CANDIDATE_PROTECTED_LEVEL_CONSUMPTION",
    })
    break_consumption = make_event("event-break-consumption", "CONSUMPTION_RECORDED", {
        "consumption_record_id": "consumption-break-1", "consumed_object_type": "SWING",
        "consumed_object_id": "swing-high-1", "purpose": "STRUCTURAL_BREAK_REFERENCE",
        "consuming_event_id": "event-break", "policy_ref": break_reference_policy_ref,
        "event_time": "2026-11-22T08:30:00Z", "reason_code": "RAW_BREAK_REFERENCE_CONSUMPTION",
    })
    bundle = empty_bundle()
    bundle["registry_artifacts"] = [mss_policy, break_reference_policy]
    bundle["domain_events"] = [
        pre_snapshot, accepted_snapshot, swing_high, swing_low, structural_break,
        break_consumption, candidate, accepted, consumption,
    ]
    return bundle


class CorrectedManifestResolverTests(unittest.TestCase):
    def make_resolver(self, bundle=None):
        return CrossRecordResolver(bundle or empty_bundle(), {}, {})

    def _source_correction_event(self, event_id="event-correction-1", record_id="correction-1",
                                 dataset_lineage_id="parent-lineage", source_feed_id="feed-1",
                                 availability_time="2026-11-22T09:00:00Z",
                                 received_time="2026-11-22T08:59:00Z",
                                 availability_basis="OBSERVED_RECEIPT"):
        return {
            "envelope": {
                "event_id": event_id,
                "event_type": "SOURCE_CORRECTION",
                "dataset_lineage_id": dataset_lineage_id,
                "source_lineage_id": "source-lineage-1",
                "availability_basis": availability_basis,
                "availability_time": availability_time,
            },
            "payload": {
                "correction_record_id": record_id,
                "source_feed_id": source_feed_id,
                "correction_source_received_time": received_time,
            },
        }

    def test_corrected_manifest_parent_resolves_exact_identity_and_lineage(self):
        parent = {
            "manifest_id": "parent-manifest", "manifest_version": "1.0.0",
            "content_hash": "a" * 64, "dataset_lineage_id": "parent-lineage",
        }
        child = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "dataset_lineage_id": "child-lineage", "lineage_mode": "CORRECTED_DATASET",
            "parent_dataset_lineage_id": "parent-lineage",
            "parent_manifest_ref": {
                "manifest_id": "parent-manifest", "manifest_version": "1.0.0",
                "content_hash": "a" * 64,
            },
        }
        resolver = self.make_resolver()
        resolver.bundle["dataset_manifests"] = [parent, child]
        resolver.build_indexes()
        self.assertIs(resolver._resolve_manifest_parent(child, "/child"), parent)
        self.assertEqual(resolver.findings, [])

    def test_corrected_manifest_missing_parent_fails_closed(self):
        child = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "dataset_lineage_id": "child-lineage", "lineage_mode": "CORRECTED_DATASET",
            "parent_dataset_lineage_id": "parent-lineage",
            "parent_manifest_ref": {
                "manifest_id": "missing-parent", "manifest_version": "1.0.0",
                "content_hash": "a" * 64,
            },
        }
        resolver = self.make_resolver()
        resolver.bundle["dataset_manifests"] = [child]
        resolver.build_indexes()
        self.assertIsNone(resolver._resolve_manifest_parent(child, "/child"))
        self.assertIn("REFERENCE_NOT_FOUND", {item["code"] for item in resolver.findings})

    def test_corrected_manifest_parent_lineage_mismatch_is_rejected(self):
        parent = {
            "manifest_id": "parent-manifest", "manifest_version": "1.0.0",
            "content_hash": "a" * 64, "dataset_lineage_id": "actual-parent-lineage",
        }
        child = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "dataset_lineage_id": "child-lineage", "lineage_mode": "CORRECTED_DATASET",
            "parent_dataset_lineage_id": "declared-parent-lineage",
            "parent_manifest_ref": {
                "manifest_id": "parent-manifest", "manifest_version": "1.0.0",
                "content_hash": "a" * 64,
            },
        }
        resolver = self.make_resolver()
        resolver.bundle["dataset_manifests"] = [parent, child]
        resolver.build_indexes()
        resolver._resolve_manifest_parent(child, "/child")
        self.assertIn("MANIFEST_PARENT_LINEAGE_MISMATCH", {item["code"] for item in resolver.findings})

    def test_corrected_manifest_must_use_distinct_parent_lineage(self):
        parent = {
            "manifest_id": "parent-manifest", "manifest_version": "1.0.0",
            "content_hash": "a" * 64, "dataset_lineage_id": "same-lineage",
        }
        child = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "dataset_lineage_id": "same-lineage", "lineage_mode": "CORRECTED_DATASET",
            "parent_dataset_lineage_id": "same-lineage",
            "parent_manifest_ref": {
                "manifest_id": "parent-manifest", "manifest_version": "1.0.0",
                "content_hash": "a" * 64,
            },
        }
        resolver = self.make_resolver()
        resolver.bundle["dataset_manifests"] = [parent, child]
        resolver.build_indexes()
        resolver._resolve_manifest_parent(child, "/child")
        self.assertIn("CORRECTED_MANIFEST_LINEAGE_NOT_DISTINCT", {item["code"] for item in resolver.findings})

    def test_manifest_correction_reference_resolves_in_exact_parent_lineage(self):
        event = self._source_correction_event()
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolved = resolver._resolve_manifest_correction_set(manifest, "/child")
        self.assertEqual(resolved, {"event-correction-1"})
        self.assertEqual(resolver.findings, [])

    def test_manifest_correction_reference_rejects_wrong_record_type(self):
        event = self._source_correction_event()
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CANDLE_REVISION", "record_id": "correction-1"}],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        self.assertIn("MANIFEST_CORRECTION_REFERENCE_TYPE_INVALID", {item["code"] for item in resolver.findings})

    def test_manifest_correction_reference_missing_target_fails_closed(self):
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CORRECTION", "record_id": "missing-correction"}],
        }
        resolver = self.make_resolver()
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        self.assertIn("DOMAIN_EVENT_REFERENCE_NOT_RESOLVED", {item["code"] for item in resolver.findings})

    def test_manifest_correction_reference_rejects_source_feed_mismatch(self):
        event = self._source_correction_event(source_feed_id="different-feed")
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        self.assertIn("MANIFEST_CORRECTION_SOURCE_FEED_MISMATCH", {item["code"] for item in resolver.findings})

    def test_manifest_correction_reference_after_cutoff_fails_closed(self):
        event = self._source_correction_event(
            availability_time="2026-11-22T10:00:01Z",
            received_time="2026-11-22T10:00:00Z",
        )
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        self.assertIn("MANIFEST_CORRECTION_AFTER_CUTOFF", {item["code"] for item in resolver.findings})

    def test_manifest_correction_reference_requires_observed_receipt(self):
        event = self._source_correction_event(availability_basis="SIMULATED_BAR_CLOSE")
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        self.assertIn("MANIFEST_CORRECTION_AVAILABILITY_UNPROVEN", {item["code"] for item in resolver.findings})

    def test_manifest_correction_reference_rejects_duplicate_identity(self):
        event = self._source_correction_event()
        reference = {"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [reference, dict(reference)],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        self.assertIn("MANIFEST_CORRECTION_REFERENCE_DUPLICATE", {item["code"] for item in resolver.findings})

    def test_replay_correction_set_must_match_manifest_and_input_lineage(self):
        event = self._source_correction_event()
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}],
        }
        replay = {
            "replay_manifest_id": "replay-1",
            "input_dataset_lineage_ids": ["parent-lineage"],
            "correction_event_ids": ["event-correction-1"],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        resolver._validate_replay_correction_set(manifest, replay, "/replay")
        self.assertEqual(resolver.findings, [])

    def test_replay_correction_set_mismatch_is_rejected(self):
        event = self._source_correction_event()
        manifest = {
            "manifest_id": "child-manifest", "manifest_version": "1.0.0",
            "lineage_mode": "CORRECTED_DATASET", "dataset_lineage_id": "child-lineage",
            "parent_dataset_lineage_id": "parent-lineage", "source_feed_id": "feed-1",
            "evaluation_cutoff": "2026-11-22T10:00:00Z",
            "correction_set_refs": [{"record_type": "SOURCE_CORRECTION", "record_id": "correction-1"}],
        }
        replay = {
            "replay_manifest_id": "replay-1",
            "input_dataset_lineage_ids": ["different-input-lineage"],
            "correction_event_ids": ["event-correction-1", "unlisted-event"],
        }
        resolver = self.make_resolver()
        resolver.bundle["domain_events"] = [event]
        resolver.build_indexes()
        resolver._resolve_manifest_correction_set(manifest, "/child")
        resolver._validate_replay_correction_set(manifest, replay, "/replay")
        codes = {item["code"] for item in resolver.findings}
        self.assertIn("REPLAY_CORRECTION_EVENT_NOT_RESOLVED", codes)
        self.assertIn("REPLAY_MANIFEST_CORRECTION_SET_MISMATCH", codes)


    def test_corrected_manifest_parent_and_correction_set_resolve_end_to_end(self):
        bundle = build_bundle()
        parent_manifest = bundle["dataset_manifests"][0]
        child_manifest = copy.deepcopy(parent_manifest)
        child_manifest.update({
            "manifest_id": "manifest-corrected-test",
            "manifest_version": "1.0.0",
            "dataset_lineage_id": "dataset-lineage-corrected",
            "lineage_mode": "CORRECTED_DATASET",
            "parent_manifest_ref": {
                "manifest_id": parent_manifest["manifest_id"],
                "manifest_version": parent_manifest["manifest_version"],
                "content_hash": parent_manifest["content_hash"],
            },
            "parent_dataset_lineage_id": parent_manifest["dataset_lineage_id"],
            "correction_set_refs": [{
                "record_type": "SOURCE_CORRECTION",
                "record_id": "correction-record-test",
            }],
        })

        parent_index = bundle["source_revision_indexes"][0]
        child_index = copy.deepcopy(parent_index)
        child_index["index_id"] = "source-index-corrected-test"
        child_index["dataset_lineage_id"] = child_manifest["dataset_lineage_id"]
        child_index["content_hash"] = compute_record_content_hash("SOURCE_REVISION_INDEX", child_index)
        child_index_ref = {
            "index_id": child_index["index_id"],
            "index_version": child_index["index_version"],
            "hash_recipe_version": child_index["index_hash_recipe_version"],
            "content_hash": child_index["content_hash"],
        }
        child_manifest["source_revision_index_ref"] = copy.deepcopy(child_index_ref)

        parent_ledger = bundle["coverage_ledgers"][0]
        child_ledger = copy.deepcopy(parent_ledger)
        child_ledger["ledger_id"] = "coverage-ledger-corrected-test"
        child_ledger["content_hash"] = compute_record_content_hash("COVERAGE_LEDGER", child_ledger)
        child_ledger_ref = {
            "ledger_id": child_ledger["ledger_id"],
            "ledger_version": child_ledger["ledger_version"],
            "hash_recipe_version": child_ledger["ledger_hash_recipe_version"],
            "content_hash": child_ledger["content_hash"],
        }
        child_manifest["coverage_ledger_ref"] = copy.deepcopy(child_ledger_ref)
        for scope in child_manifest["coverage_scopes"]:
            scope["coverage_ledger_ref"] = copy.deepcopy(child_ledger_ref)
        child_manifest["content_hash"] = compute_record_content_hash("DATASET_MANIFEST", child_manifest)

        correction_event = copy.deepcopy(bundle["domain_events"][0])
        correction_event["envelope"]["event_type"] = "SOURCE_CORRECTION"
        correction_event["envelope"]["availability_basis"] = "OBSERVED_RECEIPT"
        correction_event["envelope"]["availability_time"] = "2026-11-20T00:05:00Z"
        correction_event["envelope"]["event_id"] = "pending-correction-event-id"
        correction_event["payload"] = {
            "correction_record_id": "correction-record-test",
            "source_feed_id": "feed-test",
            "instrument": copy.deepcopy(bundle["domain_events"][0]["payload"]["instrument"]),
            "timeframe": "M5",
            "bar_open_time": "2026-11-20T00:00:00Z",
            "original_revision_id": "revision-test",
            "corrected_revision_id": "revision-corrected-test",
            "original_content_hash": "a" * 64,
            "corrected_content_hash": "b" * 64,
            "correction_reason": "deterministic corrected fixture",
            "correction_source_received_time": "2026-11-20T00:05:00Z",
            "correction_provenance": {
                "source_feed_id": "feed-test",
                "provenance_reference": "fixture-source-receipt",
            },
        }
        correction_event["envelope"]["event_id"] = expected_event_id(correction_event)

        bundle["dataset_manifests"].append(child_manifest)
        bundle["source_revision_indexes"].append(child_index)
        bundle["coverage_ledgers"].append(child_ledger)
        bundle["domain_events"].append(correction_event)

        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
        resolver = CrossRecordResolver(bundle, evidence_schema, event_schema)
        resolver.validate_envelope()
        resolver.validate_records()
        resolver.validate_hashes()
        resolver.build_indexes()
        resolver.validate_dataset_manifests()

        codes = {item["code"] for item in resolver.findings}
        schema_hash_findings = [
            item for item in resolver.findings if item["stage"] in {"SCHEMA", "HASH"}
        ]
        self.assertEqual(schema_hash_findings, [], resolver.findings)
        self.assertNotIn("MANIFEST_PARENT_LINEAGE_MISMATCH", codes)
        self.assertNotIn("CORRECTED_MANIFEST_LINEAGE_NOT_DISTINCT", codes)
        self.assertNotIn("MANIFEST_CORRECTION_REFERENCE_TYPE_INVALID", codes)
        self.assertNotIn("MANIFEST_CORRECTION_AVAILABILITY_UNPROVEN", codes)
        self.assertNotIn("MANIFEST_CORRECTION_AFTER_CUTOFF", codes)
        self.assertEqual(
            resolver.manifest_correction_event_ids[("DATASET_MANIFEST", "manifest-corrected-test", "1.0.0")],
            {correction_event["envelope"]["event_id"]},
        )

class CrossRecordResolverDomainTests(unittest.TestCase):
    def make_resolver(self, bundle=None):
        return CrossRecordResolver(bundle or empty_bundle(), {}, {})

    def make_c1_c2_bundle(self, model_id, include_mss=False):
        bundle = build_model_qualified_bundle("B")
        qualification = bundle["model_qualifications"][0]
        qualification["model_id"] = model_id
        qualification["displacement_evidence_id"] = "displacement-c1c2"
        qualification["fvg_event_id"] = "fvg-c1c2"
        qualification["htf_bias_snapshot_id"] = "bias-h1-c1c2"
        if include_mss:
            qualification["mss_event_id"] = "event-mss-accepted-c2"
        else:
            qualification.pop("mss_event_id", None)

        cisd = bundle["cisd_events"][0]
        lineage_id = qualification["dataset_lineage_id"]
        instrument_id = cisd["instrument_id"]
        symbol = cisd["symbol"]
        timeframe = cisd["timeframe"]
        cutoff = qualification["evaluation_cutoff"]
        # H1 bias is a separate higher-timeframe observation, not the M5 CISD market time.
        as_of_time = "2026-11-22T08:00:00Z"

        displacement = {
            "evidence_id": "displacement-c1c2", "symbol": symbol, "timeframe": timeframe,
            "direction": "BULLISH", "qualified": True, "displacement_score": 1.0,
            "availability_time": "2026-11-22T08:30:00Z",
            "dataset_lineage_id": lineage_id, "instrument_id": instrument_id,
        }
        fvg = {
            "fvg_id": "fvg-c1c2", "symbol": symbol, "timeframe": timeframe,
            "direction": "BULLISH", "lifecycle_state": "ACTIVE",
            "availability_time": "2026-11-22T08:30:00Z",
            "dataset_lineage_id": lineage_id, "instrument_id": instrument_id,
        }
        bundle["displacement_evidence"] = [displacement]
        bundle["fvg_events"] = [fvg]

        h1_requested_scope = copy.deepcopy(bundle["validation_contexts"][0]["requested_scopes"][0])
        h1_requested_scope["timeframe"] = "H1"
        h1_requested_scope["market_time_start"] = "2026-11-22T00:00:00Z"
        h1_requested_scope["market_time_end"] = "2026-11-22T10:00:00Z"
        bundle["validation_contexts"][0]["requested_scopes"].append(copy.deepcopy(h1_requested_scope))
        bundle["validation_context_requests"][0]["requested_scopes"].append(copy.deepcopy(h1_requested_scope))
        h1_manifest_scope = copy.deepcopy(bundle["dataset_manifests"][0]["coverage_scopes"][0])
        h1_manifest_scope["timeframe"] = "H1"
        h1_manifest_scope["market_time_start"] = "2026-11-22T00:00:00Z"
        h1_manifest_scope["market_time_end"] = "2026-11-22T10:00:00Z"
        bundle["dataset_manifests"][0]["coverage_scopes"].append(h1_manifest_scope)

        pre_snapshot_id = "snapshot-h1-pre"
        accepted_snapshot_id = "snapshot-h1-accepted"
        bundle["domain_events"].extend([
            make_event("event-h1-pre", "STRUCTURAL_TRANSITION_SNAPSHOT", {
                "transition_snapshot_id": pre_snapshot_id,
                "instrument": {"instrument_id": instrument_id, "symbol": symbol},
                "timeframe": "H1", "structural_direction": "BEARISH",
                "as_of_time": "2026-11-22T07:00:00Z", "evaluation_cutoff": cutoff,
            }, lineage_id),
            make_event("event-h1-accepted", "STRUCTURAL_TRANSITION_SNAPSHOT", {
                "transition_snapshot_id": accepted_snapshot_id,
                "instrument": {"instrument_id": instrument_id, "symbol": symbol},
                "timeframe": "H1", "structural_direction": "BULLISH",
                "as_of_time": as_of_time, "evaluation_cutoff": cutoff,
            }, lineage_id),
        ])
        bundle["htf_bias_snapshots"] = [{
            "snapshot_id": "bias-h1-c1c2", "symbol": symbol, "timeframe": "H1",
            "state": "BULLISH", "as_of_time": as_of_time,
            "availability_time": "2026-11-22T09:00:00Z",
            "method": "CONFIRMED_MARKET_STRUCTURE",
            "dataset_lineage_id": lineage_id, "instrument_id": instrument_id,
            "structural_transition_snapshot_id": accepted_snapshot_id,
        }]
        if include_mss:
            bundle["domain_events"].append(make_event("event-mss-accepted-c2", "MSS_ROLE_ACCEPTED", {
                "direction": "BULLISH", "evaluation_cutoff": cutoff,
                "pre_transition_snapshot_id": pre_snapshot_id,
                "accepted_transition_snapshot_id": accepted_snapshot_id,
            }, lineage_id))
        return bundle

    def test_active_protected_level_resolves_to_exact_swing_alias(self):
        resolver = self.make_resolver(make_mss_event_bundle())
        resolver.build_indexes()
        result = resolver._validate_protected_swing("lineage-1", "instrument-1", "H1", "BEARISH",
            "swing-high-1", "protection-1", "2026-11-22T09:00:00Z", "/test/protected")
        self.assertIsNotNone(result)
        self.assertEqual(resolver.findings, [])

    def test_protected_level_rejects_wrong_swing_polarity(self):
        resolver = self.make_resolver(make_mss_event_bundle())
        resolver.build_indexes()
        resolver._validate_protected_swing("lineage-1", "instrument-1", "H1", "BULLISH",
            "swing-high-1", "protection-1", "2026-11-22T09:00:00Z", "/test/protected")
        self.assertIn("PROTECTED_SWING_POLARITY_MISMATCH", {item["code"] for item in resolver.findings})

    def test_bos_continuation_and_consumption_chain_passes(self):
        resolver = self.make_resolver(make_bos_event_bundle())
        resolver.build_indexes()
        resolver.validate_protected_levels()
        resolver.validate_bos_and_consumption()
        self.assertEqual(resolver.findings, [])

    def test_bos_protection_update_requires_post_continuation_swing_confirmed_before_break(self):
        resolver = self.make_resolver(make_bos_protection_update_bundle())
        resolver.build_indexes()
        resolver.validate_protected_levels()
        resolver.validate_bos_and_consumption()
        self.assertEqual(resolver.findings, [])

    def test_bos_protection_update_rejects_swing_pivot_before_continuation_pivot(self):
        resolver = self.make_resolver(make_bos_protection_update_bundle(
            new_pivot_time="2026-11-22T10:10:00Z", new_confirmation_time="2026-11-22T10:30:00Z"
        ))
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("BOS_PROTECTION_UPDATE_SWING_NOT_AFTER_CONTINUATION_PIVOT", {item["code"] for item in resolver.findings})

    def test_bos_protection_update_rejects_confirmation_after_break(self):
        resolver = self.make_resolver(make_bos_protection_update_bundle(
            new_pivot_time="2026-11-22T10:40:00Z", new_confirmation_time="2026-11-22T11:05:00Z"
        ))
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("BOS_PROTECTION_UPDATE_SWING_NOT_CONFIRMED_BEFORE_BREAK", {item["code"] for item in resolver.findings})

    def test_bos_rejects_continuation_swing_before_controlling_break(self):
        bundle = make_bos_event_bundle()
        continuation = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-continuation-high")
        continuation["payload"]["pivot_time"] = "2026-11-22T09:50:00Z"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("BOS_CONTINUATION_SWING_NOT_AFTER_CONTROLLING_BREAK", {item["code"] for item in resolver.findings})

    def test_bos_without_consumption_is_blocked(self):
        bundle = make_bos_event_bundle()
        bundle["domain_events"] = [
            event for event in bundle["domain_events"]
            if not (event["envelope"]["event_type"] == "CONSUMPTION_RECORDED"
                    and event["payload"].get("purpose") == "CONTINUATION_BOS")
        ]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("CONSUMER_MISSING_REQUIRED_CONSUMPTION", {item["code"] for item in resolver.findings})

    def test_accepted_mss_requires_exact_candidate_break_and_snapshot_chain(self):
        resolver = self.make_resolver(make_mss_event_bundle())
        resolver.build_indexes()
        resolver.validate_protected_levels()
        resolver.validate_bos_and_consumption()
        self.assertEqual(resolver.findings, [])

    def test_accepted_mss_rejects_protected_level_alias_mismatch(self):
        bundle = make_mss_event_bundle()
        accepted = next(
            event for event in bundle["domain_events"]
            if event["envelope"]["event_type"] == "MSS_ROLE_ACCEPTED"
        )
        accepted["payload"]["protected_level_id"] = "wrong-level"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_protected_levels()
        self.assertIn("MSS_PROTECTED_LEVEL_SWING_ALIAS_MISMATCH", {item["code"] for item in resolver.findings})

    def test_mss_without_protected_level_consumption_is_blocked(self):
        bundle = make_mss_event_bundle()
        bundle["domain_events"] = [
            event for event in bundle["domain_events"]
            if not (event["envelope"]["event_type"] == "CONSUMPTION_RECORDED"
                    and event["payload"].get("purpose") == "PROTECTED_LEVEL_REVERSAL")
        ]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("CONSUMER_MISSING_REQUIRED_CONSUMPTION", {item["code"] for item in resolver.findings})

    def test_duplicate_mss_consumption_in_same_protection_epoch_is_rejected(self):
        bundle = make_mss_event_bundle()
        duplicate = copy.deepcopy(bundle["domain_events"][-1])
        duplicate["envelope"]["event_id"] = "event-mss-consumption-duplicate"
        duplicate["payload"]["consumption_record_id"] = "consumption-mss-2"
        bundle["domain_events"].append(duplicate)
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        codes = {item["code"] for item in resolver.findings}
        self.assertIn("DUPLICATE_CONSUMPTION_IN_EPOCH", codes)
        self.assertIn("CONSUMER_CONSUMPTION_MULTIPLICITY_INVALID", codes)

    def test_h1_bias_requires_exact_structural_transition_projection(self):
        bundle = make_mss_event_bundle()
        bundle["htf_bias_snapshots"] = [{
            "snapshot_id": "bias-1", "symbol": "EURUSD", "timeframe": "H1", "state": "BULLISH",
            "as_of_time": "2026-11-22T09:00:00Z", "availability_time": "2026-11-22T09:00:00Z",
            "method": "CONFIRMED_MARKET_STRUCTURE", "dataset_lineage_id": "lineage-1",
            "instrument_id": "instrument-1", "structural_transition_snapshot_id": "snapshot-accepted",
        }]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        bias = resolver.index[("HTF_BIAS_SNAPSHOT", "bias-1", "")]
        h1_scope = {
            "source_feed_id": "feed-1", "instrument_id": "instrument-1", "timeframe": "H1",
            "market_time_start": "2026-11-22T08:00:00Z", "market_time_end": "2026-11-22T10:00:00Z",
            "interval_convention": "[start,end)",
        }
        manifest = {"coverage_scopes": [h1_scope]}
        self.assertIsNotNone(resolver._validate_h1_bias_projection(bias, "lineage-1", "instrument-1",
            "BULLISH", "2026-11-22T09:00:00Z", "2026-11-22T09:00:00Z",
            manifest, [h1_scope], "/test/bias"))
        self.assertEqual(resolver.findings, [])

    def test_legacy_strategy_evidence_without_lineage_is_not_qualified(self):
        record = {
            "event_id": "cisd-1", "symbol": "EURUSD", "timeframe": "M5", "direction": "BULLISH",
            "availability_time": "2026-11-22T08:00:00Z", "instrument_id": "instrument-1",
        }
        resolver = self.make_resolver()
        resolver.bundle["cisd_events"] = [record]
        resolver.build_indexes()
        qualification = {"dataset_lineage_id": "lineage-1", "parent_setup_id": "setup-1"}
        manifest = {"coverage_scopes": [{"instrument_id": "instrument-1", "timeframe": "M5"}]}
        symbols, instruments, timeframes = set(), set(), set()
        resolver._validate_model_evidence_record("CISD_EVENT", "cisd-1", qualification, manifest,
            "2026-11-22T09:00:00Z", "2026-11-22T08:30:00Z", "BULLISH",
            symbols, instruments, timeframes, None, "/test/cisd")
        self.assertIn("MODEL_EVIDENCE_LINEAGE_MISMATCH", {item["code"] for item in resolver.findings})

    def test_positive_end_to_end_context_bundle_passes(self):
        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
        report = CrossRecordResolver(build_bundle(), evidence_schema, event_schema).run()
        codes = [item["code"] for item in report["findings"]]
        self.assertEqual(report["overall_status"], "CROSS_RECORD_VALIDATION_PASSED", codes)
        self.assertEqual(report["summary_counts"]["errors"], 0, codes)
        self.assertEqual(report["summary_counts"]["blockers"], 0, codes)
        self.assertEqual(report["context_results"][0]["resolver_status"], "VALIDATION_CONTEXT_READY", codes)
        self.assertEqual(report["context_results"][0]["declared_status"], "VALIDATION_CONTEXT_READY", codes)

    def test_context_status_ignores_unrelated_bundle_findings(self):
        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
        resolver = CrossRecordResolver(build_bundle(), evidence_schema, event_schema)
        resolver.validate_envelope()
        resolver.validate_records()
        resolver.validate_hashes()
        resolver.build_indexes()
        resolver.validate_dataset_manifests()
        resolver.validate_source_evidence()
        resolver.add("TEST", "UNRELATED_RECORD_ERROR", "domain_events", "unrelated-event-id",
                     "/test/unrelated", "This finding is outside the context dependency closure.")
        resolver.validate_contexts()
        self.assertEqual(resolver.context_results[0]["resolver_status"], "VALIDATION_CONTEXT_READY")

    def test_context_status_includes_findings_on_referenced_manifest(self):
        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
        bundle = build_bundle()
        manifest_id = bundle["validation_contexts"][0]["dataset_manifest_ref"]["manifest_id"]
        resolver = CrossRecordResolver(bundle, evidence_schema, event_schema)
        resolver.validate_envelope()
        resolver.validate_records()
        resolver.validate_hashes()
        resolver.build_indexes()
        resolver.validate_dataset_manifests()
        resolver.validate_source_evidence()
        resolver.add("TEST", "REFERENCED_MANIFEST_ERROR", "DATASET_MANIFEST", manifest_id,
                     "/test/manifest", "A referenced immutable manifest has an integrity error.")
        resolver.validate_contexts()
        self.assertEqual(resolver.context_results[0]["resolver_status"], "VALIDATION_CONTEXT_INVALID")

    def test_qualification_evaluation_and_decision_availability_may_follow_cutoff(self):
        bundle = build_model_qualified_bundle("A")
        qualification = bundle["model_qualifications"][0]
        qualification["evaluation_time"] = "2026-11-22T10:01:00Z"
        qualification["availability_time"] = "2026-11-22T10:01:01Z"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertNotIn("QUALIFICATION_TIME_CUTOFF_INVALID", {item["code"] for item in resolver.findings})
        self.assertNotIn("QUALIFICATION_AVAILABILITY_PRECEDES_EVALUATION", {item["code"] for item in resolver.findings})
        self.assertEqual(resolver.qualification_results[0]["resolver_status"], "VERIFIED")

    def test_qualification_decision_availability_cannot_precede_evaluation(self):
        bundle = build_model_qualified_bundle("A")
        qualification = bundle["model_qualifications"][0]
        qualification["evaluation_time"] = "2026-11-22T09:00:02Z"
        qualification["availability_time"] = "2026-11-22T09:00:01Z"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertIn("QUALIFICATION_AVAILABILITY_PRECEDES_EVALUATION", {item["code"] for item in resolver.findings})

    def test_qualified_model_evidence_must_share_one_ltf_timeframe(self):
        bundle = build_model_qualified_bundle("B")
        qualification = bundle["model_qualifications"][0]
        bundle["sweep_events"][0]["timeframe"] = "M15"
        additional_scope = copy.deepcopy(bundle["dataset_manifests"][0]["coverage_scopes"][0])
        additional_scope["timeframe"] = "M15"
        bundle["dataset_manifests"][0]["coverage_scopes"].append(additional_scope)
        context = bundle["validation_contexts"][0]
        requested_scope = {
            key: additional_scope[key] for key in (
                "source_feed_id", "instrument_id", "timeframe", "market_time_start",
                "market_time_end", "interval_convention",
            )
        }
        context["requested_scopes"].append(requested_scope)
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertIn("MODEL_EVIDENCE_TIMEFRAME_MISMATCH", {item["code"] for item in resolver.findings})

    def test_qualified_model_evidence_outside_requested_scope_is_rejected(self):
        bundle = build_model_qualified_bundle("B")
        bundle["sweep_events"][0]["timeframe"] = "M15"
        qualification = bundle["model_qualifications"][0]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertIn("MODEL_EVIDENCE_OUTSIDE_REQUESTED_SCOPE", {item["code"] for item in resolver.findings})

    def test_cisd_confirmation_time_must_be_inside_requested_scope(self):
        bundle = build_model_qualified_bundle("A")
        bundle["cisd_events"][0]["confirmation_time"] = "2026-11-19T23:59:00Z"
        qualification = bundle["model_qualifications"][0]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertIn("MODEL_EVIDENCE_MARKET_TIME_OUTSIDE_REQUESTED_SCOPE", {item["code"] for item in resolver.findings})

    def test_h1_bias_requires_h1_requested_scope(self):
        bundle = make_mss_event_bundle()
        bias = {
            "snapshot_id": "bias-no-h1-scope", "symbol": "EURUSD", "timeframe": "H1",
            "state": "BULLISH", "as_of_time": "2026-11-22T09:00:00Z",
            "availability_time": "2026-11-22T09:00:00Z", "method": "CONFIRMED_MARKET_STRUCTURE",
            "dataset_lineage_id": "lineage-1", "instrument_id": "instrument-1",
            "structural_transition_snapshot_id": "snapshot-accepted",
        }
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        m5_scope = {
            "source_feed_id": "feed-1", "instrument_id": "instrument-1", "timeframe": "M5",
            "market_time_start": "2026-11-22T08:00:00Z", "market_time_end": "2026-11-22T10:00:00Z",
            "interval_convention": "[start,end)",
        }
        manifest = {"coverage_scopes": [m5_scope]}
        resolver._validate_h1_bias_projection(
            bias, "lineage-1", "instrument-1", "BULLISH",
            "2026-11-22T09:00:00Z", "2026-11-22T09:00:00Z",
            manifest, [m5_scope], "/test/bias",
        )
        codes = {item["code"] for item in resolver.findings}
        self.assertIn("H1_BIAS_OUTSIDE_MANIFEST_SCOPE", codes)
        self.assertIn("H1_BIAS_OUTSIDE_REQUESTED_SCOPE", codes)

    def test_model_c1_qualified_evidence_gate_passes_without_optional_mss(self):
        bundle = self.make_c1_c2_bundle("C1", include_mss=False)
        qualification = bundle["model_qualifications"][0]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertEqual(resolver.qualification_results[0]["resolver_status"], "VERIFIED")

    def test_model_c2_requires_exact_accepted_h1_mss_and_projection(self):
        bundle = self.make_c1_c2_bundle("C2", include_mss=True)
        qualification = bundle["model_qualifications"][0]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertEqual(resolver.qualification_results[0]["resolver_status"], "VERIFIED")

    def test_c1_optional_mss_reference_is_not_ignored_when_empty_or_wrong_type(self):
        empty_bundle_case = self.make_c1_c2_bundle("C1", include_mss=False)
        empty_bundle_case["model_qualifications"][0]["mss_event_id"] = ""
        empty_qualification = empty_bundle_case["model_qualifications"][0]
        empty_resolver = self.make_resolver(empty_bundle_case)
        empty_resolver.build_indexes()
        empty_resolver.context_results = [{
            "context_id": empty_qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        empty_resolver.validate_qualifications()
        self.assertIn("QUALIFICATION_MSS_EVENT_NOT_ACCEPTED", {item["code"] for item in empty_resolver.findings})

        wrong_type_bundle = self.make_c1_c2_bundle("C1", include_mss=False)
        wrong_type_bundle["model_qualifications"][0]["mss_event_id"] = "event-not-an-mss"
        lineage_id = wrong_type_bundle["model_qualifications"][0]["dataset_lineage_id"]
        wrong_type_bundle["domain_events"].append(make_event("event-not-an-mss", "BOS_ROLE", {}, lineage_id))
        wrong_qualification = wrong_type_bundle["model_qualifications"][0]
        wrong_type_resolver = self.make_resolver(wrong_type_bundle)
        wrong_type_resolver.build_indexes()
        wrong_type_resolver.context_results = [{
            "context_id": wrong_qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        wrong_type_resolver.validate_qualifications()
        self.assertIn("QUALIFICATION_MSS_EVENT_NOT_ACCEPTED", {item["code"] for item in wrong_type_resolver.findings})

    def test_model_c2_without_mss_reference_is_blocked(self):
        bundle = self.make_c1_c2_bundle("C2", include_mss=True)
        qualification = bundle["model_qualifications"][0]
        qualification.pop("mss_event_id", None)
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.context_results = [{
            "context_id": qualification["validation_context_ref"]["context_id"],
            "resolver_status": "VALIDATION_CONTEXT_READY",
        }]
        resolver.validate_qualifications()
        self.assertIn("QUALIFICATION_MSS_EVENT_NOT_ACCEPTED", {item["code"] for item in resolver.findings})

    def test_model_a_and_b_qualified_evidence_gates_pass_end_to_end(self):
        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
        for model_id in ("A", "B"):
            with self.subTest(model_id=model_id):
                report = CrossRecordResolver(build_model_qualified_bundle(model_id), evidence_schema, event_schema).run()
                codes = [item["code"] for item in report["findings"]]
                self.assertEqual(report["overall_status"], "CROSS_RECORD_VALIDATION_PASSED", codes)
                self.assertEqual(report["summary_counts"]["errors"], 0, codes)
                self.assertEqual(report["summary_counts"]["blockers"], 0, codes)
                self.assertEqual(report["qualification_results"][0]["model_id"], model_id)
                self.assertEqual(report["qualification_results"][0]["resolver_status"], "VERIFIED", codes)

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


    def test_protected_level_consumption_is_owned_by_mss_candidate(self):
        bundle = make_mss_event_bundle()
        consumption = next(event for event in bundle["domain_events"]
                           if event["envelope"]["event_type"] == "CONSUMPTION_RECORDED"
                           and event["payload"]["purpose"] == "PROTECTED_LEVEL_REVERSAL")
        self.assertEqual(consumption["payload"]["consuming_event_id"], "event-candidate")
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_protected_levels()
        resolver.validate_bos_and_consumption()
        self.assertEqual(resolver.findings, [])

    def test_pending_mss_candidate_consumes_protection_without_accepted_role(self):
        bundle = make_mss_event_bundle()
        bundle["domain_events"] = [
            event for event in bundle["domain_events"]
            if event["envelope"]["event_type"] != "MSS_ROLE_ACCEPTED"
            and event["payload"].get("transition_snapshot_id") != "snapshot-accepted"
        ]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_protected_levels()
        resolver.validate_bos_and_consumption()
        self.assertEqual(resolver.findings, [])

    def test_accepted_mss_cannot_be_the_protected_level_consumption_consumer(self):
        bundle = make_mss_event_bundle()
        consumption = next(event for event in bundle["domain_events"]
                           if event["envelope"]["event_type"] == "CONSUMPTION_RECORDED"
                           and event["payload"]["purpose"] == "PROTECTED_LEVEL_REVERSAL")
        consumption["payload"]["consuming_event_id"] = "event-mss-accepted"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        codes = {item["code"] for item in resolver.findings}
        self.assertIn("CONSUMING_EVENT_TYPE_MISMATCH", codes)
        self.assertIn("CONSUMER_MISSING_REQUIRED_CONSUMPTION", codes)

    def test_raw_structural_break_requires_reference_consumption(self):
        bundle = make_bos_event_bundle()
        bundle["domain_events"] = [
            event for event in bundle["domain_events"]
            if not (event["envelope"]["event_type"] == "CONSUMPTION_RECORDED"
                    and event["payload"]["purpose"] == "STRUCTURAL_BREAK_REFERENCE")
        ]
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        missing = [item for item in resolver.findings
                   if item["code"] == "CONSUMER_MISSING_REQUIRED_CONSUMPTION"]
        self.assertEqual(len(missing), 2)

    def test_raw_break_consumption_can_be_available_after_market_bar_close(self):
        resolver = self.make_resolver(make_bos_event_bundle())
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertEqual(resolver.findings, [])

    def test_consumption_uniqueness_is_isolated_by_dataset_lineage(self):
        bundle = make_bos_event_bundle()
        original_swing = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-old-swing")
        original_break = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-last-break")
        original_consumption = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-last-break-consumption")
        second_swing = copy.deepcopy(original_swing)
        second_swing["envelope"]["event_id"] = "event-old-swing-lineage-2"
        second_swing["envelope"]["dataset_lineage_id"] = "lineage-2"
        second_break = copy.deepcopy(original_break)
        second_break["envelope"]["event_id"] = "event-last-break-lineage-2"
        second_break["envelope"]["dataset_lineage_id"] = "lineage-2"
        second_break["payload"]["structural_break_id"] = "last-break-lineage-2"
        second_consumption = copy.deepcopy(original_consumption)
        second_consumption["envelope"]["event_id"] = "event-last-break-consumption-lineage-2"
        second_consumption["envelope"]["dataset_lineage_id"] = "lineage-2"
        second_consumption["payload"]["consumption_record_id"] = "consumption-last-break-lineage-2"
        second_consumption["payload"]["consuming_event_id"] = "event-last-break-lineage-2"
        bundle["domain_events"].extend([second_swing, second_break, second_consumption])
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertNotIn("DUPLICATE_CONSUMPTION_IN_EPOCH", {item["code"] for item in resolver.findings})

    def test_raw_break_reference_uniqueness_ignores_directional_epoch(self):
        bundle = make_bos_event_bundle()
        first_consumption = next(event for event in bundle["domain_events"]
                                 if event["envelope"]["event_id"] == "event-last-break-consumption")
        first_consumption["payload"]["directional_state_epoch_id"] = "epoch-A"
        first_break = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-last-break")
        second_break = copy.deepcopy(first_break)
        second_break["envelope"]["event_id"] = "event-last-break-duplicate"
        second_break["payload"]["structural_break_id"] = "last-break-duplicate"
        second_break["payload"]["break_candle_revision_id"] = "last-break-candle-duplicate"
        second_break["payload"]["break_candle_close_time"] = "2026-11-22T10:30:00Z"
        second_break["envelope"]["availability_time"] = "2026-11-22T10:35:00Z"
        second_consumption = copy.deepcopy(first_consumption)
        second_consumption["envelope"]["event_id"] = "event-last-break-consumption-duplicate"
        second_consumption["envelope"]["availability_time"] = "2026-11-22T10:36:00Z"
        second_consumption["payload"]["consumption_record_id"] = "consumption-last-break-duplicate"
        second_consumption["payload"]["consuming_event_id"] = "event-last-break-duplicate"
        second_consumption["payload"]["directional_state_epoch_id"] = "epoch-B"
        second_consumption["payload"]["event_time"] = "2026-11-22T10:30:00Z"
        bundle["domain_events"].extend([second_break, second_consumption])
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("DUPLICATE_CONSUMPTION_IN_EPOCH", {item["code"] for item in resolver.findings})

    def test_consumption_requires_purpose_specific_policy_family(self):
        bundle = make_bos_event_bundle()
        record = next(event for event in bundle["domain_events"]
                      if event["envelope"]["event_id"] == "event-bos-consumption")
        record["payload"]["policy_ref"] = {
            "policy_id": "break-reference-policy", "policy_version": "1.0.0",
        }
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("POLICY_FAMILY_MISMATCH", {item["code"] for item in resolver.findings})

    def test_consumption_availability_cannot_precede_consumer_availability(self):
        bundle = make_bos_event_bundle()
        record = next(event for event in bundle["domain_events"]
                      if event["envelope"]["event_id"] == "event-last-break-consumption")
        record["envelope"]["availability_time"] = "2026-11-22T10:04:00Z"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("CONSUMPTION_AVAILABILITY_PRECEDES_CONSUMER", {item["code"] for item in resolver.findings})

    def test_raw_break_event_cannot_be_available_before_bar_close(self):
        bundle = make_bos_event_bundle()
        raw_break = next(event for event in bundle["domain_events"]
                         if event["envelope"]["event_id"] == "event-last-break")
        raw_break["envelope"]["availability_time"] = "2026-11-22T09:55:00Z"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("RAW_BREAK_AVAILABLE_BEFORE_BAR_CLOSE", {item["code"] for item in resolver.findings})

    def test_raw_break_rejects_wrong_source_swing_polarity(self):
        bundle = make_bos_event_bundle()
        swing = next(event for event in bundle["domain_events"]
                     if event["envelope"]["event_id"] == "event-old-swing")
        swing["payload"]["swing_type"] = "SWING_LOW"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("BREAK_REFERENCE_SWING_POLARITY_MISMATCH", {item["code"] for item in resolver.findings})

    def test_raw_break_rejects_swing_confirmed_after_break_close(self):
        bundle = make_bos_event_bundle()
        swing = next(event for event in bundle["domain_events"] if event["envelope"]["event_id"] == "event-old-swing")
        swing["payload"]["confirmation_time"] = "2026-11-22T10:01:00Z"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_bos_and_consumption()
        self.assertIn("BREAK_REFERENCE_SWING_NOT_CONFIRMED_BY_BREAK", {item["code"] for item in resolver.findings})


    def test_pending_mss_candidate_requires_exact_source_break(self):
        bundle = make_mss_event_bundle()
        candidate = next(event for event in bundle["domain_events"]
                         if event["envelope"]["event_type"] == "MSS_CANDIDATE")
        candidate["payload"]["source_structural_break_event_id"] = "missing-break"
        resolver = self.make_resolver(bundle)
        resolver.build_indexes()
        resolver.validate_protected_levels()
        self.assertIn("MSS_SOURCE_BREAK_NOT_RESOLVED", {item["code"] for item in resolver.findings})


    def test_exact_duplicate_context_delivery_is_idempotent_for_request_use_count(self):
        bundle = build_model_qualified_bundle("A")
        bundle["validation_contexts"].append(copy.deepcopy(bundle["validation_contexts"][0]))
        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
        report = CrossRecordResolver(bundle, evidence_schema, event_schema).run()
        codes = {item["code"] for item in report["findings"]}
        self.assertNotIn("CONTEXT_REQUEST_USE_COUNT_INVALID", codes)
        self.assertEqual(len(report["context_results"]), 1)
        self.assertEqual(report["context_results"][0]["resolver_status"], "VALIDATION_CONTEXT_READY")

    def test_event_plane_findings_are_included_before_context_readiness_is_finalized(self):
        bundle = build_model_qualified_bundle("A")
        source_event_id = bundle["domain_events"][0]["envelope"]["event_id"]
        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))

        class EventFindingResolver(CrossRecordResolver):
            def validate_protected_levels(self):
                self.add(
                    "PROTECTED", "TEST_LATE_EVENT_PLANE_ERROR", "domain_events",
                    source_event_id, "/test/event-plane",
                    "Synthetic event-plane finding used to verify Context dependency closure.",
                )
                super().validate_protected_levels()

        report = EventFindingResolver(bundle, evidence_schema, event_schema).run()
        self.assertEqual(report["context_results"][0]["resolver_status"], "VALIDATION_CONTEXT_INVALID")
        self.assertIn("TEST_LATE_EVENT_PLANE_ERROR", {item["code"] for item in report["findings"]})

    def test_qualified_model_requires_one_pinned_source_event_bundle(self):
        bundle = build_model_qualified_bundle("A")
        request = bundle["validation_context_requests"][0]
        request["source_event_bundle_refs"] = []
        request["content_hash"] = compute_record_content_hash("VALIDATION_CONTEXT_REQUEST", request)
        base = Path(__file__).resolve().parent
        evidence_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8"))
        event_schema = json.loads((base.parent.parent / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
        report = CrossRecordResolver(bundle, evidence_schema, event_schema).run()
        self.assertEqual(report["context_results"][0]["resolver_status"], "VALIDATION_CONTEXT_READY")
        self.assertEqual(report["qualification_results"][0]["resolver_status"], "BLOCKED")
        self.assertIn("QUALIFICATION_SOURCE_EVENT_BUNDLE_REQUIRED", {item["code"] for item in report["findings"]})
        self.assertEqual(report["overall_status"], "CROSS_RECORD_VALIDATION_BLOCKED")


    def test_context_dependency_scope_collects_payload_identity_references(self):
        bundle = empty_bundle()
        bundle["domain_events"] = [{
            "envelope": {"event_id": "event-root-1"},
            "payload": {
                "transition_snapshot_id": "snapshot-1",
                "structural_transition_snapshot_id": "snapshot-2",
                "active_protected_level_id": "swing-active",
                "protected_level_id": "swing-protected",
                "protected_swing_id": "swing-protected",
                "continuation_swing_id": "swing-continuation",
                "source_swing_id": "swing-source",
                "source_level_id": "swing-source",
                "pre_transition_snapshot_id": "snapshot-pre",
                "accepted_transition_snapshot_id": "snapshot-accepted",
                "previous_snapshot_id": "snapshot-previous",
                "controlling_break_event_id": "event-break",
                "consuming_event_id": "event-consumer",
                "consumed_object_id": "object-consumed",
                "source_structural_break_event_id": "event-structural-break",
                "source_break_event_ids": ["event-break-a", "event-break-b"],
                "break_candle_revision_id": "revision-break",
                "candle_revision_id": "revision-1",
                "source_candle_revision_id": "revision-2",
                "mss_event_id": "event-mss",
                "sweep_event_id": "sweep-1",
                "displacement_evidence_id": "displacement-1",
                "fvg_event_id": "fvg-1",
                "htf_bias_snapshot_id": "bias-1",
                "lifecycle_transition_id": "lifecycle-1",
                "lifecycle_event_id": "event-lifecycle",
                "correction_event_ids": ["event-correction-1", "event-correction-2"],
                "candidate_id": "candidate-1",
                "expected_slot_id": "slot-1",
                "coverage_scope_id": "scope-1",
            },
        }]
        request = {"source_event_bundle_refs": [{"bundle_id": bundle["bundle_id"]}]}
        identifiers = self.make_resolver(bundle)._context_dependency_ids({}, request, {})
        expected = {
            "event-root-1", "snapshot-1", "snapshot-2", "swing-active", "swing-protected",
            "swing-continuation", "swing-source", "snapshot-pre", "snapshot-accepted",
            "snapshot-previous", "event-break", "event-consumer", "object-consumed",
            "event-structural-break", "event-break-a", "event-break-b", "revision-break",
            "revision-1", "revision-2", "event-mss", "sweep-1", "displacement-1",
            "fvg-1", "bias-1", "lifecycle-1", "event-lifecycle",
            "event-correction-1", "event-correction-2", "candidate-1", "slot-1", "scope-1",
        }
        self.assertTrue(expected.issubset(identifiers), sorted(expected - identifiers))


if __name__ == "__main__":
    unittest.main()
