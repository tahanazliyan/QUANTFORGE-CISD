# RP-07 — Schema & Invariant Engineering: Gap Analysis

- Record ID: QF-CISD-RP07-SCHEMA-GAP-ANALYSIS-001
- Version: 0.1.0
- Status: AUDIT BASELINE COMPLETE / RP-07 PHASE 4B PARTIAL SCHEMA MIGRATION IMPLEMENTED / FULL VALIDATION PENDING
- Package: RP-07 — Schema & Invariant Engineering
- Branch: assistant/direct-development
- Audit date: 2026-11-21
- Authority: Delegated technical and strategy-semantic authority under QF-CISD-GOV-TECH-AUTHORITY-001
- Prerequisites: RP-01 through RP-06

## 1. Purpose and scope

This record audits the current JSON Schema and semantic-invariant layer against the normative decisions in RP-01 through RP-06. It identifies missing event families, incomplete temporal/provenance representation, domain conflation risks, and the work required before schema migration.

This is a gap analysis, not an approval of a final serialized event model. It does not implement a validator, modify the existing schema, approve strategy requirements, or authorize live trading.

## 2. Evidence snapshot

The audit was performed against `assistant/direct-development` and the following exact source blobs:

| Source | Blob SHA |
|---|---|
| `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json` | `c00cc6801e3436df66b545e2a67202548ffb9d8c` |
| `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md` | `97f16702e320972265a86fe13631315d8a9e7c29` |
| `docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` | `042cf3e630b89d3433290e559124dd25d9ab01a8` |
| `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` | `7a507d9afd9e406f16d2e152bba328b80a3d39d6` |
| `docs/04_SCHEMAS/STRUCTURAL_BREAK_EVENT_CONTRACT.md` | `c7c83a536ed03ad1f1bbe78e3d0a470b17afcf81` |
| `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md` | `9847aa43dcda14eb78c08e0ea122ea2ed145d3e4` |
| `docs/04_SCHEMAS/MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md` | `0f4facefd358cf089ce0f3a4be74270a40406fa8` |
| `docs/04_SCHEMAS/STRUCTURAL_DECISION_CONSOLIDATION_REGISTER.md` | `d7a68f14fa991a2b56591e6e7876feaaa9c4e825` |
| `docs/08_VALIDATION/CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md` | `96f68d9e6f4b7222dc5e2e58ca77b698ba9d5159` |
| `docs/04_REQUIREMENTS/CISD_REQUIREMENTS_REGISTER.md` | `80cf7231415a21212cd89786a197f68c102a87a2` |

The development branch compared with `main` is 138 commits ahead and 0 behind at audit time. No merge or change to `main` was performed.

## 3. Current schema inventory

The existing Draft 2020-12 schema defines these 14 entries under `$defs`:

- UtcTimestamp
- Price
- NonNegativeNumber
- Direction
- Timeframe
- CandleSnapshot
- DeliveryRun
- CISDEvent
- LiquidityLevel
- SweepEvent
- DisplacementEvidence
- FVGEvent
- HTFBiasSnapshot
- ModelQualification

The current schema is therefore an initial CISD/setup-event schema, not a complete serialization contract for the decided structural state machine and lifecycle architecture.

## 4. Gap register

### G-01 — Missing canonical source and structural evidence records

**Severity: BLOCKER**

The schema has no dedicated records for the RP-01 source-revision model or the RP-01/RP-02 Swing identity and confirmation model.

Missing semantic families include:

- immutable source observation/revision and correction provenance;
- source/feed identity and instrument-specification snapshot;
- SwingHigh/SwingLow confirmation identity and exact seven-candle evidence window;
- explicit source-window lineage and point-in-time eligibility metadata.

A generic `CandleSnapshot` with `source_id` and `source_hash` does not represent all required revision, receipt, recording, calendar, availability-basis and correction facts.

### G-02 — Missing structural break and transition records

**Severity: BLOCKER**

The schema has no first-class records for:

- `StructuralBreakEvent`;
- `StructuralTransitionSnapshot`;
- active Protected High/Low identity and protection epoch;
- continuation-level selection and accepted BOS role;
- MSS candidate and accepted MSS role;
- directional-state epoch and transition lineage.

These must be separate typed records. A raw break is evidence; BOS/MSS are semantic roles; Structural Transition is the canonical directional authority. They must not be represented as one overloaded event.

### G-03 — Direction domain is too narrow and semantically overloaded

**Severity: BLOCKER**

