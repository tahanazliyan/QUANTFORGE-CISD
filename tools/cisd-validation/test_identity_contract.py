"""Tests for RP-07 Phase 4F identity recipe 1.0.0."""
import hashlib
import struct
import unittest

import rfc8785

from identity_contract import (
    IdentityError, build_identity_projection, canonical_projection_bytes,
    expected_event_id, strict_json_loads, validate_identity_events,
)


def from_hex(bits: str) -> float:
    return struct.unpack(">d", bytes.fromhex(bits))[0]


class JcsConformanceTests(unittest.TestCase):
    def test_rfc8785_appendix_b_number_vectors(self):
        vectors = [
            ("0000000000000000", "0"),
            ("8000000000000000", "0"),
            ("0000000000000001", "5e-324"),
            ("8000000000000001", "-5e-324"),
            ("7fefffffffffffff", "1.7976931348623157e+308"),
            ("ffefffffffffffff", "-1.7976931348623157e+308"),
            ("44b52d02c7e14af5", "9.999999999999997e+22"),
            ("44b52d02c7e14af6", "1e+23"),
            ("44b52d02c7e14af7", "1.0000000000000001e+23"),
            ("444b1ae4d6e2ef50", "1e+21"),
            ("3eb0c6f7a0b5ed8c", "9.999999999999997e-7"),
            ("3eb0c6f7a0b5ed8d", "0.000001"),
            ("41b3de4355555555", "333333333.3333333"),
            ("43143ff3c1cb0959", "1424953923781206.2"),
        ]
        for bits, expected in vectors:
            with self.subTest(bits=bits):
                self.assertEqual(rfc8785.dumps(from_hex(bits)).decode("utf-8"), expected)

    def test_rfc8785_utf16_property_order(self):
        obj = {
            "\u20ac": "Euro Sign", "\r": "Carriage Return",
            "\ufb33": "Hebrew Letter Dalet With Dagesh", "1": "One",
            "\U0001f600": "Emoji: Grinning Face", "\u0080": "Control",
            "\u00f6": "Latin Small Letter O With Diaeresis",
        }
        canonical = rfc8785.dumps(obj).decode("utf-8")
        expected_keys = ['"\\r"', '"1"', '"\u0080"', '"ö"', '"€"', '"😀"', '"דּ"']
        positions = [canonical.index(key) for key in expected_keys]
        self.assertEqual(positions, sorted(positions))

    def test_rfc8785_section_3_sample(self):
        obj = {
            "numbers": [333333333.33333329, 1e30, 4.50, 2e-3, 1e-27],
            "string": "\u20ac$\u000f\nA'B\"\\\\\"/",
            "literals": [None, True, False],
        }
        expected = r'''{"literals":[null,true,false],"numbers":[333333333.3333333,1e+30,4.5,0.002,1e-27],"string":"€$\u000f\nA'B\"\\\\\"/"}'''
        self.assertEqual(rfc8785.dumps(obj).decode("utf-8"), expected)

    def test_sha256_known_answer(self):
        self.assertEqual(
            hashlib.sha256(b"abc").hexdigest(),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )

    def test_duplicate_json_names_rejected(self):
        with self.assertRaisesRegex(IdentityError, "DUPLICATE_JSON_MEMBER"):
            strict_json_loads('{"a":1,"a":2}')

    def test_non_finite_json_constant_rejected(self):
        with self.assertRaisesRegex(IdentityError, "NON_FINITE_NUMBER"):
            strict_json_loads('{"n":NaN}')

    def test_overflowing_json_number_rejected(self):
        with self.assertRaisesRegex(IdentityError, "NON_FINITE_NUMBER"):
            strict_json_loads('{"n":1e400}')

    def test_lone_surrogate_rejected(self):
        with self.assertRaisesRegex(IdentityError, "INVALID_UNICODE"):
            strict_json_loads(r'"\ud800"')


