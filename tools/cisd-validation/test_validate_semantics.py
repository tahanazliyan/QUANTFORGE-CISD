"""Unit tests for the RP-07 Phase 4E cross-record semantic validator."""
import copy
import json
import unittest
from pathlib import Path

import validate_semantics as module


ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8"))
BUNDLE = json.loads((Path(__file__).resolve().parent / "semantic_smoke_bundle.json").read_text(encoding="utf-8"))


def validate(bundle):
    return module.SemanticValidator(bundle, SCHEMA).run()


def make_edge(event_id, edge_id, upstream, downstream, timestamp="2026-11-21T10:06:40Z"):
    ds = "dataset-semantic-positive-001"
    return {
        "envelope": {
            "event_id": event_id,
            "event_type": "DEPENDENCY_EDGE_RECORDED",
            "identity_recipe_version": "1.0.0",
            "schema_version": "1.0.0",
            "semantic_contract_id": "QF-CISD-RP07-PHASE-4E-001",
            "semantic_contract_version": "0.1.0",
            "producer_id": "quantforge.semantic-test",
            "producer_version": "0.1.0",
            "recorded_at": timestamp,
            "availability_time": timestamp,
            "availability_basis": "OBSERVED_RECEIPT",
            "source_lineage_id": "source-lineage-semantic-001",
            "dataset_lineage_id": ds
        },
        "payload": {
            "dependency_edge_id": edge_id,
            "upstream_ref": upstream,
            "downstream_ref": downstream,
            "dependency_policy_ref": {"policy_id": "cycle-test", "policy_version": "1.0.0"},
            "edge_recorded_at": timestamp,
            "dependency_role": "TEST_EDGE",
            "reason_code": "SEMANTIC_CYCLE_PROBE"
        }
    }


class SemanticValidatorTests(unittest.TestCase):
    def setUp(self):
        self.bundle = copy.deepcopy(BUNDLE)

    def test_coherent_positive_bundle_passes(self):
        report = validate(self.bundle)
        self.assertEqual(report["status"], "SEMANTIC_VALIDATION_PASSED", report["findings"])
        self.assertEqual(report["finding_count"], 0)

    def test_missing_typed_reference_fails_closed(self):
        lifecycle = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "LIFECYCLE_TRANSITION")
        lifecycle["payload"]["subject_ref"]["record_id"] = "missing-candle"
        report = validate(self.bundle)
        self.assertIn("REFERENCE_NOT_FOUND", {f["code"] for f in report["findings"]})

    def test_unknown_availability_cannot_support_eligibility(self):
        source = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "SOURCE_CANDLE_REVISION")
        source["envelope"]["availability_basis"] = "UNKNOWN"
        source["envelope"].pop("availability_time", None)
        report = validate(self.bundle)
        self.assertIn("UNKNOWN_AVAILABILITY_USED", {f["code"] for f in report["findings"]})

    def test_dependency_cycle_is_detected(self):
        reverse = make_edge(
            "evt-edge-reverse-001", "edge-reverse-001",
            {"record_type": "LIFECYCLE_TRANSITION", "record_id": "lifecycle-001"},
            {"record_type": "SOURCE_CANDLE_REVISION", "record_id": "candle-rev-001"}
        )
        self.bundle["events"].append(reverse)
        report = validate(self.bundle)
        self.assertIn("DEPENDENCY_CYCLE", {f["code"] for f in report["findings"]})

    def test_eligible_with_stale_freshness_is_rejected(self):
        freshness = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "FRESHNESS_ASSESSMENT")
        freshness["payload"]["freshness_state"] = "STALE"
        report = validate(self.bundle)
        self.assertIn("ELIGIBLE_WITH_INVALID_EVIDENCE", {f["code"] for f in report["findings"]})

    def test_lifecycle_predecessor_state_mismatch_is_rejected(self):
        original = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "LIFECYCLE_TRANSITION")
        second = copy.deepcopy(original)
        second["envelope"]["event_id"] = "evt-lifecycle-002"
        second["envelope"]["recorded_at"] = "2026-11-21T10:11:00Z"
        second["envelope"]["availability_time"] = "2026-11-21T10:11:00Z"
        second["payload"]["lifecycle_record_id"] = "lifecycle-002"
        second["payload"]["from_state"] = "CANDIDATE"
        second["payload"]["predecessor_lifecycle_record_id"] = "lifecycle-001"
        second["payload"]["transition_time"] = "2026-11-21T10:10:00Z"
        self.bundle["events"].append(second)
        report = validate(self.bundle)
        self.assertIn("LIFECYCLE_PREDECESSOR_MISMATCH", {f["code"] for f in report["findings"]})

    def test_duplicate_domain_record_identity_is_rejected(self):
        original = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "LIFECYCLE_TRANSITION")
        duplicate = copy.deepcopy(original)
        duplicate["envelope"]["event_id"] = "evt-lifecycle-duplicate"
        duplicate["envelope"]["recorded_at"] = "2026-11-21T10:12:00Z"
        self.bundle["events"].append(duplicate)
        report = validate(self.bundle)
        self.assertIn("DUPLICATE_DOMAIN_RECORD_ID_CONFLICT", {f["code"] for f in report["findings"]})

    def test_replay_output_lineage_must_match_envelope(self):
        replay = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "REPLAY_MANIFEST")
        replay["payload"]["output_dataset_lineage_id"] = "dataset-other-output"
        report = validate(self.bundle)
        self.assertIn("REPLAY_MANIFEST_MISMATCH", {f["code"] for f in report["findings"]})

    def test_exact_duplicate_event_delivery_is_idempotent(self):
        self.bundle["events"].append(copy.deepcopy(self.bundle["events"][0]))
        report = validate(self.bundle)
        self.assertEqual(report["status"], "SEMANTIC_VALIDATION_PASSED", report["findings"])

    def test_same_event_id_with_changed_content_is_rejected(self):
        duplicate = copy.deepcopy(self.bundle["events"][0])
        duplicate["payload"]["content_hash"] = "b" * 64
        self.bundle["events"].append(duplicate)
        report = validate(self.bundle)
        self.assertIn("DUPLICATE_EVENT_ID_CONFLICT", {f["code"] for f in report["findings"]})

    def test_cross_dataset_typed_reference_is_rejected(self):
        lifecycle = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "LIFECYCLE_TRANSITION")
        lifecycle["envelope"]["dataset_lineage_id"] = "dataset-other-001"
        report = validate(self.bundle)
        self.assertIn("CROSS_DATASET_REFERENCE", {f["code"] for f in report["findings"]})

    def test_typed_reference_mismatch_is_rejected(self):
        lifecycle = next(e for e in self.bundle["events"] if e["envelope"]["event_type"] == "LIFECYCLE_TRANSITION")
        lifecycle["payload"]["subject_ref"]["record_type"] = "SWING_CONFIRMATION"
        report = validate(self.bundle)
        self.assertIn("REFERENCE_TYPE_MISMATCH", {f["code"] for f in report["findings"]})

    def test_finding_order_is_deterministic(self):
        self.bundle["events"].append(copy.deepcopy(self.bundle["events"][1]))
        first = validate(self.bundle)
        second = validate(self.bundle)
        self.assertEqual(first["findings"], second["findings"])


if __name__ == "__main__":
    unittest.main()
