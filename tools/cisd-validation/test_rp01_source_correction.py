from __future__ import annotations
import copy
import unittest
from evidence_hash_contract import compute_record_content_hash
from rp01_source_correction import validate_source_correction

def _seal(kind, record):
    record["content_hash"] = compute_record_content_hash(kind, record)
    return record

def make_case():
    feed, instrument, timeframe = "FEED-A", "INSTRUMENT-A", "M15"
    source_lineage, bar_open = "SOURCE-LINEAGE-A", "2026-01-05T09:45:00Z"
    def entry(revision_id, digest, number):
        return {"candle_revision_id": revision_id, "source_lineage_id": source_lineage,
                "source_feed_id": feed, "instrument_id": instrument, "timeframe": timeframe,
                "bar_open_time": bar_open, "bar_close_time": "2026-01-05T10:00:00Z",
                "content_hash": digest,
                "source_revision_identity": {"identity_type": "LOCAL_MONOTONIC",
                                             "identity_value": str(number), "allocator_version": "1"},
                "calendar_artifact_ref": {"artifact_id": "CAL", "artifact_version": "1"},
                "instrument_specification_artifact_ref": {"artifact_id": "SPEC", "artifact_version": "1"},
                "availability_basis": "SIMULATED_BAR_CLOSE", "availability_time": "2026-01-05T10:00:00Z",
                "selection_disposition": "SELECTED",
                "source_admission_ref": {"assessment_id": "ADMISSION-" + revision_id}}
    pidx = _seal("SOURCE_REVISION_INDEX", {
        "index_id": "INDEX-PARENT", "index_version": "1", "index_schema_version": "1.0.0",
        "index_hash_recipe_version": "1.0.0", "dataset_lineage_id": "LINEAGE-PARENT",
        "source_feed_id": feed, "entries": [entry("REV-ORIGINAL", "a"*64, 1)],
        "revision_entry_count": 1, "recorded_at": "2026-01-05T10:01:00Z"})
    oidx = _seal("SOURCE_REVISION_INDEX", {
        "index_id": "INDEX-CORRECTED", "index_version": "1", "index_schema_version": "1.0.0",
        "index_hash_recipe_version": "1.0.0", "dataset_lineage_id": "LINEAGE-CORRECTED",
        "source_feed_id": feed, "entries": [entry("REV-CORRECTED", "b"*64, 2)],
        "revision_entry_count": 1, "recorded_at": "2026-01-05T11:01:00Z"})
    def manifest(mid, lineage, mode, idx, cutoff, parent_ref=None, parent_lineage=None):
        rec = {"manifest_id": mid, "manifest_version": "1", "manifest_schema_version": "1.0.0",
               "manifest_hash_recipe_version": "1.0.0", "dataset_lineage_id": lineage,
               "lineage_mode": mode, "source_feed_id": feed, "source_adapter_id": "ADAPTER-A",
               "source_adapter_version": "1", "coverage_scopes": [{}], "evaluation_cutoff": cutoff,
               "availability_basis_policy_ref": {"policy_id": "AVAIL", "policy_version": "1",
                                                  "policy_family": "AVAILABILITY_ASSUMPTION"},
               "calendar_artifact_refs": [{}], "instrument_specification_artifact_refs": [{}],
               "source_revision_selection_policy_ref": {"policy_id": "SELECT", "policy_version": "1",
                                                        "policy_family": "SOURCE_REVISION_SELECTION"},
               "source_revision_index_ref": {"index_id": idx["index_id"], "index_version": "1",
                                             "hash_recipe_version": "1.0.0", "content_hash": idx["content_hash"]},
               "coverage_ledger_ref": {}, "synchronization_evidence_refs": [{}],
               "correction_set_refs": [], "provenance": {}, "recorded_at": "2026-01-05T12:01:00Z"}
        if parent_ref is not None:
            rec["parent_manifest_ref"] = parent_ref
            rec["parent_dataset_lineage_id"] = parent_lineage
        return _seal("DATASET_MANIFEST", rec)
    parent = manifest("MANIFEST-PARENT", "LINEAGE-PARENT", "AS_KNOWN_AT_TIME",
                      pidx, "2026-01-05T10:05:00Z")
    output = manifest("MANIFEST-CORRECTED", "LINEAGE-CORRECTED", "CORRECTED_DATASET",
                      oidx, "2026-01-05T12:00:00Z",
                      {"manifest_id": parent["manifest_id"], "manifest_version": "1",
                       "content_hash": parent["content_hash"]}, "LINEAGE-PARENT")
    event = {"envelope": {
        "event_id": "EVENT-CORRECTION", "event_type": "SOURCE_CORRECTION",
        "identity_recipe_version": "1.0.0", "schema_version": "1.0.0",
        "semantic_contract_id": "RP01-SOURCE", "semantic_contract_version": "1.0.0",
        "producer_id": "TEST", "producer_version": "1.0.0", "recorded_at": "2026-01-05T11:00:00Z",
        "availability_basis": "SIMULATED_BAR_CLOSE", "availability_time": "2026-01-05T11:00:00Z",
        "availability_assumption_ref": {"policy_id": "AVAIL", "policy_version": "1",
                                        "policy_family": "AVAILABILITY_ASSUMPTION"},
        "source_lineage_id": source_lineage},
        "payload": {"correction_record_id": "CORRECTION-1", "source_feed_id": feed,
        "instrument": {"instrument_id": instrument}, "timeframe": timeframe, "bar_open_time": bar_open,
        "original_revision_id": "REV-ORIGINAL", "corrected_revision_id": "REV-CORRECTED",
        "original_content_hash": "a"*64, "corrected_content_hash": "b"*64,
        "correction_reason": "MATERIAL_SOURCE_CORRECTION",
        "correction_provenance": {"source_feed_id": feed, "provenance_reference": "OPAQUE-PROVENANCE-1"}}}
    return [event, parent, pidx, output, oidx]

