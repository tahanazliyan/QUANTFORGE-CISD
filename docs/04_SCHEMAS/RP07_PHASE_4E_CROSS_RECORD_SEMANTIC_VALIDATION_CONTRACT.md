# RP-07 Phase 4E — Cross-Record Semantic Validation Contract

- Decision Record ID: `QF-CISD-RP07-PHASE-4E-SEMANTIC-VALIDATION-001`
- Version: 0.1.0
- Status: IMPLEMENTED / TARGET-WINDOWS SCHEMA VALIDATION PASSED / 13 SEMANTIC UNIT TESTS PASSED / COHERENT SEMANTIC BUNDLE PASSED
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Dependencies: RP-01 through RP-07 Phases 1–4D

## 1. Purpose

Phase 4E defines a deterministic semantic-validation layer above the already-passing Draft 2020-12 schema validator. Its responsibility is cross-record consistency: identity uniqueness, typed reference resolution, dataset/replay isolation, temporal availability, dependency graph integrity, correction/invalidation scope, and replay separation.

Schema validation remains a prerequisite. Semantic validation MUST NOT reinterpret malformed records, repair payloads, synthesize missing dependencies, or mutate historical events.

## 2. Validation boundary

The validation pipeline is ordered:

1. Parse JSON with duplicate-object-key rejection.
2. Validate each event against `CISD_EVENT_CONTRACTS.schema.json`.
3. Build immutable indexes for envelope event IDs and typed payload record IDs.
4. Resolve typed references in their exact dataset/replay lineage.
5. Validate temporal availability and causal order.
6. Validate dependency graph acyclicity and invalidation paths.
7. Validate lifecycle, freshness, eligibility, reevaluation and replay cross-record invariants.
8. Emit a deterministic machine-readable report.

A schema-invalid input is rejected before semantic checks. No semantic result may upgrade a schema failure.

## 3. Semantic bundle format

The validator consumes a dedicated bundle, not the schema smoke-case array:

```json
{
  "bundle_id": "semantic-bundle:<stable-id>",
  "bundle_version": "0.1.0",
  "events": [
    {
      "envelope": {},
      "payload": {}
    }
  ]
}
```

The bundle is a validation container only. It is not persisted as a domain event and does not create a new event identity namespace. Each event retains its own immutable envelope and payload.

Semantic fixtures use one complete coherent bundle per positive case. Negative cases mutate exactly one semantic invariant in a copy of a positive bundle. Fixtures must never rely on record ordering unless the relevant contract explicitly defines an ordered list (for example, an invalidation dependency path).

## 4. Canonical indexes and typed resolution

The validator builds the following indexes without mutating input:

- `event_id -> event`;
- `(event_type, domain_record_id) -> event`;
- `(dataset_lineage_id, event_id) -> event`;
- `(dataset_lineage_id, record_type, record_id) -> event`;
- `(dataset_lineage_id, dependency_edge_id) -> dependency edge`;
- `(dataset_lineage_id, lifecycle_record_id) -> lifecycle transition`;
- `(dataset_lineage_id, freshness_assessment_id) -> freshness assessment`;
- `(dataset_lineage_id, invalidation_record_id) -> invalidation record`;
- `(dataset_lineage_id, replay_manifest_id) -> replay manifest`.

The domain ID field is selected from a closed, versioned event-type registry. It is never inferred by scanning arbitrary string values.

A typed `RecordReference` resolves only when exactly one record matches both `record_type` and `record_id` in the declared dataset/replay lineage. Zero matches, multiple matches, unknown record types, or cross-lineage matches fail closed.

Duplicate event IDs or typed domain IDs with conflicting immutable content are identity conflicts. Exact duplicate delivery may be reported as idempotent duplication only when the full canonical event content is identical; the validator does not choose a winner.

## 5. Envelope time and availability invariants

All timestamps are canonical UTC strings ending in `Z`, parsed as timezone-aware instants.

For records with known availability:

