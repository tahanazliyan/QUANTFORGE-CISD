"""Phase 5B-5 C1/C2 end-to-end positive and adversarial validation tests."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from build_c1_c2_e2e_smoke_bundle import build_c1_c2_bundle, _refresh_source_event_bundle
from build_cross_record_ready_smoke_bundle import _seal
from cross_record_resolver import CrossRecordResolver
from identity_contract import expected_event_id


class Phase5B5C1C2EndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = Path(__file__).resolve().parent
        schema_dir = base.parent.parent / "docs" / "04_SCHEMAS"
        cls.evidence_schema = json.loads(
            (schema_dir / "RP07_EVIDENCE_ARTIFACTS.schema.json").read_text(encoding="utf-8")
        )
        cls.event_schema = json.loads(
            (schema_dir / "CISD_EVENT_CONTRACTS.schema.json").read_text(encoding="utf-8")
        )

    def run_bundle(self, bundle):
        return CrossRecordResolver(bundle, self.evidence_schema, self.event_schema).run()

    @staticmethod
    def reseal_qualification(bundle):
        _seal("MODEL_QUALIFICATION", bundle["model_qualifications"][0])

    @staticmethod
    def refresh_source_bundle(bundle):
        request = bundle["validation_context_requests"][0]
        request["source_event_bundle_refs"] = [_refresh_source_event_bundle(bundle)]
        _seal("VALIDATION_CONTEXT_REQUEST", request)

    def assert_not_verified(self, report):
        self.assertFalse(
            any(item.get("resolver_status") == "VERIFIED" for item in report["qualification_results"]),
            report,
        )

    def test_c1_full_resolver_run_verifies_without_mss_reference(self):
        bundle = build_c1_c2_bundle("C1")
        self.assertNotIn("mss_event_id", bundle["model_qualifications"][0])
        report = self.run_bundle(bundle)
        codes = [item["code"] for item in report["findings"]]
        self.assertEqual(report["overall_status"], "CROSS_RECORD_VALIDATION_PASSED", codes)
        self.assertEqual(report["summary_counts"]["errors"], 0, codes)
        self.assertEqual(report["summary_counts"]["blockers"], 0, codes)
        self.assertEqual(report["qualification_results"][0]["resolver_status"], "VERIFIED", codes)

    def test_c2_full_resolver_run_verifies_with_exact_accepted_h1_mss(self):
        bundle = build_c1_c2_bundle("C2")
        report = self.run_bundle(bundle)
        codes = [item["code"] for item in report["findings"]]
        self.assertEqual(report["overall_status"], "CROSS_RECORD_VALIDATION_PASSED", codes)
        self.assertEqual(report["summary_counts"]["errors"], 0, codes)
        self.assertEqual(report["summary_counts"]["blockers"], 0, codes)
        self.assertEqual(report["qualification_results"][0]["resolver_status"], "VERIFIED", codes)

    def test_c1_rejects_unqualified_displacement_end_to_end(self):
        bundle = build_c1_c2_bundle("C1")
        bundle["displacement_evidence"][0]["qualified"] = False
        self.refresh_source_bundle(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        self.assertIn("DISPLACEMENT_NOT_QUALIFIED", {item["code"] for item in report["findings"]})

    def test_c1_rejects_inactive_fvg_end_to_end(self):
        bundle = build_c1_c2_bundle("C1")
        bundle["fvg_events"][0]["lifecycle_state"] = "MITIGATED"
        self.refresh_source_bundle(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        self.assertIn("FVG_NOT_ACTIVE", {item["code"] for item in report["findings"]})

    def test_c1_rejects_h1_bias_not_aligned_with_transition(self):
        bundle = build_c1_c2_bundle("C1")
        bundle["htf_bias_snapshots"][0]["state"] = "BEARISH"
        self.refresh_source_bundle(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        codes = {item["code"] for item in report["findings"]}
        self.assertTrue(
            {"H1_BIAS_NOT_ELIGIBLE", "H1_BIAS_TRANSITION_STATE_MISMATCH"} & codes,
            sorted(codes),
        )

    def test_c1_optional_mss_does_not_accept_candidate_event(self):
        bundle = build_c1_c2_bundle("C2")
        bundle["model_qualifications"][0]["model_id"] = "C1"
        candidate = next(
            event for event in bundle["domain_events"]
            if event["envelope"]["event_type"] == "MSS_CANDIDATE"
        )
        bundle["model_qualifications"][0]["mss_event_id"] = candidate["envelope"]["event_id"]
        self.reseal_qualification(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        self.assertIn("QUALIFICATION_MSS_EVENT_NOT_ACCEPTED", {item["code"] for item in report["findings"]})

    def test_c2_rejects_missing_mss_reference(self):
        bundle = build_c1_c2_bundle("C2")
        bundle["model_qualifications"][0].pop("mss_event_id", None)
        self.reseal_qualification(bundle)
        report = self.run_bundle(bundle)
        self.assertNotEqual(report["overall_status"], "CROSS_RECORD_VALIDATION_PASSED")
        self.assert_not_verified(report)

    def test_c2_rejects_candidate_instead_of_accepted_mss(self):
        bundle = build_c1_c2_bundle("C2")
        candidate = next(
            event for event in bundle["domain_events"]
            if event["envelope"]["event_type"] == "MSS_CANDIDATE"
        )
        bundle["model_qualifications"][0]["mss_event_id"] = candidate["envelope"]["event_id"]
        self.reseal_qualification(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        self.assertIn("QUALIFICATION_MSS_EVENT_NOT_ACCEPTED", {item["code"] for item in report["findings"]})

    def test_c2_rejects_mss_linked_to_a_different_h1_transition(self):
        bundle = build_c1_c2_bundle("C2")
        accepted = next(
            event for event in bundle["domain_events"]
            if event["envelope"]["event_type"] == "MSS_ROLE_ACCEPTED"
        )
        accepted["payload"]["accepted_transition_snapshot_id"] = "snapshot-h1-pre"
        accepted["envelope"]["event_id"] = expected_event_id(accepted)
        bundle["model_qualifications"][0]["mss_event_id"] = accepted["envelope"]["event_id"]
        self.reseal_qualification(bundle)
        self.refresh_source_bundle(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        codes = {item["code"] for item in report["findings"]}
        self.assertTrue(
            {"QUALIFICATION_MSS_H1_TRANSITION_MISMATCH", "MSS_ACCEPTED_TRANSITION_MISMATCH"} & codes,
            sorted(codes),
        )

    def test_c2_rejects_mss_available_after_qualification_cutoff(self):
        bundle = build_c1_c2_bundle("C2")
        accepted = next(
            event for event in bundle["domain_events"]
            if event["envelope"]["event_type"] == "MSS_ROLE_ACCEPTED"
        )
        accepted["envelope"]["availability_time"] = "2026-11-22T10:01:00Z"
        accepted["envelope"]["recorded_at"] = "2026-11-22T10:02:00Z"
        accepted["envelope"]["event_id"] = expected_event_id(accepted)
        bundle["model_qualifications"][0]["mss_event_id"] = accepted["envelope"]["event_id"]
        self.reseal_qualification(bundle)
        self.refresh_source_bundle(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("DOMAIN_EVENT_NOT_AVAILABLE_BY_CUTOFF", codes)

    def test_c2_rejects_h4_bias_as_replacement_for_h1(self):
        bundle = build_c1_c2_bundle("C2")
        bundle["htf_bias_snapshots"][0]["timeframe"] = "H4"
        self.refresh_source_bundle(bundle)
        report = self.run_bundle(bundle)
        self.assert_not_verified(report)
        self.assertIn("C1_C2_HTF_BIAS_NOT_H1", {item["code"] for item in report["findings"]})


if __name__ == "__main__":
    unittest.main()