The existing `Direction` enum contains only `BULLISH` and `BEARISH`. RP-03 requires the structural-state domain:

- `UNKNOWN`
- `NEUTRAL`
- `BULLISH`
- `BEARISH`
- `CONFLICTED`

The schema must distinguish at least:

1. setup/event direction (where only BULLISH/BEARISH may be meaningful);
2. canonical structural direction/state;
3. lifecycle state;
4. freshness state;
5. consumer eligibility decision.

Do not widen the existing setup-direction enum indiscriminately or collapse these domains into one enum. Introduce purpose-specific types with explicit names.

### G-04 — Missing lifecycle, freshness and consumer eligibility records

**Severity: BLOCKER**

RP-06 requires three independent dimensions:

- record lifecycle;
- freshness assessment;
- consumer eligibility.

The current schema does not define the required standalone records and policy references. It cannot faithfully serialize append-only lifecycle transitions, a versioned freshness assessment, or a model-specific eligibility decision with exact evidence IDs, cutoff and reason codes.

A historical record may remain valid as-known while being STALE for a later consumer cutoff. STALE must not be serialized as INVALIDATED. SUPERSEDED must not mean deleted. Consumption is a separate purpose/epoch-scoped fact, not a lifecycle replacement.

### G-05 — Missing append-only consumption and epoch records

**Severity: BLOCKER**

RP-02/RP-05 require purpose-scoped consumption, exact source identity and epoch scope. The schema currently has no canonical consumption record for:

- `STRUCTURAL_BREAK_REFERENCE`;
- `CONTINUATION_BOS`;
- `PROTECTED_LEVEL_REVERSAL`.

The serialized model must preserve `directional_state_epoch_id` and `protection_epoch_id` distinctly and prevent corrected replay from reusing the original lineage's consumption ledger.

### G-06 — Missing correction dependency graph representation

**Severity: BLOCKER**

RP-01/RP-06 require immutable source revisions and dependency-scoped invalidation. The schema does not represent:

- typed dependency edges;
- exact parent/source revision IDs;
- correction cause/provenance;
- invalidation/re-evaluation lifecycle facts;
- affected dependency closure and corrected-lineage identity.

A generic list of parent IDs is insufficient unless edge type, dependency role and lineage are explicit and semantically validated.

### G-07 — Missing replay manifest and dataset lineage

**Severity: BLOCKER**

The schema does not define a replay manifest capable of distinguishing:

- as-known replay;
- corrected-dataset replay;
- source dataset/revision lineage;
- evaluation cutoff and availability basis;
- strategy/contract/schema/policy versions;
- deterministic input ordering and parent replay identity.

Corrected replay must create a new immutable lineage and consumption ledger. It must never overwrite the original as-known replay.

### G-08 — Temporal model is incomplete

**Severity: HIGH**

The current schema's `availability_time` fields do not by themselves represent the RP-01 temporal model. The canonical data model must distinguish applicable values for:

- market event time;
- candle open/close time;
- confirmation time;
- source received/observed time;
- availability time and availability basis;
- system recorded time;
- evaluation cutoff/as-of time;
- correction received/available time.

Not every event requires every timestamp. Each event contract must declare which timestamps are required, optional or inapplicable. No historical availability may be backdated.

### G-09 — Root event union and strictness need redesign

**Severity: HIGH**

The current root `oneOf` union covers the initial event family and cannot validate the missing structural/lifecycle records. The migration must add a stable discriminator and typed event payloads without making structurally different event classes ambiguous.

Unknown fields must not be silently accepted in canonical persisted event records. Draft 2020-12 composition must be designed carefully: apply object closure at the final composed schema boundary, using `unevaluatedProperties` where appropriate rather than accidentally rejecting legitimate properties contributed by referenced/allOf subschemas.

### G-10 — Format and semantic validation boundary is underspecified

**Severity: HIGH**

Draft 2020-12 treats `format` as annotation by default unless the Format-Assertion vocabulary or validator configuration requires assertion behavior. Therefore a `format: date-time` declaration alone must not be treated as proof that the runtime validates timestamp syntax.

The validation design must explicitly define:

- schema-dialect/meta-schema validation;
- timestamp parsing and canonical UTC normalization;
- numeric/tick-size alignment;
- cross-field temporal and price invariants;
- cross-record identity and dependency invariants;
- deterministic semantic validation report format.

No schema-valid object is automatically a semantically valid market event.

### G-11 — Requirement traceability is not yet connected to schema fields

**Severity: HIGH**