- `recorded_at` MUST NOT precede `availability_time`.
- An evidence event MUST have become available no later than the consumer's declared evaluation cutoff.
- `UNKNOWN` availability is never eligible evidence.
- `SIMULATED_BAR_CLOSE` remains an explicit research assumption and is never relabeled as observed receipt.
- Market event time, source receipt/availability time, evaluation cutoff and persistence time remain distinct.
- A late correction cannot be backdated to the original candle or event time.

The validator does not introduce freshness TTLs, bar-count expiry, latency SLOs or per-timeframe thresholds.

## 6. Dataset and replay lineage

- Every typed reference and dependency edge is resolved within the same `dataset_lineage_id`.
- A reference crossing dataset lineage is invalid even if its record ID matches.
- A replay-derived event carrying `replay_manifest_id` must resolve that manifest and use its declared `output_dataset_lineage_id`.
- A `CORRECTED_DATASET` manifest must declare its correction event IDs; each must resolve to a `SOURCE_CORRECTION` event in the permitted input/correction lineage.
- Corrected replay output lineage must be distinct from the as-known lineage it corrects.
- An `AS_KNOWN_AT_TIME` manifest cannot declare correction event IDs.
- A changed replay cutoff, input lineage, correction set, contract or policy version is a new manifest; old event/decision identities are not rewritten.

The validator verifies lineage references and declared separation. It does not rerun the full market-data replay engine in Phase 4E.

## 7. Lifecycle chain invariants

- The first recorded lifecycle transition for a subject may omit both `from_state` and `predecessor_lifecycle_record_id`.
- A subsequent transition MUST provide both.
- The predecessor must resolve in the same dataset lineage and refer to the same `subject_ref`.
- The predecessor's `to_state` must equal the new transition's `from_state`.
- Transition time must be strictly later than the predecessor transition time.
- A predecessor chain cannot branch or cycle.
- `INVALIDATED` requires a matching causal invalidation record for the subject.
- The validator does not invent a universal lifecycle state graph. Subject-family transition policies remain separately versioned.

## 8. Freshness and eligibility evidence invariants

For `FRESHNESS_ASSESSMENT`:

- Every `evidence_event_id` resolves in the same dataset lineage.
- Every evidence event is available by `evaluation_cutoff`.
- Optional `source_revision_ids` resolve to exact source candle revisions in the same lineage.
- `assessed_at` cannot precede `evaluation_cutoff`.
- `UNKNOWN` is never normalized to `STALE` or `FRESH`.
- `NOT_APPLICABLE` requires an explicit reason code.

For `CONSUMER_ELIGIBILITY_DECISION`:

- Every evidence event resolves in the same dataset lineage and is available by `evaluation_cutoff`.
- Every referenced freshness assessment resolves in the same lineage and has the same subject/evidence context required by the consumer record.
- A recorded `ELIGIBLE` decision is semantically inconsistent if any required evidence has `UNKNOWN` availability, is unavailable at cutoff, is invalidated at that cutoff, or has a required freshness state other than `FRESH`.
- `PENDING` and `INELIGIBLE` remain distinct decisions and require their recorded reason codes.
- The generic validator checks consistency of the recorded decision and evidence. It does not independently decide the strategy-specific C1/C2 rules, validate a consumer's complete policy artifact, or grant trading/risk/AutoTrading authorization.

## 9. Dependency graph invariants

Each `DEPENDENCY_EDGE_RECORDED` contributes exactly one directed edge:

`upstream_ref -> downstream_ref`

- Both endpoints resolve uniquely in the same dataset lineage.
- Self-edges are rejected.
- The graph is acyclic within each dataset/replay lineage.
- A direct edge is not synthesized from transitive reachability.
- Upstream availability cannot be later than the downstream event's applicable evaluation cutoff/creation time.
- Conflicting duplicate edge IDs are identity conflicts.
- Envelope causation/correlation metadata does not replace this graph.

## 10. Invalidation path invariants

The `dependency_edge_ids` array in an invalidation record is an ordered directed path from `cause_ref` to `target_ref`.

