from __future__ import annotations

import unittest
from copy import deepcopy

from rp01_source_swing import evaluate_source_admission, evaluate_swing_window


def make_context():
    opens = [f"2026-01-05T{9+i:02d}:00:00Z" for i in range(7)]
    closes = [f"2026-01-05T{10+i:02d}:00:00Z" for i in range(7)]
    return {
        "source_feed_id": "TEST_FEED",
        "instrument_id": "TEST_SYMBOL",
        "timeframe": "H1",
        "source_lineage_id": "LINEAGE_A",
        "dataset_lineage_id": "DATASET_A",
        "calendar_resolved": True,
        "calendar_resolutions": {
            f"REV_{i}": {"resolved": True,
                        "calendar_reference": {"calendar_id": "TEST_CAL", "calendar_version": "1"},
                        "expected_bar_open_time": opens[i], "expected_bar_close_time": closes[i]}
            for i in range(7)
        },
        "instrument_specifications": {
            f"REV_{i}": {"resolved": True, "specification_version": "1", "tick_size": "0.1"}
            for i in range(7)
        },
        "source_capability_profile": {
            "source_feed_id": "TEST_FEED",
            "supported_timeframes": ["H1"],
            "finality_evidence_classes": ["APPROVED_ADAPTER_RULE"],
            "revision_identity_capability": {
                "provider_revision_id_available": False,
                "local_allocator_id": "ALLOCATOR_A",
                "allocator_version": "1",
            },
        },
        "expected_window_bar_open_times": opens,
        "expected_window_bar_close_times": closes,
        "admission_decisions": {f"REV_{i}": "ADMITTED" for i in range(7)},
        "availability_assumption_policy_resolved": True,
        "evaluation_completed_at": "2026-01-05T17:00:00Z",
        "evaluation_cutoff": "2026-01-05T17:00:00Z",
    }


def make_candles():
    highs = ["10.5", "11.0", "11.5", "13.0", "12.0", "11.5", "11.0"]
    lows = ["9.5", "9.0", "8.5", "7.0", "8.0", "8.5", "9.0"]
    opens = [f"2026-01-05T{9+i:02d}:00:00Z" for i in range(7)]
    closes = [f"2026-01-05T{10+i:02d}:00:00Z" for i in range(7)]
    candles = []
    for i in range(7):
        candles.append({
            "candle_revision_id": f"REV_{i}",
            "source_observation_id": f"OBS_{i}",
            "source_feed_id": "TEST_FEED",
            "source_lineage_id": "LINEAGE_A",
            "dataset_lineage_id": "DATASET_A",
            "instrument": {"instrument_id": "TEST_SYMBOL"},
            "timeframe": "H1",
            "bar_open_time": opens[i],
            "bar_close_time": closes[i],
            "ohlc": {"open": "10.0", "high": highs[i], "low": lows[i], "close": "10.0"},
            "instrument_specification_snapshot": {"specification_version": "1", "tick_size": "0.1"},
            "calendar_reference": {"calendar_id": "TEST_CAL", "calendar_version": "1"},
            "content_hash": "a" * 64,
            "source_revision_identity": {
                "identity_type": "LOCAL_MONOTONIC",
                "identity_value": f"SEQ_{i}",
                "allocator_version": "1",
            },
            "availability_basis": "SIMULATED_BAR_CLOSE",
            "availability_time": closes[i],
        })
    return candles


