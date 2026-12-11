# RP-07 Phase 4F — Canonical Event Identity Verification

- Decision Record ID: `QF-CISD-RP07-PHASE-4F-CANONICAL-IDENTITY-001`
- Version: 0.1.0
- Status: IDENTITY PROJECTION BASELINE DECIDED / IMPLEMENTATION CREATED / TARGET-WINDOWS EXECUTION PENDING
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Dependencies: RP-07 Phases 1–4E; canonical envelope architecture
- Normative parent: `RP07_CANONICAL_EVENT_ENVELOPE_IDENTITY_ARCHITECTURE.md`

## 1. Purpose and boundary

Phase 4F makes deterministic event identity executable and independently verifiable. It closes the gap between the already-decided RFC 8785/JCS + SHA-256 architecture and the Phase 4E validator, which currently detects duplicate/conflicting IDs but does not recompute them.

This phase is deliberately separated from the Phase 4E cross-record validator. Existing Phase 4E fixtures use illustrative opaque IDs; they must not be silently reinterpreted as JCS-derived IDs. Phase 4F first proves the canonicalization and identity recipe on dedicated fixtures. Integration into the main semantic pipeline occurs only after the dedicated test suite passes.

This phase does not change the JSON Schema or retroactively rewrite any existing event IDs.

## 2. RP07-4F-D1 — Identity projection recipe 1.0.0

For a typed domain event, construct one projection object containing the following members:

Required members:
- `identity_recipe_version`
- `event_type`
- `semantic_contract_id`
- `semantic_contract_version`
- `availability_basis`
- `payload` (the complete typed payload object)

Conditional members, included only when present in the envelope:
- `policy_refs`
- `source_lineage_id`
- `dataset_lineage_id`
- `replay_manifest_id`
- `availability_time`
- `availability_assumption_ref`

The projection preserves the exact JSON values and array order of included members. It does not normalize, rewrite, sort, or infer domain payload fields before canonicalization. JCS alone determines object-member serialization order.

### Explicit exclusions

The following envelope members are excluded because they describe serialization, production, persistence, delivery, or navigation rather than the semantic event occurrence:

- `event_id` (the value being recomputed)
- `schema_version`
- `producer_id`
- `producer_version`
- `recorded_at`
- `causation_event_ids`
- `correlation_id`

Unknown or future envelope members are not silently included or excluded by heuristic. A validator using recipe 1.0.0 must use this closed projection allowlist. A material projection change requires a new recipe version.

### Rationale

The full typed payload is retained so that source revisions, structural roles, lifecycle transitions, assessments, decisions, dependency facts, invalidations, reevaluations and replay manifests cannot share an identity when their immutable payload content differs. Envelope policy and lineage provenance are also identity material. Persistence time, producer build, schema serialization version and workflow navigation fields are deliberately excluded.

The availability basis/time is included because the distinction between observed, simulated and unknown availability is part of the event's point-in-time epistemic meaning. `availability_assumption_ref` is included when present so a simulated availability claim cannot silently change its governing assumption.

## 3. RP07-4F-D2 — Canonicalization and digest

1. Reject duplicate JSON object member names before materializing the object.
2. Reject non-finite numbers, invalid Unicode scalar sequences and values outside the RFC 8785/I-JSON interoperable domain.
3. Apply RFC 8785 JSON Canonicalization Scheme (JCS) to the projection.
4. Encode the resulting canonical JSON as UTF-8 bytes.
5. Compute SHA-256 over those exact bytes.
6. Render the full 32-byte digest as 64 lowercase hexadecimal characters.
7. Construct the event ID as:

   `qf-cisd:<event-type-lower-kebab>:sha256:<64-lowercase-hex>`

   The event type is transformed deterministically by lowercasing ASCII letters and replacing each underscore with a hyphen. No digest truncation is permitted.

The ID prefix is descriptive only; the digest is the cryptographic identity material.

## 4. Supported recipe and fail-closed behavior

- Recipe `1.0.0` is the only recipe implemented by this phase.
- Missing, malformed or unsupported `identity_recipe_version` is a blocking finding.
- An unknown `event_type` is a blocking finding; no generic fallback projection is allowed.
- A missing required projection member is a blocking finding even if JSON Schema validation was bypassed.
- Optional projection members are omitted when absent; explicit `null` is not equivalent to omission.
- The identity validator is read-only. It reports mismatches and never repairs `event_id`.