- The first edge's upstream endpoint equals `cause_ref`.
- Each edge's downstream endpoint equals the next edge's upstream endpoint.
- The final edge's downstream endpoint equals `target_ref`.
- Every edge resolves in the same dataset lineage.
- The path contains no repeated edge or node.
- A missing or ambiguous path blocks only the affected projection boundary; it does not authorize global invalidation.
- The validator does not invalidate descendants merely because they are later in time or share an instrument/timeframe.

## 11. Reevaluation invariants

- `trigger_event_id` resolves to an event in the declared lineage or to an explicitly permitted correction trigger lineage.
- Every referenced invalidation record resolves and its target is included in the reevaluation target set.
- Prior and resulting record references resolve with exact types and lineage.
- Prior records remain present and immutable.
- Reevaluation cannot backdate the availability of resulting records.
- A reevaluation record does not itself assert that a result is eligible or correct.

## 12. Identity and determinism boundary

Phase 4E validates duplicate/conflicting IDs and deterministic index construction. Full RFC 8785 JCS identity-projection recomputation is a separate implementation gate and MUST NOT be claimed as complete until:

- the exact per-event identity projection registry is executable;
- duplicate JSON member names are rejected before object materialization;
- canonical decimal/tick identity is stable;
- the JCS implementation is verified against official test vectors;
- SHA-256 and family prefix recomputation tests pass;
- same-ID/different-projection quarantine tests pass.

No partial hash check may be described as full identity validation.

## 13. Stable finding codes

The first implementation must use stable machine-readable codes, including at minimum:

- `DUPLICATE_EVENT_ID_CONFLICT`
- `DUPLICATE_DOMAIN_RECORD_ID_CONFLICT`
- `REFERENCE_NOT_FOUND`
- `REFERENCE_AMBIGUOUS`
- `REFERENCE_TYPE_MISMATCH`
- `CROSS_DATASET_REFERENCE`
- `UNKNOWN_AVAILABILITY_USED`
- `EVIDENCE_AFTER_EVALUATION_CUTOFF`
- `RECORDED_BEFORE_AVAILABLE`
- `DEPENDENCY_SELF_EDGE`
- `DEPENDENCY_CYCLE`
- `DEPENDENCY_PATH_INVALID`
- `LIFECYCLE_PREDECESSOR_MISMATCH`
- `LIFECYCLE_CHAIN_CYCLE`
- `ELIGIBLE_WITH_INVALID_EVIDENCE`
- `REPLAY_MANIFEST_MISMATCH`
- `CORRECTED_REPLAY_LINEAGE_NOT_ISOLATED`

Finding ordering must be deterministic: sort by finding code, event ID, then stable JSON pointer/path.

## 14. Report contract

The report contains:

- validator name/version;
- input bundle ID/version;
- schema validator prerequisite result;
- event count and event-type counts;
- checked invariant families;
- deterministic findings with severity, code, event ID, reference/path and concise message;
- overall result: `SEMANTIC_VALIDATION_PASSED`, `SEMANTIC_VALIDATION_FAILED`, or `SEMANTIC_VALIDATION_BLOCKED`.

A pass means only that the implemented Phase 4E invariants passed for the supplied bundle. It does not prove strategy correctness, MQL5 compilation, backtest performance, broker execution or trading authorization.

## 15. Implementation order

1. Add semantic bundle schema/fixture format and closed event-type-to-domain-ID registry.
2. Implement immutable indexes and typed reference resolution.
3. Implement temporal availability and lineage checks.
4. Implement dependency DAG and invalidation path checks.
5. Implement lifecycle/freshness/eligibility/reevaluation/replay checks.
6. Add one coherent positive bundle and isolated negative mutations for every finding family.
7. Add unit tests for deterministic ordering, duplicate delivery and conflicting identity.
8. Add `validate_semantics.py` to the local validation pipeline after schema validation.
9. Execute both validators on the user's isolated Windows environment and capture the report using the Clipboard report helper.
10. Update the reference-model coverage matrix and control-center roadmap from actual evidence.