class RP01SourceSwingTests(unittest.TestCase):
    def setUp(self):
        self.context = make_context()
        self.candles = make_candles()

    def test_unique_strict_high_and_low_emit_independently(self):
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "PASSED")
        self.assertEqual([x.swing_type for x in result.candidates], ["SWING_HIGH", "SWING_LOW"])

    def test_high_plateau_rejects_only_swing_high(self):
        self.candles[4]["ohlc"]["high"] = self.candles[3]["ohlc"]["high"]
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "PASSED")
        self.assertEqual([x.swing_type for x in result.candidates], ["SWING_LOW"])

    def test_low_plateau_rejects_only_swing_low(self):
        self.candles[4]["ohlc"]["low"] = self.candles[3]["ohlc"]["low"]
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "PASSED")
        self.assertEqual([x.swing_type for x in result.candidates], ["SWING_HIGH"])

    def test_non_extreme_pivot_emits_no_swing(self):
        self.candles[3]["ohlc"]["high"] = "11.0"
        self.candles[3]["ohlc"]["low"] = "9.0"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "NO_SWING")
        self.assertEqual(result.candidates, ())

    def test_exactly_seven_candles_required(self):
        result = evaluate_swing_window(self.candles[:6], self.context)
        self.assertEqual(result.status, "BLOCKED")
        self.assertIn("SWING_WINDOW_CARDINALITY_INVALID", {x.code for x in result.findings})

    def test_duplicate_revision_rejected(self):
        self.candles[6]["candle_revision_id"] = self.candles[5]["candle_revision_id"]
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "BLOCKED")
        self.assertIn("SWING_WINDOW_REVISION_DUPLICATE", {x.code for x in result.findings})

    def test_invalid_bar_timestamp_blocks_without_runtime_error(self):
        self.candles[6]["bar_open_time"] = "2026-01-05T015:00:00Z"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "BLOCKED")
        codes = {x.code for x in result.findings}
        self.assertIn("SOURCE_TIMESTAMP_INVALID", codes)
        self.assertIn("SWING_WINDOW_TIME_BOUNDARY_UNRESOLVED", codes)

    def test_out_of_order_market_time_rejected(self):
        self.candles[4]["bar_open_time"] = self.candles[3]["bar_open_time"]
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "BLOCKED")

    def test_calendar_expected_open_sequence_is_mandatory(self):
        self.context["calendar_resolutions"]["REV_0"]["expected_bar_open_time"] = None
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SWING_WINDOW_CALENDAR_CONTINUITY_UNPROVEN", {x.code for x in result.findings})

    def test_calendar_expected_close_sequence_is_mandatory(self):
        self.context["calendar_resolutions"]["REV_6"]["expected_bar_close_time"] = "2026-01-05T17:30:00Z"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SWING_WINDOW_CALENDAR_CLOSE_SEQUENCE_MISMATCH", {x.code for x in result.findings})

    def test_mixed_source_lineage_rejected(self):
        self.candles[2]["source_lineage_id"] = "OTHER"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SWING_WINDOW_LINEAGE_MIXED", {x.code for x in result.findings})

    def test_mixed_dataset_lineage_rejected(self):
        self.candles[2]["dataset_lineage_id"] = "OTHER"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SWING_WINDOW_LINEAGE_MIXED", {x.code for x in result.findings})

    def test_mixed_instrument_rejected(self):
        self.candles[2]["instrument"]["instrument_id"] = "OTHER"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SOURCE_INSTRUMENT_MAPPING_UNRESOLVED", {x.code for x in result.findings})

    def test_capability_profile_scope_mismatch_blocks(self):
        self.context["source_capability_profile"]["supported_timeframes"] = ["M15"]
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SOURCE_CAPABILITY_PROFILE_SCOPE_MISMATCH", {x.code for x in result.findings})

    def test_mixed_timeframe_rejected(self):
        self.candles[2]["timeframe"] = "M15"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SOURCE_CANDLE_SCOPE_MISMATCH", {x.code for x in result.findings})

    def test_invalid_ohlc_envelope_rejected(self):
        self.candles[0]["ohlc"]["high"] = "9.0"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SOURCE_OHLC_ENVELOPE_INVALID", {x.code for x in result.findings})

    def test_tick_misalignment_rejected(self):
        self.candles[0]["ohlc"]["open"] = "10.05"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SOURCE_PRICE_TICK_MISALIGNED", {x.code for x in result.findings})

    def test_unresolved_calendar_blocks(self):
        self.context["calendar_resolutions"]["REV_0"]["resolved"] = False
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SOURCE_CALENDAR_UNRESOLVED", {x.code for x in result.findings})

    def test_unresolved_historical_specification_blocks(self):
        self.context["instrument_specifications"]["REV_0"]["resolved"] = False
        result = evaluate_swing_window(self.candles, self.context)
        self.assertIn("SOURCE_INSTRUMENT_SPECIFICATION_UNRESOLVED", {x.code for x in result.findings})

    def test_late_evaluation_after_cutoff_blocks(self):
        self.context["evaluation_completed_at"] = "2026-01-05T17:01:00Z"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(result.status, "BLOCKED")
        self.assertIn("SOURCE_EVIDENCE_AFTER_CUTOFF", {x.code for x in result.findings})

    def test_simulated_availability_is_preserved_not_backdated(self):
        self.context["evaluation_completed_at"] = "2026-01-05T17:00:00Z"
        result = evaluate_swing_window(self.candles, self.context)
        self.assertTrue(all(x.availability_time == "2026-01-05T17:00:00.000000Z" for x in result.candidates))

    def test_dual_pivot_has_two_distinct_types_and_same_window(self):
        result = evaluate_swing_window(self.candles, self.context)
        self.assertEqual(len(result.candidates), 2)
        self.assertEqual(result.candidates[0].source_window_candle_revision_ids,
                         result.candidates[1].source_window_candle_revision_ids)
        self.assertNotEqual(result.candidates[0].swing_type, result.candidates[1].swing_type)

    def test_source_admission_unknown_availability_fails_closed(self):
        candle = self.candles[0]
        context = {
            "source_capability_profile_resolved": True,
            "source_admission_policy_resolved": True,
            "calendar_resolved": True,
            "instrument_specification_resolved": True,
            "market_bar_closure_outcome": "CLOSED",
            "source_finality_class": "APPROVED_ADAPTER_RULE",
            "source_capability_profile": {"finality_evidence_classes": ["APPROVED_ADAPTER_RULE"]},
            "finality_outcome": "FINALITY_ESTABLISHED",
            "availability_basis": "UNKNOWN",
            "evaluation_cutoff": "2026-01-05T17:00:00Z",
            "synchronization_requirement": "NOT_REQUIRED",
            "source_admission_policy_decision": "ALLOW",
        }
        observation = {"observation_id": candle["source_observation_id"], "source_feed_id": "TEST_FEED",
                       "instrument_id": "TEST_SYMBOL", "timeframe": "H1", "raw_payload_hash": "b" * 64}
        status, findings = evaluate_source_admission(candle, observation, context)
        self.assertEqual(status, "BLOCKED")
        self.assertIn("UNKNOWN_AVAILABILITY_USED", {x.code for x in findings})

    def test_observation_scope_mismatch_blocks_admission(self):
        candle = self.candles[0]
        observation = {"observation_id": "WRONG", "source_feed_id": "OTHER",
                       "instrument_id": "TEST_SYMBOL", "timeframe": "H1", "raw_payload_hash": "b" * 64}
        status, findings = evaluate_source_admission(candle, observation, {})
        self.assertEqual(status, "BLOCKED")
        self.assertIn("SOURCE_OBSERVATION_ID_MISMATCH", {x.code for x in findings})


    def test_simulated_availability_cannot_be_backdated(self):
        candle = self.candles[0]
        observation = {"observation_id": candle["source_observation_id"], "source_feed_id": "TEST_FEED",
                       "instrument_id": "TEST_SYMBOL", "timeframe": "H1", "raw_payload_hash": "b" * 64}
        context = {
            "source_capability_profile_resolved": True, "source_admission_policy_resolved": True,
            "calendar_resolved": True, "instrument_specification_resolved": True,
            "market_bar_closure_outcome": "CLOSED", "source_finality_class": "APPROVED_ADAPTER_RULE",
            "source_capability_profile": {"finality_evidence_classes": ["APPROVED_ADAPTER_RULE"]},
            "finality_outcome": "FINALITY_ESTABLISHED", "availability_basis": "SIMULATED_BAR_CLOSE",
            "availability_time": "2026-01-05T09:59:00Z", "availability_assumption_policy_resolved": True,
            "evaluation_cutoff": "2026-01-05T17:00:00Z", "synchronization_requirement": "NOT_REQUIRED",
            "source_admission_policy_decision": "ALLOW",
        }
        status, findings = evaluate_source_admission(candle, observation, context)
        self.assertEqual(status, "BLOCKED")
        self.assertIn("SIMULATED_AVAILABILITY_TIME_MISMATCH", {x.code for x in findings})

    def test_observed_receipt_can_precede_availability_but_not_be_backdated(self):
        candle = self.candles[0]
        observation = {
            "observation_id": candle["source_observation_id"], "source_feed_id": "TEST_FEED",
            "instrument_id": "TEST_SYMBOL", "timeframe": "H1", "raw_payload_hash": "b" * 64,
            "observed_receipt_time": "2026-01-05T09:59:30Z",
            "clock_provenance": {"clock_id": "TEST_CLOCK", "precision": "MILLISECOND"},
        }
        context = {
            "source_capability_profile_resolved": True, "source_admission_policy_resolved": True,
            "calendar_resolved": True, "instrument_specification_resolved": True,
            "market_bar_closure_outcome": "CLOSED", "source_finality_class": "APPROVED_ADAPTER_RULE",
            "source_capability_profile": {"finality_evidence_classes": ["APPROVED_ADAPTER_RULE"]},
            "finality_outcome": "FINALITY_ESTABLISHED", "availability_basis": "OBSERVED_RECEIPT",
            "availability_time": "2026-01-05T10:00:00Z",
            "evaluation_cutoff": "2026-01-05T17:00:00Z", "synchronization_requirement": "NOT_REQUIRED",
            "source_admission_policy_decision": "ALLOW",
        }
        status, findings = evaluate_source_admission(candle, observation, context)
        self.assertEqual(status, "ADMISSION_PREFLIGHT_PASSED", findings)
        self.assertEqual(findings, ())

    def test_missing_policy_interpreter_decision_blocks_admission(self):
        candle = self.candles[0]
        observation = {"observation_id": candle["source_observation_id"], "source_feed_id": "TEST_FEED",
                       "instrument_id": "TEST_SYMBOL", "timeframe": "H1", "raw_payload_hash": "b" * 64}
        context = {
            "source_capability_profile_resolved": True, "source_admission_policy_resolved": True,
            "calendar_resolved": True, "instrument_specification_resolved": True,
            "market_bar_closure_outcome": "CLOSED", "source_finality_class": "APPROVED_ADAPTER_RULE",
            "source_capability_profile": {"finality_evidence_classes": ["APPROVED_ADAPTER_RULE"]},
            "finality_outcome": "FINALITY_ESTABLISHED", "availability_basis": "SIMULATED_BAR_CLOSE",
            "availability_time": "2026-01-05T10:00:00Z", "availability_assumption_policy_resolved": True,
            "evaluation_cutoff": "2026-01-05T17:00:00Z", "synchronization_requirement": "NOT_REQUIRED",
        }
        status, findings = evaluate_source_admission(candle, observation, context)
        self.assertEqual(status, "BLOCKED")
        self.assertIn("SOURCE_ADMISSION_POLICY_DECISION_UNRESOLVED", {x.code for x in findings})


if __name__ == "__main__":
    unittest.main(verbosity=2)
