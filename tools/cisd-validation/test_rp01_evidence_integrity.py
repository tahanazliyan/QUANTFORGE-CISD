"""Unit tests for RP-07 Phase 5B6 Increment 2."""
import hashlib
import unittest
from evidence_hash_contract import compute_record_content_hash, RECIPES
from rp01_evidence_integrity import validate_evidence_bundle, link_records

def seal(t,r):
    r[RECIPES[t].recipe_field]="1.0.0"; r["content_hash"]="0"*64
    r["content_hash"]=compute_record_content_hash(t,r); return r

def fixture():
    payload=b'{"symbol":"XAUUSD"}'
    p=seal("SOURCE_CAPABILITY_PROFILE",{
      "profile_id":"p1","profile_version":"1","profile_schema_version":"1",
      "source_feed_id":"feed","source_adapter_id":"adapter","source_adapter_version":"1",
      "applicability_scope":{"source_feed_id":"feed","instrument_ids":["XAUUSD"],"timeframes":["M15"]},
      "supported_timeframes":["M15"],"finality_evidence_classes":["UNPROVEN"],
      "receipt_clock_capabilities":[],"revision_identity_capability":{"provider_revision_id_available":False},
      "synchronization_capabilities":[],"evidence_grammar_version":"1","approval_provenance":{"issuer":"fixture"}})
    o=seal("SOURCE_OBSERVATION",{
      "observation_id":"o1","record_schema_version":"1","source_feed_id":"feed",
      "source_endpoint_id":"endpoint","source_adapter_id":"adapter","source_adapter_version":"1",
      "source_capability_profile_ref":{"profile_id":"p1","profile_version":"1","content_hash":p["content_hash"]},
      "instrument_id":"XAUUSD","provider_symbol":"XAUUSD","timeframe":"M15",
      "bar_key":{"raw_value":"2026-01-01T00:00:00Z"},"raw_payload_ref":"payload:o1",
      "raw_payload_hash":hashlib.sha256(payload).hexdigest(),"acquisition_attempt_id":"a1","correlation_id":"c1",
      "acquisition_started_at":"2026-01-01T00:15:00Z","acquisition_completed_at":"2026-01-01T00:15:01Z",
      "observed_receipt_time":"2026-01-01T00:15:01Z","clock_provenance":{"clock_id":"fixture","clock_source":"test"},
      "response_status":"OK","transport_status":"OK","source_error_codes":[],
      "raw_finality_indicators":[],"raw_readiness_indicators":[]})
    return [{"record_type":"SOURCE_CAPABILITY_PROFILE","record":p},
            {"record_type":"SOURCE_OBSERVATION","record":o}],{"payload:o1":payload}


def sync_link_store(include_sync=True):
    admission = {
        "observation_refs": [],
        "receipt_evidence_ref": {
            "record_type": "SOURCE_OBSERVATION",
            "record_id": "missing-observation",
            "hash_recipe_version": "1.0.0",
            "content_hash": "a" * 64,
        },
        "source_capability_profile_ref": {
            "profile_id": "missing-profile",
            "profile_version": "1",
            "content_hash": "b" * 64,
        },
        "calendar_artifact_ref": {
            "artifact_type": "CALENDAR",
            "artifact_id": "missing-calendar",
            "artifact_version": "1",
            "content_hash": "c" * 64,
        },
        "instrument_specification_artifact_ref": {
            "artifact_type": "INSTRUMENT_SPECIFICATION",
            "artifact_id": "missing-spec",
            "artifact_version": "1",
            "content_hash": "d" * 64,
        },
        "source_admission_policy_ref": {
            "policy_id": "missing-policy",
            "policy_version": "1",
            "policy_family": "SOURCE_ADMISSION",
            "content_hash": "e" * 64,
        },
        "synchronization_assessment_ref": {
            "record_type": "SOURCE_SYNCHRONIZATION_ASSESSMENT",
            "record_id": "sync-1",
        },
        "source_feed_id": "feed",
        "instrument_id": "XAUUSD",
        "timeframe": "M15",
        "bar_key": {"raw_value": "2026-01-01T00:00:00Z"},
    }
    store = {
        ("SOURCE_ADMISSION_ASSESSMENT", "admission-1", None): [admission],
    }
    if include_sync:
        store[("SOURCE_SYNCHRONIZATION_ASSESSMENT", "sync-1", None)] = [{
            "assessment_id": "sync-1",
            "source_feed_id": "feed",
            "instrument_id": "XAUUSD",
            "timeframe": "M15",
        }]
    return store