class IdentityProjectionTests(unittest.TestCase):
    def setUp(self):
        self.event = {
            "envelope": {
                "event_id": "placeholder",
                "event_type": "SOURCE_CANDLE_REVISION",
                "identity_recipe_version": "1.0.0",
                "schema_version": "1.0.0",
                "semantic_contract_id": "contract-A",
                "semantic_contract_version": "1.0.0",
                "producer_id": "producer-A",
                "producer_version": "1.0.0",
                "recorded_at": "2026-11-21T12:00:00Z",
                "availability_basis": "OBSERVED_RECEIPT",
                "availability_time": "2026-11-21T11:00:00Z",
                "source_lineage_id": "source-A",
                "dataset_lineage_id": "dataset-A",
                "replay_manifest_id": "replay-A",
                "causation_event_ids": ["cause-A"],
                "correlation_id": "correlation-A",
            },
            "payload": {
                "candle_revision_id": "revision-A",
                "ohlc": {"open": "1.0", "high": "1.2", "low": "0.9", "close": "1.1"},
                "evidence_ids": ["one", "two"],
            },
        }

    def test_excluded_envelope_fields_do_not_change_identity(self):
        baseline = expected_event_id(self.event)
        for key, value in {
            "event_id": "other", "schema_version": "9.9.9",
            "producer_id": "other", "producer_version": "99",
            "recorded_at": "2030-01-01T00:00:00Z",
            "causation_event_ids": ["other"], "correlation_id": "other",
        }.items():
            changed = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
            changed["envelope"][key] = value
            self.assertEqual(expected_event_id(changed), baseline, key)

    def test_included_envelope_fields_change_identity(self):
        baseline = expected_event_id(self.event)
        for key, value in {
            "event_type": "SOURCE_CORRECTION",
            "semantic_contract_id": "contract-B",
            "semantic_contract_version": "2.0.0",
            "availability_basis": "SIMULATED_BAR_CLOSE",
            "availability_time": "2026-11-21T11:00:01Z",
            "policy_refs": [{"policy_id": "p", "policy_version": "2.0.0"}],
            "source_lineage_id": "source-B",
            "dataset_lineage_id": "dataset-B",
            "replay_manifest_id": "replay-B",
            "availability_assumption_ref": {"assumption_id": "bar-close-v2"},
        }.items():
            changed = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
            changed["envelope"][key] = value
            self.assertNotEqual(expected_event_id(changed), baseline, key)

    def test_payload_member_order_does_not_change_identity(self):
        changed = {"envelope": dict(self.event["envelope"]), "payload": {
            "evidence_ids": ["one", "two"],
            "ohlc": {"close": "1.1", "low": "0.9", "high": "1.2", "open": "1.0"},
            "candle_revision_id": "revision-A",
        }}
        self.assertEqual(expected_event_id(changed), expected_event_id(self.event))

    def test_payload_array_order_changes_identity(self):
        changed = {"envelope": dict(self.event["envelope"]), "payload": dict(self.event["payload"])}
        changed["payload"]["evidence_ids"] = ["two", "one"]
        self.assertNotEqual(expected_event_id(changed), expected_event_id(self.event))

    def test_absent_optional_member_differs_from_explicit_null(self):
        absent = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
        explicit = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
        del absent["envelope"]["source_lineage_id"]
        explicit["envelope"]["source_lineage_id"] = None
        self.assertNotEqual(expected_event_id(absent), expected_event_id(explicit))

    def test_unsupported_recipe_fails_closed(self):
        changed = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
        changed["envelope"]["identity_recipe_version"] = "2.0.0"
        with self.assertRaisesRegex(IdentityError, "UNSUPPORTED_IDENTITY_RECIPE"):
            build_identity_projection(changed)

    def test_unknown_event_type_fails_closed(self):
        changed = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
        changed["envelope"]["event_type"] = "UNKNOWN_EVENT"
        with self.assertRaisesRegex(IdentityError, "UNKNOWN_EVENT_TYPE"):
            build_identity_projection(changed)

    def test_required_projection_member_missing_fails_closed(self):
        changed = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
        del changed["envelope"]["semantic_contract_id"]
        with self.assertRaisesRegex(IdentityError, "REQUIRED_ENVELOPE_FIELD_MISSING"):
            build_identity_projection(changed)

    def test_unknown_envelope_member_fails_closed(self):
        changed = {"envelope": dict(self.event["envelope"]), "payload": self.event["payload"]}
        changed["envelope"]["future_field"] = "must-not-be-ignored"
        with self.assertRaisesRegex(IdentityError, "UNRECOGNIZED_ENVELOPE_MEMBER"):
            build_identity_projection(changed)

    def test_event_id_verification_detects_mismatch(self):
        findings = validate_identity_events([self.event])
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["code"], "EVENT_ID_MISMATCH")

    def test_identity_is_deterministic(self):
        self.assertEqual(expected_event_id(self.event), expected_event_id(self.event))
        self.assertTrue(expected_event_id(self.event).startswith(
            "qf-cisd:source-candle-revision:sha256:"
        ))
        self.assertEqual(len(expected_event_id(self.event).rsplit(":", 1)[1]), 64)

    def test_exact_duplicate_delivery_is_idempotent(self):
        self.event["envelope"]["event_id"] = expected_event_id(self.event)
        self.assertEqual(validate_identity_events([self.event, self.event]), [])

    def test_same_stored_id_with_changed_projection_is_conflict(self):
        changed = {"envelope": dict(self.event["envelope"]), "payload": dict(self.event["payload"])}
        changed["payload"]["candle_revision_id"] = "revision-B"
        findings = validate_identity_events([self.event, changed])
        self.assertIn("IDENTITY_CONFLICT", [finding["code"] for finding in findings])


if __name__ == "__main__":
    unittest.main()
