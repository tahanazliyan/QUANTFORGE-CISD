"""Tests for RP-07 Phase 5B-3B immutable evidence hash recipes."""
import hashlib
import json
import unittest
from pathlib import Path

from evidence_hash_contract import (
    EvidenceHashError,
    HASH_RECIPE_VERSION,
    RECIPES,
    build_hash_projection,
    canonical_projection_bytes,
    compute_record_content_hash,
    hash_projection_known_answer,
    strict_json_loads,
    verify_record_content_hash,
)


ROOT = Path(__file__).resolve().parent
VECTORS_PATH = ROOT / "evidence_hash_known_answer_vectors.json"


def registry_record():
    return {
        "registry_hash_recipe_version": "1.0.0",
        "artifact_type": "CALENDAR",
        "artifact_id": "calendar-test-001",
        "artifact_version": "1.0.0",
        "artifact_schema_version": "1.0.0",
        "scope": {"source_feed_id": "feed-test"},
        "effective_from": "2026-01-01T00:00:00Z",
        "artifact_body": {"sessions": [{"day": "MON", "open": "00:00", "close": "23:59"}]},
        "provenance": {"issuer": "test-fixture"},
        "content_hash": "0" * 64,
        "recorded_at": "2026-11-22T00:00:00Z",
    }


class KnownAnswerVectorTests(unittest.TestCase):
    def test_sha256_standard_known_answer(self):
        self.assertEqual(
            hashlib.sha256(b"abc").hexdigest(),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )

    def test_all_recipe_domain_separation_vectors(self):
        fixture = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
        self.assertEqual(fixture["fixture_id"], "QF-RP07-5B3B-HASH-DOMAIN-KAT-001")
        self.assertEqual(len(fixture["vectors"]), len(RECIPES))
        for vector in fixture["vectors"]:
            with self.subTest(record_type=vector["record_type"]):
                canonical, digest = hash_projection_known_answer(vector["projection"])
                self.assertEqual(canonical.decode("utf-8"), vector["canonical_utf8"])
                self.assertEqual(digest, vector["sha256"])
                self.assertEqual(vector["hash_recipe_version"], HASH_RECIPE_VERSION)

    def test_projection_family_token_changes_digest(self):
        fixture = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
        first = fixture["vectors"][0]["projection"]
        changed = dict(first)
        changed["record_type"] = "DATASET_MANIFEST"
        self.assertNotEqual(
            hash_projection_known_answer(first)[1],
            hash_projection_known_answer(changed)[1],
        )


class RecordProjectionTests(unittest.TestCase):
    def test_registry_projection_excludes_persistence_and_hash_fields(self):
        baseline = registry_record()
        digest = compute_record_content_hash("REGISTRY_ARTIFACT", baseline)

        changed = dict(baseline)
        changed["content_hash"] = "f" * 64
        changed["recorded_at"] = "2030-01-01T00:00:00Z"
        self.assertEqual(
            compute_record_content_hash("REGISTRY_ARTIFACT", changed), digest
        )

    def test_registry_projection_includes_semantic_content(self):
        baseline = registry_record()
        changed = dict(baseline)
        changed["effective_from"] = "2026-01-02T00:00:00Z"
        self.assertNotEqual(
            compute_record_content_hash("REGISTRY_ARTIFACT", baseline),
            compute_record_content_hash("REGISTRY_ARTIFACT", changed),
        )

    def test_absent_optional_and_explicit_null_are_distinct(self):
        absent = registry_record()
        explicit_null = dict(absent)
        explicit_null["effective_to"] = None
        self.assertNotEqual(
            compute_record_content_hash("REGISTRY_ARTIFACT", absent),
            compute_record_content_hash("REGISTRY_ARTIFACT", explicit_null),
        )

    def test_unknown_record_member_fails_closed(self):
        record = registry_record()
        record["future_unreviewed_field"] = "do-not-ignore"
        with self.assertRaisesRegex(EvidenceHashError, "HASH_UNKNOWN_MEMBER"):
            build_hash_projection("REGISTRY_ARTIFACT", record)

    def test_missing_required_member_fails_closed(self):
        record = registry_record()
        del record["artifact_body"]
        with self.assertRaisesRegex(EvidenceHashError, "HASH_REQUIRED_MEMBER_MISSING"):
            build_hash_projection("REGISTRY_ARTIFACT", record)

    def test_unsupported_recipe_fails_closed(self):
        record = registry_record()
        record["registry_hash_recipe_version"] = "2.0.0"
        with self.assertRaisesRegex(EvidenceHashError, "UNSUPPORTED_HASH_RECIPE"):
            build_hash_projection("REGISTRY_ARTIFACT", record)

    def test_unknown_record_family_fails_closed(self):
        with self.assertRaisesRegex(EvidenceHashError, "UNSUPPORTED_HASH_RECORD_TYPE"):
            build_hash_projection("FUTURE_RECORD", {})

    def test_logical_array_order_is_identity_material(self):
        baseline = registry_record()
        changed = registry_record()
        changed["artifact_body"]["sessions"].reverse()
        # A one-element array is invariant; use two ordered entries for this test.
        baseline["artifact_body"]["sessions"].append(
            {"day": "TUE", "open": "00:00", "close": "23:59"}
        )
        changed["artifact_body"]["sessions"].append(
            {"day": "TUE", "open": "00:00", "close": "23:59"}
        )
        # Reverse the same two-member semantic sequence in the changed record.
        changed["artifact_body"]["sessions"].reverse()
        self.assertNotEqual(
            compute_record_content_hash("REGISTRY_ARTIFACT", baseline),
            compute_record_content_hash("REGISTRY_ARTIFACT", changed),
        )

    def test_simple_string_set_must_be_sorted_and_unique(self):
        record = {
            "profile_hash_recipe_version": "1.0.0",
            "profile_id": "profile-test",
            "profile_version": "1.0.0",
            "profile_schema_version": "1.0.0",
            "source_feed_id": "feed-test",
            "source_adapter_id": "adapter-test",
            "source_adapter_version": "1.0.0",
            "applicability_scope": {},
            "supported_timeframes": ["M5", "M15"],
            "finality_evidence_classes": ["UNPROVEN"],
            "receipt_clock_capabilities": ["LOCAL_RECEIPT"],
            "revision_identity_capability": {},
            "synchronization_capabilities": ["RANGE_QUERY"],
            "evidence_grammar_version": "1.0.0",
            "approval_provenance": {},
        }
        with self.assertRaisesRegex(EvidenceHashError, "HASH_SET_ORDER_INVALID"):
            build_hash_projection("SOURCE_CAPABILITY_PROFILE", record)
        record["supported_timeframes"] = ["M5", "M5"]
        with self.assertRaisesRegex(EvidenceHashError, "HASH_DUPLICATE_SET_MEMBER"):
            build_hash_projection("SOURCE_CAPABILITY_PROFILE", record)

    def test_verify_reports_hash_mismatch_without_mutation(self):
        record = registry_record()
        original = dict(record)
        valid, stored, expected = verify_record_content_hash(
            "REGISTRY_ARTIFACT", record
        )
        self.assertFalse(valid)
        self.assertEqual(stored, "0" * 64)
        self.assertEqual(record, original)
        self.assertEqual(len(expected), 64)

    def test_valid_hash_verification(self):
        record = registry_record()
        record["content_hash"] = compute_record_content_hash(
            "REGISTRY_ARTIFACT", record
        )
        self.assertEqual(
            verify_record_content_hash("REGISTRY_ARTIFACT", record),
            (True, record["content_hash"], record["content_hash"]),
        )