def _run(case):
    return validate_source_correction(*case)

class RP01SourceCorrectionTests(unittest.TestCase):
    def setUp(self):
        self.case = make_case()
    def codes(self):
        return {f.code for f in _run(self.case).findings}
    def reseal(self, idxpos, manifestpos):
        _seal("SOURCE_REVISION_INDEX", self.case[idxpos])
        self.case[manifestpos]["source_revision_index_ref"]["content_hash"] = self.case[idxpos]["content_hash"]
        _seal("DATASET_MANIFEST", self.case[manifestpos])

    def test_valid_parent_to_corrected_endpoints_pass(self):
        self.assertEqual(_run(self.case).status, "PASSED")
    def test_missing_original_endpoint_blocks(self):
        self.case[2]["entries"] = []; self.case[2]["revision_entry_count"] = 0; self.reseal(2,1)
        self.assertIn("SOURCE_CORRECTION_REVISION_NOT_FOUND", self.codes())
    def test_missing_corrected_endpoint_blocks(self):
        self.case[4]["entries"] = []; self.case[4]["revision_entry_count"] = 0; self.reseal(4,3)
        self.assertIn("SOURCE_CORRECTION_REVISION_NOT_FOUND", self.codes())
    def test_ambiguous_original_endpoint_blocks(self):
        self.case[2]["entries"].append(copy.deepcopy(self.case[2]["entries"][0]))
        self.case[2]["revision_entry_count"] = 2; self.reseal(2,1)
        self.assertIn("SOURCE_CORRECTION_REVISION_AMBIGUOUS", self.codes())
    def test_original_endpoint_hash_mismatch_blocks(self):
        self.case[2]["entries"][0]["content_hash"] = "c"*64; self.reseal(2,1)
        self.assertIn("SOURCE_CORRECTION_ENDPOINT_HASH_MISMATCH", self.codes())
    def test_corrected_endpoint_hash_mismatch_blocks(self):
        self.case[4]["entries"][0]["content_hash"] = "c"*64; self.reseal(4,3)
        self.assertIn("SOURCE_CORRECTION_ENDPOINT_HASH_MISMATCH", self.codes())
    def test_instrument_mismatch_blocks(self):
        self.case[2]["entries"][0]["instrument_id"] = "OTHER"; self.reseal(2,1)
        self.assertIn("SOURCE_CORRECTION_LOGICAL_KEY_MISMATCH", self.codes())
    def test_timeframe_mismatch_blocks(self):
        self.case[4]["entries"][0]["timeframe"] = "H1"; self.reseal(4,3)
        self.assertIn("SOURCE_CORRECTION_LOGICAL_KEY_MISMATCH", self.codes())
    def test_bar_open_mismatch_blocks(self):
        self.case[2]["entries"][0]["bar_open_time"] = "2026-01-05T09:30:00Z"; self.reseal(2,1)
        self.assertIn("SOURCE_CORRECTION_LOGICAL_KEY_MISMATCH", self.codes())
    def test_source_lineage_mismatch_blocks(self):
        self.case[4]["entries"][0]["source_lineage_id"] = "OTHER"; self.reseal(4,3)
        self.assertIn("SOURCE_CORRECTION_LOGICAL_KEY_MISMATCH", self.codes())
    def test_source_feed_mismatch_blocks(self):
        self.case[4]["entries"][0]["source_feed_id"] = "OTHER"; self.reseal(4,3)
        self.assertIn("SOURCE_CORRECTION_LOGICAL_KEY_MISMATCH", self.codes())
    def test_identical_revision_ids_block(self):
        self.case[0]["payload"]["corrected_revision_id"] = "REV-ORIGINAL"
        self.assertIn("SOURCE_CORRECTION_REVISION_IDS_NOT_DISTINCT", self.codes())
    def test_identical_hashes_block(self):
        self.case[0]["payload"]["corrected_content_hash"] = "a"*64
        self.assertIn("SOURCE_CORRECTION_HASHES_NOT_DISTINCT", self.codes())
    def test_provenance_feed_mismatch_blocks(self):
        self.case[0]["payload"]["correction_provenance"]["source_feed_id"] = "OTHER"
        self.assertIn("SOURCE_CORRECTION_PROVENANCE_FEED_MISMATCH", self.codes())
    def test_parent_manifest_reference_mismatch_blocks(self):
        self.case[3]["parent_manifest_ref"]["manifest_id"] = "OTHER"; _seal("DATASET_MANIFEST", self.case[3])
        self.assertIn("SOURCE_CORRECTION_PARENT_MANIFEST_REFERENCE_MISMATCH", self.codes())
    def test_parent_lineage_mismatch_blocks(self):
        self.case[3]["parent_dataset_lineage_id"] = "OTHER"; _seal("DATASET_MANIFEST", self.case[3])
        self.assertIn("SOURCE_CORRECTION_PARENT_LINEAGE_MISMATCH", self.codes())
    def test_output_lineage_must_be_distinct(self):
        self.case[3]["dataset_lineage_id"] = self.case[1]["dataset_lineage_id"]
        self.case[4]["dataset_lineage_id"] = self.case[2]["dataset_lineage_id"]; self.reseal(4,3)
        self.assertIn("SOURCE_CORRECTION_OUTPUT_LINEAGE_NOT_DISTINCT", self.codes())
    def test_manifest_index_reference_mismatch_blocks(self):
        self.case[1]["source_revision_index_ref"]["index_id"] = "OTHER"; _seal("DATASET_MANIFEST", self.case[1])
        self.assertIn("SOURCE_CORRECTION_INDEX_REFERENCE_MISMATCH", self.codes())
    def test_correction_after_output_cutoff_blocks(self):
        self.case[0]["envelope"]["availability_time"] = "2026-01-05T13:00:00Z"
        self.assertIn("SOURCE_CORRECTION_AFTER_CUTOFF", self.codes())
    def test_unknown_endpoint_availability_blocks(self):
        self.case[2]["entries"][0]["availability_basis"] = "UNKNOWN"
        self.case[2]["entries"][0].pop("availability_time"); self.reseal(2,1)
        self.assertIn("SOURCE_CORRECTION_ENDPOINT_AVAILABILITY_UNKNOWN", self.codes())

if __name__ == "__main__":
    unittest.main()