No MQL5 EA entry point or Arena Agent execution is authorized by Phase 4E completion alone.


## 16. Initial implementation baseline — 2026-11-21

Created on `assistant/direct-development`:

- `tools/cisd-validation/validate_semantics.py`: strict JSON parsing (duplicate-key and non-finite-number rejection), Draft 2020-12 schema prerequisite, closed event-type/domain-ID registry, immutable event and typed-record indexes, typed reference resolution, canonical UTC time checks, point-in-time evidence checks, lifecycle predecessor/branch/cycle checks, freshness and eligibility consistency, dependency DAG and ordered invalidation-path checks, reevaluation reference checks, and replay-manifest lineage checks.
- `tools/cisd-validation/semantic_smoke_bundle.json`: one coherent positive bundle containing source revision, lifecycle transition, freshness assessment, eligibility decision, dependency edge, and an as-known replay manifest.
- `tools/cisd-validation/test_validate_semantics.py`: unit probes for the coherent positive bundle and isolated negative mutations covering missing references, UNKNOWN availability, dependency cycles, stale eligibility evidence, lifecycle predecessor mismatch, duplicate domain identity, replay output-lineage mismatch, deterministic finding ordering, exact duplicate-delivery idempotency, same-event-ID content conflict, cross-dataset reference rejection, and typed-reference mismatch.
- `Run-LocalValidation.ps1`: pipeline now gates MetaEditor compilation on schema validation, semantic unit tests, and semantic bundle validation, in that order.
- `Run-SchemaValidationWithClipboard.ps1`: legacy filename retained; now captures all Phase 4E gates in a report file and Clipboard, plus a machine-readable semantic JSON report.

**Execution status:** All files are committed to the development branch, but no local Python execution evidence has yet been received for this initial implementation. The validator, unit tests, and coherent bundle are therefore `CREATED / NOT_EXECUTED`, not VALIDATED.

**Explicit implementation boundary:** This first validator does not recompute RFC 8785 JCS event identities or SHA-256 family IDs; it does not fully re-evaluate RP-01 seven-candle geometry, RP-02/RP-04 structural selectors, RP-03 transition authority, RP-05 BOS/MSS/consumption epochs, strategy C1/C2 qualification, or broker/trading permissions. Those remain separate semantic/reference-model gates. A semantic pass can certify only the implemented Phase 4E checks against the supplied bundle.


## 13. Target-Windows execution evidence

**Evidence source:** user-executed PowerShell report, 2026-11-21; synchronized development-branch commit `35ac0b28acdc0167f45955b0e15307e83a0d75aa`.

| Gate | Observed result |
|---|---|
| Safe development-branch sync | `SYNCED`, exit 0 |
| Working tree after sync | `CLEAN` |
| Draft 2020-12 schema definitions | 103 |
| Positive schema fixtures | 31/31 accepted |
| Negative schema probes | 39/39 rejected |
| Schema validator | `SCHEMA_VALIDATION_PASSED`, exit 0 |
| Semantic unit tests | 13/13 passed, exit 0 |
| Coherent semantic bundle | 6 events, 9 invariant families, 0 findings |
| Semantic bundle status | `SEMANTIC_VALIDATION_PASSED`, exit 0 |

The executed bundle covered identity indexes, typed references, temporal availability, lifecycle chains, freshness and eligibility, dependency DAG, invalidation paths, reevaluation and replay lineage.

**Evidence boundary:** this is a successful execution of the current Phase 4E schema prerequisite, authored unit-test suite and coherent smoke bundle. It does not establish exhaustive coverage of every RP-06 edge case, RFC 8785/JCS identity recomputation, RP-01 through RP-05 specialist semantic correctness, C1/C2 strategy qualification, MQL5 compilation, Strategy Tester correctness, broker execution or trading authorization.

The semantic validator remains report-only and does not repair, mutate, authorize or execute trades.
