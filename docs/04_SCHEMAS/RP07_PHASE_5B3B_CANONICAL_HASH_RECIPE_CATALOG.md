# RP-07 Phase 5B-3B — Canonical Hash Recipe Catalog

- Decision Record ID: `QF-CISD-RP07-PHASE-5B3B-HASH-RECIPES-001`
- Version: 0.1.0
- Status: RECIPE CATALOG FROZEN / 11 RECIPES + KAT VECTORS + REFERENCE IMPLEMENTATION + 22 TESTS AUTHORED / WINDOWS VALIDATION PENDING
- Branch: `assistant/direct-development`
- Date: 2026-11-22
- Dependencies: Phase 4F identity recipe 1.0.0; Phase 5B-3A cross-contract freeze

## 1. Purpose

This record defines the distinct canonical content-hash recipes for immutable non-event evidence records introduced by Phase 5A-2 and the new context-bound ModelQualification record.

A hash proves content identity under a declared projection. It does not prove source authority, truth, finality, completeness, policy approval, structural validity or trading permission. Each of those is an independent validation responsibility.

All recipes in this catalog use RFC 8785 JSON Canonicalization Scheme (JCS), UTF-8 canonical bytes and SHA-256. They are not substitutes for the Phase 4F event identity recipe. Phase 4F recipe `1.0.0` remains unchanged.

## 2. Common projection envelope

Every recipe produces exactly this outer projection:

```json
{
  "hash_recipe_version": "1.0.0",
  "record_type": "FAMILY_TOKEN",
  "record": {
    "family-specific semantic members": "..."
  }
}
```

Rules:
1. `hash_recipe_version` is copied from the record's family-specific recipe-version field.
2. `record_type` is one of the closed tokens in Section 3 and domain-separates otherwise identical records.
3. `record` contains exactly the family-specific allowlisted members defined in Section 4, preserving their JSON values.
4. The record's `content_hash` is excluded from its own projection.
5. `recorded_at` is excluded where specified because it is registry persistence time, not semantic evidence. It remains stored and validated as provenance.
6. Unknown members reject the record. They are never heuristically added or ignored.
7. Optional members are included when present. Absent and explicit `null` remain different.
8. The exact recipe version is mandatory. Unsupported versions fail closed.

The family-specific record ID is retained inside `record`; the common envelope does not replace or derive that ID.

## 3. Frozen recipe registry

| Record family | `record_type` | Version field | Record ID field | Recipe |
|---|---|---|---|---|
| Registry Artifact | `REGISTRY_ARTIFACT` | `registry_hash_recipe_version` | `artifact_id` | 1.0.0 |
| Dataset Manifest | `DATASET_MANIFEST` | `manifest_hash_recipe_version` | `manifest_id` | 1.0.0 |
| Source Revision Index | `SOURCE_REVISION_INDEX` | `index_hash_recipe_version` | `index_id` | 1.0.0 |
| Coverage Ledger | `COVERAGE_LEDGER` | `ledger_hash_recipe_version` | `ledger_id` | 1.0.0 |
| Raw Acquisition Observation | `SOURCE_OBSERVATION` | `observation_hash_recipe_version` | `observation_id` | 1.0.0 |
| Source Capability Profile | `SOURCE_CAPABILITY_PROFILE` | `profile_hash_recipe_version` | `profile_id` | 1.0.0 |
| Source Admission Assessment | `SOURCE_ADMISSION_ASSESSMENT` | `admission_hash_recipe_version` | `assessment_id` | 1.0.0 |
| Source Synchronization Assessment | `SOURCE_SYNCHRONIZATION_ASSESSMENT` | `synchronization_hash_recipe_version` | `assessment_id` | 1.0.0 |
| Validation Context Request | `VALIDATION_CONTEXT_REQUEST` | `context_request_hash_recipe_version` | `context_request_id` | 1.0.0 |
| Sealed Validation Context | `VALIDATION_CONTEXT` | `context_hash_recipe_version` | `context_id` | 1.0.0 |
| New ModelQualification | `MODEL_QUALIFICATION` | `qualification_hash_recipe_version` | `qualification_id` | 1.0.0 |

A future material change to any projection, canonical ordering rule, or identity-bearing field requires a new recipe version. The implementation must not reinterpret an old version in place.

## 4. Exact projection members

These are the only members copied into the `record` object. A member marked optional is included when present.

### 4.1 Registry Artifact

Include:
- `artifact_type`, `artifact_id`, `artifact_version`, `artifact_schema_version`, `scope`, `effective_from`, optional `effective_to`, `artifact_body`, `provenance`.