class EvidenceIntegrityTests(unittest.TestCase):
    def codes(self,report): return {x.code for x in report.findings}
    def test_valid_raw_payload_and_typed_profile_link(self):
        records,payloads=fixture(); report=validate_evidence_bundle(records,payloads)
        self.assertEqual(report.status,"INTEGRITY_VERIFIED"); self.assertEqual(report.verified_raw_payload_count,1)
    def test_raw_payload_tamper_detected(self):
        records,payloads=fixture(); payloads["payload:o1"]+=b" "
        self.assertIn("RAW_PAYLOAD_HASH_MISMATCH",self.codes(validate_evidence_bundle(records,payloads)))
    def test_missing_raw_payload_blocks(self):
        records,_=fixture(); self.assertIn("RAW_PAYLOAD_MISSING",self.codes(validate_evidence_bundle(records,{})))
    def test_payload_text_not_bytes(self):
        records,_=fixture(); self.assertIn("RAW_PAYLOAD_TYPE_INVALID",self.codes(validate_evidence_bundle(records,{"payload:o1":"text"})))
    def test_record_tamper_detected(self):
        records,payloads=fixture(); records[0]["record"]["source_feed_id"]="changed"
        self.assertIn("RECORD_HASH_MISMATCH",self.codes(validate_evidence_bundle(records,payloads)))
    def test_invalid_content_hash_rejected(self):
        records,payloads=fixture(); records[0]["record"]["content_hash"]="bad"
        self.assertIn("RECORD_HASH_INVALID",self.codes(validate_evidence_bundle(records,payloads)))
    def test_missing_profile_blocks(self):
        records,payloads=fixture(); self.assertIn("REFERENCE_UNRESOLVED",self.codes(validate_evidence_bundle([records[1]],payloads)))
    def test_profile_hash_link_mismatch(self):
        records,payloads=fixture(); o=records[1]["record"]
        o["source_capability_profile_ref"]["content_hash"]="f"*64
        o["content_hash"]="0"*64; o["content_hash"]=compute_record_content_hash("SOURCE_OBSERVATION",o)
        self.assertIn("REFERENCE_HASH_MISMATCH",self.codes(validate_evidence_bundle(records,payloads)))
    def test_reference_hash_recipe_version_mismatch(self):
        records,payloads=fixture(); o=records[1]["record"]
        o["source_capability_profile_ref"]["hash_recipe_version"]="9.9.9"
        o["content_hash"]="0"*64; o["content_hash"]=compute_record_content_hash("SOURCE_OBSERVATION",o)
        self.assertIn("REFERENCE_HASH_RECIPE_UNSUPPORTED",self.codes(validate_evidence_bundle(records,payloads)))
    def test_duplicate_profile_is_ambiguous(self):
        records,payloads=fixture(); records.append({"record_type":"SOURCE_CAPABILITY_PROFILE","record":dict(records[0]["record"])})
        codes=self.codes(validate_evidence_bundle(records,payloads))
        self.assertIn("BUNDLE_RECORD_DUPLICATE",codes); self.assertIn("REFERENCE_AMBIGUOUS",codes)
    def test_profile_feed_mismatch(self):
        records,payloads=fixture(); p=records[0]["record"]
        p["source_feed_id"]="other"; p["applicability_scope"]["source_feed_id"]="other"
        p["content_hash"]="0"*64; p["content_hash"]=compute_record_content_hash("SOURCE_CAPABILITY_PROFILE",p)
        o=records[1]["record"]; o["source_capability_profile_ref"]["content_hash"]=p["content_hash"]
        o["content_hash"]="0"*64; o["content_hash"]=compute_record_content_hash("SOURCE_OBSERVATION",o)
        self.assertIn("PROFILE_FEED_MISMATCH",self.codes(validate_evidence_bundle(records,payloads)))
    def test_unsupported_record_type_fails_closed(self):
        self.assertIn("BUNDLE_RECORD_TYPE_UNSUPPORTED",self.codes(validate_evidence_bundle([{"record_type":"NOPE","record":{}}],{})))
    def test_malformed_envelope_fails_closed(self):
        self.assertIn("BUNDLE_RECORD_INVALID",self.codes(validate_evidence_bundle([{"record_type":"SOURCE_OBSERVATION"}],{})))

    def test_admission_sync_reference_resolves_without_content_hash(self):
        findings = []
        link_records(sync_link_store(include_sync=True), findings)
        path = "SOURCE_ADMISSION_ASSESSMENT:admission-1.synchronization_assessment_ref"
        self.assertFalse(any(
            finding.path == path and finding.code.startswith("REFERENCE_")
            for finding in findings
        ))

    def test_admission_sync_reference_missing_target_fails_closed(self):
        findings = []
        link_records(sync_link_store(include_sync=False), findings)
        path = "SOURCE_ADMISSION_ASSESSMENT:admission-1.synchronization_assessment_ref"
        self.assertTrue(any(
            finding.path == path and finding.code == "REFERENCE_UNRESOLVED"
            for finding in findings
        ))

    def test_deterministic_findings(self):
        records,payloads=fixture(); payloads.clear()
        a=validate_evidence_bundle(records,payloads); b=validate_evidence_bundle(list(reversed(records)),payloads)
        self.assertEqual(a.findings,b.findings)

if __name__=="__main__": unittest.main()