The requirements register remains DRAFT/PROPOSED and its test families are marked NOT_CREATED. The schema migration must map each serialized requirement to:

- source decision/contract;
- requirement ID;
- schema definition and field;
- semantic invariant ID;
- positive and negative validation cases;
- reference-model test/evidence status.

Do not mark a requirement APPROVED, IMPLEMENTED or VERIFIED merely because a schema field exists.

### G-12 — Compatibility and schema version policy needs an explicit contract

**Severity: HIGH**

The existing schema has a single schema identifier and no complete event-envelope/schema-version compatibility policy for the new structural record families.

RP-07 must define how schema version, event type, event identity, contract version, policy version and replay lineage are recorded. A breaking schema change must not silently reinterpret historical persisted events. Migration/compatibility adapters must be explicit and versioned.

## 5. Normative design decisions for RP-07

The following design constraints are adopted for the RP-07 work:

1. Retain JSON Schema Draft 2020-12; do not change dialect during this package without a documented interoperability blocker.
2. Keep schema-shape validation separate from semantic and cross-record validation.
3. Use a canonical event envelope for persisted domain events, with typed payload definitions and an explicit discriminator.
4. Keep source observations, structural evidence, structural roles, transition snapshots, lifecycle facts, freshness assessments, eligibility decisions, consumption facts, correction facts and replay manifests as distinct semantic record families.
5. Keep setup direction, structural direction, lifecycle, freshness and eligibility as distinct types.
6. Preserve immutable identity and lineage. Corrections append facts; they do not mutate historical event payloads.
7. Keep timestamps and availability basis explicit and event-specific. Do not infer historical receipt time.
8. Use exact references to immutable source and dependency identities. Cross-record existence, compatibility, acyclicity and causal ordering belong to semantic validation.
9. Close canonical event objects against undeclared fields at the final composed schema boundary. Test schema composition before enforcing this across all definitions.
10. Treat `format` as an annotation unless the selected validator is explicitly configured for format assertion; independently test timestamp parsing.
11. Do not invent numeric freshness thresholds, provider trust rankings, retention policies, or broker-specific assumptions.
12. Preserve existing initial CISD event definitions through an explicit compatibility/migration plan; do not silently redefine old payloads.

## 6. Proposed schema family inventory

This is a planning inventory, not final schema naming or field approval.

| Family | Planned records |
|---|---|
| Common | EventEnvelope, SchemaVersion, ContractReference, PolicyReference, StableIdentity |
| Source evidence | SourceObservation, CandleRevision, InstrumentSpecificationSnapshot, DataQualityAssessment, CorrectionProvenance |
| Swing | SwingCandidate, SwingConfirmation, SwingEvaluation |
| Structural break | StructuralBreakEvent |
| Structural state | ProtectedLevelReference, StructuralTransitionSnapshot |
| Structural roles | BOSRole, MSSCandidate, AcceptedMSSRole |
| Consumption | ConsumptionRecord, ConsumptionPurpose, EpochReference |
| Lifecycle | LifecycleTransition, SupersessionRecord, InvalidationRecord |
| Freshness | FreshnessPolicyReference, FreshnessAssessment |
| Eligibility | ConsumerEligibilityDecision, EligibilityReason |
| Dependencies | DependencyEdge, DependencySetReference |
| Correction | SourceCorrectionRecord, DerivedInvalidationRecord, Re-evaluationRecord |
| Replay | ReplayManifest, DatasetLineageReference, ReplayOutputReference |

The final design may combine closely related records only where semantic identity and lifecycle remain unambiguous. It must not combine independent authority domains.

## 7. Required RP-07 work sequence

1. Complete this gap audit and freeze the evidence baseline.
2. Define canonical event envelope, identity, versioning and discriminator policy.
3. Define shared primitive and domain-specific enums without semantic collisions.
4. Define RP-01 source revision and Swing schemas.
5. Define RP-02 through RP-05 structural break, transition, protection, BOS/MSS and consumption schemas.
6. Define RP-06 lifecycle, freshness, eligibility, correction, dependency and replay schemas.
7. Define root event unions and compatibility policy.
8. Rewrite/extend the semantic invariant catalogue with stable invariant IDs.
9. Map requirements and decision records to schema fields and invariants.
10. Create schema-positive, schema-negative and cross-record validation fixtures.
11. Validate the schema against the Draft 2020-12 meta-schema and execute semantic validator tests.
12. Report implementation, local execution, independent review and empirical evidence separately.

## 8. Explicitly deferred

The following remain deferred and must not be invented during schema work:

- numeric freshness thresholds by source/instrument/timeframe/consumer;
- provider-specific correction trust ranking and conflict arbitration;
- retention, archival and compaction policy;
- broker-specific market-data guarantees;
- final production persistence technology;
- live operational position handling after a correction;
- strategy-owner approval of the overall strategy and requirements;
- live trading authorization.

## 9. Acceptance criteria

RP-07 gap-analysis acceptance:

- [x] Existing schema definitions inventoried.
- [x] Missing structural and lifecycle record families identified.
- [x] Domain-conflation risks identified.
- [x] RP-01 temporal/provenance gaps identified.
- [x] RP-06 correction/replay representation gaps identified.
- [x] Schema-versus-semantic validation boundary documented.
- [x] Deferred policy decisions preserved.
- [x] Canonical event envelope architecture specified (field-level JSON Schema pending).
- [ ] Structural and lifecycle schemas specified.
- [ ] Invariant catalogue updated.
- [ ] Requirements traceability updated.
- [ ] Draft 2020-12 meta-schema validation executed.
- [ ] Semantic validation tests executed.
- [ ] Independent review completed.

## 10. Status

- RP-07 phase 1 — Schema Gap Analysis: COMPLETE.
- RP-07 schema architecture: ENVELOPE/IDENTITY BASELINE DECIDED; payload-level schema specification pending.
- Existing JSON Schema: UNCHANGED.
- Existing invariant catalogue: UNCHANGED.
- Validator implementation: NOT_STARTED.
- Schema validation execution: NOT_EXECUTED.
- Semantic tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Strategy approval: NOT_GRANTED.
- Live authorization: NOT_GRANTED.


## 11. RP-07 Phase 2 — Canonical Event Envelope & Identity Architecture

Architecture record: `docs/04_SCHEMAS/RP07_CANONICAL_EVENT_ENVELOPE_IDENTITY_ARCHITECTURE.md` (QF-CISD-RP07-CANONICAL-ENVELOPE-IDENTITY-001 v0.1.0).

- Envelope and typed payload are separate.
- Event identity, event type, schema version, semantic contract version and policy references are independent.
- Deterministic identity uses a versioned canonical identity projection, RFC 8785 JCS, UTF-8 and SHA-256; delivery/recording metadata is excluded.
- Source revision IDs remain distinct from derived event IDs.
- Availability time and basis are explicit; event-family market timestamps remain in typed payloads.
- Replay/dataset lineage is explicit; corrected replay does not reuse as-known identity/consumption lineage.
- Causation/correlation metadata does not replace typed dependency edges.
- No mutable universal status/lifecycle field is permitted in the common envelope.
- Schema composition and legacy compatibility are specified at architecture level.

Phase 2 status: ARCHITECTURE DECIDED / COMMON ENVELOPE IMPLEMENTED / INITIAL STRICT DOMAIN-EVENT MAPPING PARTIALLY IMPLEMENTED IN PHASE 4B.


## RP-07 Phase 3 — Common Primitives & Typed Identifiers

**Status: ARCHITECTURE DECIDED / COMMON DEFINITIONS IMPLEMENTED / FIRST DOMAIN PAYLOADS INTEGRATED**

Decision record:
`docs/04_SCHEMAS/RP07_COMMON_PRIMITIVES_AND_TYPED_IDENTIFIERS.md`
ID: `QF-CISD-RP07-COMMON-PRIMITIVES-TYPED-IDS-001`
Version: `0.1.0`

Phase 3 closes the common-type architecture gaps without editing the existing schema:
- Setup direction remains `BULLISH/BEARISH`; structural direction remains `UNKNOWN/NEUTRAL/BULLISH/BEARISH/CONFLICTED`.
- Lifecycle is exactly `CANDIDATE/CONFIRMED/REJECTED/SUPERSEDED/INVALIDATED`; consumption and expiry are not universal lifecycle states.
- Freshness is `FRESH/STALE/UNKNOWN/NOT_APPLICABLE`; eligibility is `ELIGIBLE/INELIGIBLE/PENDING`.
- Availability basis is `OBSERVED_RECEIPT/SIMULATED_BAR_CLOSE/UNKNOWN`.
- Historical replay modes are `AS_KNOWN_AT_TIME/CORRECTED_DATASET`; live/forward is a separate lineage class.
- New domain prices use canonical decimal strings and exact decimal/tick arithmetic; legacy numeric price fields remain unchanged in the legacy branch.
- Typed identifier aliases are opaque non-empty IDs; provider source IDs are not forced into the derived SHA-256 identity recipe.
- New timestamps are canonical UTC `Z` strings with semantic parsing; schema `format` alone is not treated as sufficient.
- EventEnvelope conditional requirements and exact typed references are specified.
- The nine existing untagged legacy root records are inventoried and preserved as a separate compatibility branch; no unobserved metadata is backfilled.