Exclude:
- `registry_hash_recipe_version` (promoted to outer `hash_recipe_version`);
- `content_hash`;
- `recorded_at).

### 4.2 Dataset Manifest

Include:
- `manifest_id`, `manifest_version`, `manifest_schema_version`, `dataset_lineage_id`, `lineage_mode`;
- optional `parent_manifest_ref`, optional `parent_dataset_lineage_id`;
- `source_feed_id`, `source_adapter_id`, `source_adapter_version`, `coverage_scopes`, `evaluation_cutoff`;
- `availability_basis_policy_ref`, `calendar_artifact_refs`, `instrument_specification_artifact_refs`, `source_revision_selection_policy_ref`;
- `source_revision_index_ref`, `coverage_ledger_ref`, `synchronization_evidence_refs`, `correction_set_refs`, `provenance`.

Exclude `manifest_hash_recipe_version`, `content_hash`, `recorded_at`.

### 4.3 Source Revision Index

Include:
- `index_id`, `index_version`, `index_schema_version`, `dataset_lineage_id`, `source_feed_id`, `entries`, `revision_entry_count`.

Exclude `index_hash_recipe_version`, `content_hash`, storage-only chunk boundaries, chunk transport order, compression metadata, local file paths and `recorded_at`. If physical chunks exist, the logical ordered entries and logical root are authoritative.

### 4.4 Coverage Ledger

Include:
- `ledger_id`, `ledger_version`, `ledger_schema_version`, `coverage_scope` (identity-only; omits the manifest-side `coverage_ledger_ref`), `expected_slot_generator_version`;
- `expected_slots`, `non_trading_intervals`, `accounting_status`, `source_data_status`, `coverage_counts`.

Exclude `ledger_hash_recipe_version`, `content_hash`, storage-only chunk metadata and `recorded_at`.

### 4.5 Raw Acquisition Observation

Include:
- `observation_id`, `record_schema_version`, `source_feed_id`, `source_endpoint_id`;
- `source_adapter_id`, `source_adapter_version`, `source_capability_profile_ref`;
- `instrument_id`, `provider_symbol`, `timeframe`, `bar_key`;
- `raw_payload_ref`, `raw_payload_hash`, `acquisition_attempt_id`, `correlation_id`;
- `acquisition_started_at`, `acquisition_completed_at`, optional `observed_receipt_time`, `clock_provenance`, optional `provider_publication_time`;
- `response_status`, `transport_status`, `source_error_codes`, `raw_finality_indicators`, `raw_readiness_indicators`, optional `provider_revision_id`.

Exclude `observation_hash_recipe_version`, `content_hash`, `recorded_at`.

### 4.6 Source Capability Profile

Include:
- `profile_id`, `profile_version`, `profile_schema_version`, `source_feed_id`;
- `source_adapter_id`, `source_adapter_version`, `applicability_scope`, `supported_timeframes`;
- `finality_evidence_classes`, `receipt_clock_capabilities`, `revision_identity_capability`, `synchronization_capabilities`;
- `evidence_grammar_version`, `approval_provenance`.

Exclude `profile_hash_recipe_version`, `content_hash`, `recorded_at`.

### 4.7 Source Admission Assessment

Include:
- `assessment_id`, `record_schema_version`, `observation_refs`, `source_revision_ref`;
- `source_feed_id`, `source_lineage_id`, `instrument_id`, `timeframe`, `bar_key`;
- `calendar_artifact_ref`, `instrument_specification_artifact_ref`, `source_admission_policy_ref`, `source_capability_profile_ref`;
- `availability_basis`, optional `availability_assumption_policy_ref`, optional `availability_time`, optional `receipt_evidence_ref`;
- `market_bar_closure_outcome`, `source_finality_class`, `finality_outcome`, `synchronization_assessment_ref` (typed record ID reference; destination hash is resolved and verified independently to avoid a projection cycle);
- `evaluation_cutoff`, `assessment_time`, `decision`, `reason_codes`, `validator_version`.

Exclude `admission_hash_recipe_version`, `content_hash`, `recorded_at`.

### 4.8 Source Synchronization Assessment

Include:
- `assessment_id`, `record_schema_version`, `source_feed_id`, `source_capability_profile_ref`;
- `source_adapter_id`, `source_adapter_version`, `instrument_id`, `provider_symbol`, `timeframe`;
- `requested_range`, `acquisition_attempt_refs`, `calendar_artifact_ref`, `source_revision_snapshot_ref`;
- `returned_bounds`, `expected_count`, `returned_count`, `missing_ranges`;
- `readiness_outcome`, `reason_codes`, `assessment_time`, `validator_version`.

Exclude `synchronization_hash_recipe_version`, `content_hash`, `recorded_at`. Its revision snapshot reference is upstream evidence; Source Admission carries only the typed synchronization record ID, not its content hash, so the index/admission/synchronization hash dependency graph remains acyclic.

### 4.9 Validation Context Request

Include:
- `context_request_id`, `context_request_schema_version`, `dataset_lineage_id`, `dataset_manifest_ref`;
- optional `replay_manifest_ref`, `replay_mode`, `evaluation_cutoff`, `requested_scopes`;
- `specialist_id`, `consumer_profile_id`, `required_invariant_ids`, `required_policy_refs`, `required_contract_refs`;
- `source_event_bundle_refs`, `requested_market_time_interval`, `validation_run_id`, `resolver_version`.

Phase 5B-3 adds `context_request_schema_version`, `context_request_hash_recipe_version` and `content_hash` to make the immutable request independently verifiable.

Exclude `context_request_hash_recipe_version`, `content_hash`, `recorded_at`.

### 4.10 Sealed Validation Context

Include:
- `context_id`, `context_schema_version`, `context_request_id`, `resolver_version`;
- `dataset_manifest_ref`, `dataset_lineage_id`, `lineage_mode`, `replay_mode`, optional `replay_manifest_ref`;
- `evaluation_cutoff`, `requested_scopes`, `resolved_registry_artifact_refs`, `resolved_policy_refs`;
- `source_revision_index_ref`, `coverage_ledger_refs`, `source_admission_evidence_refs`, `source_synchronization_evidence_refs`, `rp06_evidence_refs`;
- `specialist_id`, `consumer_profile_id`, `required_invariant_ids`, `component_resolutions`, `context_status`.

Exclude `context_hash_recipe_version`, `content_hash`, `recorded_at`. A Validation Context must not include itself or a downstream ModelQualification in its RP-06 evidence references; RP-06 references are exact RP-06 DomainEvent IDs.

### 4.11 New ModelQualification

Include every schema-approved legacy and new semantic member of the new qualification record, including:
- all original `ModelQualification` members;
- `qualification_schema_version`, `evaluation_cutoff`, `qualification_policy_ref`, `dataset_manifest_ref`, `dataset_lineage_id`, `replay_mode`, `validation_context_ref`, `qualification_validator_version`, optional `pending_prerequisite_refs`.

Exclude only:
- `qualification_hash_recipe_version` (promoted to outer `hash_recipe_version`);
- `content_hash`.

This new-record recipe is mandatory only when `qualification_schema_version` and `qualification_hash_recipe_version` are present. Legacy ModelQualification records remain readable without a content hash; they are not upgraded or silently re-hashed.

## 5. Canonical set ordering

JCS sorts object member names but does not sort arrays. Each array classified as a logical set MUST be sorted before hashing by its exact canonical key, with duplicates rejected. It is an error to rely on arrival order or storage order.

Frozen ordering keys:
- Registry/Policy references: `(artifact_type or policy_family, artifact_id/policy_id, artifact_version/policy_version, content_hash)`.
- Manifest coverage scopes: the complete scope key from Phase 5B-3A.
- Manifest calendar/specification references, synchronization references and correction references: their exact typed immutable ID/version/hash tuple.
- Source Revision Index entries: `(source_feed_id, instrument_id, timeframe, bar_open_time, candle_revision_id)`.
- Coverage Ledger expected slots: `(bar_open_time, expected_slot_id)`; non-trading intervals: `(interval_start, interval_end, disposition)`.
- Observation source error-code sets: lexical ASCII code order; genuinely ordered transport/acquisition histories remain sequences and preserve order.
- Profile capability enums/timeframes: lexical token order unless the family schema defines a canonical timeframe enumeration order.
- Admission observation references and reason-code sets: typed record ID/hash tuple and lexical code order.
- Synchronization acquisition-attempt references and missing ranges: exact attempt ID/hash tuple and `(range_start, range_end)`.
- Context request scopes/invariant IDs/required references: scope key, lexical invariant ID, then typed reference key.
- Context resolved reference sets and component resolutions: typed reference key and `component_id`.
- Qualification reason-code sets and pending prerequisite references: lexical code and typed reference key.

Sequences with semantic order (for example, the seven-candle Swing window, source revision causation paths, dependency paths, replay inputs where order is declared meaningful, and acquisition retry chronology) MUST preserve that order and MUST NOT be sorted as sets.

A family validator must reject unsorted set arrays and duplicate set members; the hash function must not silently normalize an invalid record. The current hash-unit suite directly enforces lexical order and uniqueness for the declared simple-string sets and confirms that JCS preserves semantic array order. Canonical ordering of typed-reference object sets and compound scope keys remains an explicit Phase 5B-4 cross-record semantic-validator obligation; it is not claimed as implemented by the 5B-3B hash helper.

## 6. Canonical scalar rules

- Prices, tick sizes and other exact market decimals remain canonical decimal strings; no binary floating-point conversion or lexical normalization is permitted.
- Canonical UTC timestamps use the existing RP-07 trailing-`Z` representation.
- Raw provider/server wall-clock strings are preserved with an explicit time-basis field; they are not rewritten as UTC by the hash function.
- JCS property ordering is by UTF-16 code units, per RFC 8785.
- Unicode normalization is not performed.
- Duplicate JSON keys, non-finite numbers, invalid Unicode scalar sequences, and numeric values outside the I-JSON interoperable domain are rejected.
- Array order is preserved exactly by JCS.
- Absent optional values differ from explicit `null`.

## 7. Known-answer vectors

The companion fixture is `tools/cisd-validation/evidence_hash_known_answer_vectors.json`.

It contains one domain-separation known-answer vector for every recipe family. Each vector contains a canonical projection byte string and expected SHA-256 digest. These vectors test the canonicalization/digest adapter and recipe-family separation; they are not substitute payload fixtures for the per-family JSON Schemas.

The SHA-256 implementation is checked independently with the standard `abc` known answer. The fixture also includes array-order and UTF-8 preservation cases. Record-level projection tests separately check each family's inclusion/exclusion allowlist, required members, optional-member behavior and unknown-member rejection.

## 8. Findings and fail-closed conditions

Stable hash-layer findings include:
- `HASH_RECORD_NOT_OBJECT`
- `HASH_RECIPE_FIELD_MISSING`
- `UNSUPPORTED_HASH_RECIPE`
- `HASH_RECORD_ID_MISSING`
- `HASH_REQUIRED_MEMBER_MISSING`
- `HASH_UNKNOWN_MEMBER`
- `HASH_DUPLICATE_SET_MEMBER`
- `HASH_SET_ORDER_INVALID`
- `HASH_DUPLICATE_JSON_MEMBER`
- `HASH_NON_FINITE_NUMBER`
- `HASH_INVALID_UNICODE`
- `HASH_JCS_CANONICALIZATION_FAILED`
- `CONTENT_HASH_MISMATCH`
- `IMMUTABLE_KEY_CONTENT_CONFLICT`

A valid digest is an integrity check only. Downstream family validators still establish key uniqueness, provenance, effective intervals, scope, availability, source admission, dataset completeness, context readiness and qualification semantics.

## 9. Implementation and acceptance gates

- One implementation module owns the versioned family registry and common JCS/SHA-256 adapter.
- It must not modify or import Phase 4F's event projection as a substitute for these recipes.
- Every recipe family must have positive, exclusion, inclusion, unknown-member and unsupported-version tests.
- Canonical array set order must be checked by semantic validation, not silently fixed by the hash helper.
- Hash verification must be read-only and must never replace the stored digest.
- Target Windows execution and captured reports are mandatory before claiming local acceptance.

## 10. Initial disposition

- Recipe families and projection allowlists: DEFINED.
- Common JCS/SHA-256 envelope: DEFINED.
- Logical set ordering: DEFINED.
- Domain-separation known-answer vectors: AUTHORED.
- Reference implementation: COMMITTED in `tools/cisd-validation/evidence_hash_contract.py` with 11 distinct family projections.
- Domain-separation known-answer vectors: 11 authored vectors in `evidence_hash_known_answer_vectors.json`.
- Automated tests: 22 authored unit tests, including all-family projection checks and zero-row synchronization.
- Windows execution of the hash test suite: PENDING.
- Per-family Draft 2020-12 schema integration: COMMITTED separately in `RP07_EVIDENCE_ARTIFACTS.schema.json`; 70 definitions and 12 root families, Windows validation pending.
- Cross-record semantic enforcement: NOT IMPLEMENTED.
- Windows validation of Phase 5B-3: NOT EXECUTED; the new content-hash code and fixture suite remain unverified locally.
- Main branch: UNCHANGED.
- Live trading authorization: NOT GRANTED.