class AllRecipeProjectionTests(unittest.TestCase):
    @staticmethod
    def minimal_record(record_type):
        spec = RECIPES[record_type]
        record = {spec.recipe_field: HASH_RECIPE_VERSION, "content_hash": "0" * 64}
        for field in spec.required_fields:
            if field in spec.simple_string_sets:
                record[field] = []
            elif field == spec.record_id_field:
                record[field] = f"{record_type.lower()}-test-001"
            else:
                record[field] = "semantic-placeholder"
        return record

    def test_every_recipe_projects_all_required_families(self):
        self.assertEqual(len(RECIPES), 11)
        for record_type, spec in RECIPES.items():
            with self.subTest(record_type=record_type):
                record = self.minimal_record(record_type)
                projection = build_hash_projection(record_type, record)
                expected_members = {
                    field for field in spec.included_fields if field in record
                }
                self.assertEqual(set(projection["record"]), expected_members)
                self.assertEqual(projection["record_type"], record_type)
                self.assertEqual(projection["hash_recipe_version"], HASH_RECIPE_VERSION)
                self.assertEqual(len(compute_record_content_hash(record_type, record)), 64)

    def test_zero_row_synchronization_assessment_does_not_require_returned_bounds(self):
        record = self.minimal_record("SOURCE_SYNCHRONIZATION_ASSESSMENT")
        record["expected_count"] = 0
        record["returned_count"] = 0
        record.pop("returned_bounds", None)
        digest = compute_record_content_hash("SOURCE_SYNCHRONIZATION_ASSESSMENT", record)
        self.assertEqual(len(digest), 64)

    def test_every_recipe_rejects_unapproved_members(self):
        for record_type in RECIPES:
            with self.subTest(record_type=record_type):
                record = self.minimal_record(record_type)
                record["unreviewed_member"] = "must-fail"
                with self.assertRaisesRegex(EvidenceHashError, "HASH_UNKNOWN_MEMBER"):
                    build_hash_projection(record_type, record)

    def test_recorded_at_is_not_projection_material(self):
        for record_type, spec in RECIPES.items():
            with self.subTest(record_type=record_type):
                record = self.minimal_record(record_type)
                if not spec.allow_recorded_at:
                    record["recorded_at"] = "2026-11-22T00:00:00Z"
                    with self.assertRaisesRegex(EvidenceHashError, "HASH_UNKNOWN_MEMBER"):
                        build_hash_projection(record_type, record)
                    continue
                first = compute_record_content_hash(record_type, record)
                record["recorded_at"] = "2026-11-22T00:00:00Z"
                self.assertEqual(first, compute_record_content_hash(record_type, record))


class StrictInputTests(unittest.TestCase):
    def test_duplicate_json_members_rejected(self):
        with self.assertRaisesRegex(EvidenceHashError, "HASH_DUPLICATE_JSON_MEMBER"):
            strict_json_loads('{"value":1,"value":2}')

    def test_non_finite_json_constant_rejected(self):
        with self.assertRaisesRegex(EvidenceHashError, "HASH_NON_FINITE_NUMBER"):
            strict_json_loads('{"value":NaN}')

    def test_lone_surrogate_rejected(self):
        with self.assertRaisesRegex(EvidenceHashError, "HASH_INVALID_UNICODE"):
            strict_json_loads(r'"\ud800"')

    def test_json_array_order_is_preserved_by_jcs(self):
        first = {"hash_recipe_version": "1.0.0", "record_type": "TEST", "record": {"ids": ["a", "b"]}}
        second = {"hash_recipe_version": "1.0.0", "record_type": "TEST", "record": {"ids": ["b", "a"]}}
        self.assertNotEqual(
            canonical_projection_bytes(first), canonical_projection_bytes(second)
        )


if __name__ == "__main__":
    unittest.main()