Phase 3 architecture was implemented additively in Phase 4A. Phase 4B then connected the first three typed payload families to the event envelope and root union while retaining the legacy branches. Full Draft 2020-12 validation and semantic fixtures remain pending.

### Updated gap disposition

- Gap 3 (direction domain conflation): architecture DECIDED; schema implementation pending.
- Gap 8 (temporal model): common UTC lexical/semantic boundary SPECIFIED; payload-specific temporal invariants remain semantic-validator work.
- Gap 9 (root event union/strictness): legacy inventory complete; tagged union architecture DECIDED; Draft 2020-12 composition still requires implementation tests.
- Gap 10 (format vs semantic validation): responsibilities DECIDED; executable validators pending.
- Gap 12 (compatibility/version policy): legacy branch and explicit migration boundary DECIDED; migration adapter not implemented.
- Common identifier, decimal, availability, replay and typed-reference definitions: architecture DECIDED; common schema implementation PRESENT. Canonical decimal fractional patterns were corrected and smoke-tested in Phase 4B.


## RP-07 Phase 4A — Additive common schema definitions

**Status: IMPLEMENTED ADDITIVELY / FULL VALIDATION PENDING**

The existing `CISD_EVENT_CONTRACTS.schema.json` now contains reusable definitions for canonical identifiers, canonical decimal strings, UTC timestamps, typed ID aliases, domain enums, typed policy/contract/lineage references, instrument identity, the Phase 2 event-type registry, and `EventEnvelope` with availability-basis conditionals.

Compatibility guard: the nine legacy event definitions and the original root `oneOf` remain unchanged. The new envelope is not yet connected to a root domain-event union; strict event-type/payload branches are a separate implementation step and must not be approximated with a permissive generic payload.

Validation evidence:
- JSON parse and targeted definition-presence checks: PASS.
- Legacy definition presence and root union branch count (9): PASS.
- Full Draft 2020-12 validation: NOT_RUN.
- Conditional behavior fixtures: NOT_CREATED / NOT_RUN.
- Semantic validation: NOT_IMPLEMENTED.


## RP-07 Phase 4B — Source and Swing Payload Contracts

**Decision record:** `docs/04_SCHEMAS/RP07_PHASE_4B_SOURCE_AND_SWING_PAYLOAD_CONTRACTS.md` v0.1.0.

**Current schema implementation:** `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`.

The semantic invariant catalogue was extended to v0.2.0 in `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md` to cover source revisions, corrections, seven-candle Swing confirmation and tagged envelope conditions.

Implemented typed payload definitions:
- `SourceCandleRevisionPayload`
- `SourceCorrectionPayload`
- `SwingConfirmationPayload`

Each payload is bound to one exact discriminator through a strict event wrapper. The root `oneOf` now contains ten branches: the original nine legacy records plus one `DomainEventRecord` union containing exactly these three event families. No generic catch-all payload is present.

Additional implementation constraints:
- all three event families require source lineage;
- Swing confirmation additionally requires dataset lineage;
- simulated availability requires a versioned assumption policy reference;
- observed source/correction events require their payload receipt timestamp;
- source revision identity is exactly provider-issued or locally monotonic;
- correction provenance is required;
- Swing source window is exactly seven unique revision IDs with pivot index 3 and 3/3 confirmation counts;
- canonical decimal patterns accept valid fractional values and the positive specialization rejects zero/negative values.

**Validation evidence:**
- JSON parse after schema updates: PASS.
- Targeted decimal regex boundary smoke cases: PASS.
- Six positive domain-event fixtures added (provider-issued and local-monotonic source revision identities, correction, Swing, UNKNOWN availability and SIMULATED_BAR_CLOSE availability); the fixture file contains 15 positive records including the nine legacy records.
- Twenty-two negative schema probes added to `tools/cisd-validation/validate_schema.py`.
- Full Draft 2020-12 validation: NOT_RUN.
- Fixture/validator execution: NOT_EXECUTED.
- Cross-record semantic validator: NOT_IMPLEMENTED.
- Reference-model implementation: NOT_IMPLEMENTED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Live authorization: NOT_GRANTED.