## 5. Implementation architecture

The identity package is a separate deterministic module with three layers:

1. **Strict input layer:** duplicate-key-safe JSON parsing and envelope/payload shape checks.
2. **Canonicalization adapter:** RFC 8785 implementation behind a narrow interface returning canonical UTF-8 bytes. Do not substitute `json.dumps(sort_keys=True)`; it is not RFC 8785.
3. **Identity recipe:** closed recipe-version and event-type registry, projection builder, SHA-256 digest, and exact event-ID comparison.

Use a maintained RFC 8785 implementation rather than a locally improvised floating-point serializer. Pin the dependency version in the isolated validation requirements. Exact prices remain canonical decimal strings under the existing schema; binary floating-point prices are not introduced.

## 6. Required test families

### JCS conformance
- Official RFC 8785 Appendix B number serialization vectors.
- Object property ordering, including non-BMP Unicode property names.
- String escaping and Unicode preservation.
- Nested objects and arrays.
- Negative zero normalization per JCS.
- Rejection of duplicate names, non-finite values, invalid Unicode and out-of-domain numeric values.

### Identity projection
- Every required projection member affects the digest.
- Every present conditional projection member affects the digest.
- Every excluded envelope member does not affect the digest.
- Absent optional members differ from explicit null and are handled according to the closed contract.
- Payload object member order does not affect the digest.
- Payload array order does affect the digest.
- Unsupported recipe and unknown event type fail closed.
- Event ID prefix, digest length and lowercase hexadecimal form are exact.

### Conflict and replay behavior
- Same projection produces the same event ID across process runs and input object-member order.
- Same event ID with a different projection is an identity conflict.
- Different schema versions with otherwise identical projection retain identity.
- Different semantic contract versions produce different identities.
- Different dataset/replay lineage produces different identities.
- Observed versus simulated versus unknown availability cannot collapse to one identity.
- Corrected source revision produces a distinct identity and never mutates the as-known record.

## 7. Integration gates

The implementation is not integrated into Phase 4E until all of the following pass:

1. RFC 8785 conformance vectors.
2. Identity projection positive and negative tests.
3. Deterministic SHA-256 known-answer tests.
4. Dedicated identity fixtures for every currently registered typed event family.
5. Target-Windows execution in the isolated Python environment.
6. Independent review of the projection allowlist and exclusions.

After these gates pass, update Phase 4E to invoke identity verification before building semantic indexes. Existing smoke fixtures must then be regenerated with computed IDs as a deliberate fixture migration; never rewrite historical production data.

## 8. Explicit non-goals

Phase 4F does not implement:
- RP-01 seven-candle geometry, source calendar continuity or correction dependency closure;
- RP-02 break-reference selection;
- RP-03 directional transition authority;
- RP-04 protected structure initialization;
- RP-05 BOS/MSS/consumption epoch semantics;
- RP-06 full freshness TTL policy or source-health recovery;
- C1/C2 setup qualification;
- MQL5 execution, Strategy Tester, broker validation or trading authorization.

## 9. Acceptance status

- Identity projection recipe 1.0.0: DECIDED.
- RFC 8785/JCS adapter: IMPLEMENTED using pinned `rfc8785==0.1.4`; execution pending.
- SHA-256 identity recomputation: IMPLEMENTED; execution pending.
- Official Appendix B number vectors and RFC section 3 serialization sample: AUTHORED; execution pending.
- UTF-16 property-order, Unicode, duplicate-key, non-finite and lone-surrogate tests: AUTHORED; execution pending.
- Identity projection include/exclude, recipe fail-closed and event-ID mismatch tests: AUTHORED; execution pending.
- Dedicated schema-checked identity smoke bundle: CREATED; execution pending.
- Phase 4F local runner: CREATED; execution pending.
- Phase 4E integration: BLOCKED UNTIL 4F ACCEPTANCE.
- Target-Windows execution: PENDING.
- Strategy approval: NOT GRANTED.
- Live authorization: NOT GRANTED.
