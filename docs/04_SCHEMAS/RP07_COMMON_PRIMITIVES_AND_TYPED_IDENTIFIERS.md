# RP-07 Phase 3 — Common Primitives & Typed Identifier Design

- Decision Record ID: `QF-CISD-RP07-COMMON-PRIMITIVES-TYPED-IDS-001`
- Version: 0.1.0
- Package: RP-07 — Schema & Invariant Engineering
- Status: ARCHITECTURE DECIDED / COMMON SCHEMA IMPLEMENTED / INITIAL DOMAIN UNION PARTIALLY INTEGRATED / FULL VALIDATION PENDING
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Parent: `RP07_CANONICAL_EVENT_ENVELOPE_IDENTITY_ARCHITECTURE.md`

## 1. Purpose and boundary

This decision record defines the shared primitive domains, identifier families, temporal representation, and compatibility boundary required before implementing the RP-07 JSON Schema. It translates RP-01 through RP-06 decisions into schema design without changing their semantics.

This phase is architecture/specification only. It does not modify the existing event schema, approve strategy requirements, implement an identity generator, or authorize trading.

## 2. Normative design decisions

### RP07-PRIM-D1 — Preserve domain separation

The following domains are distinct and MUST remain distinct in types, fields, validation, and consumers:

| Domain | Canonical type | Values |
|---|---|---|
| Strategy/setup direction | `SetupDirection` | `BULLISH`, `BEARISH` |
| Legacy setup direction | `Direction` | Existing legacy alias/definition; unchanged |
| Structural direction | `StructuralDirection` | `UNKNOWN`, `NEUTRAL`, `BULLISH`, `BEARISH`, `CONFLICTED` |
| Record lifecycle | `LifecycleState` | `CANDIDATE`, `CONFIRMED`, `REJECTED`, `SUPERSEDED`, `INVALIDATED` |
| Freshness assessment | `FreshnessState` | `FRESH`, `STALE`, `UNKNOWN`, `NOT_APPLICABLE` |
| Consumer eligibility | `EligibilityDecision` | `ELIGIBLE`, `INELIGIBLE`, `PENDING` |
| Source availability | `AvailabilityBasis` | `OBSERVED_RECEIPT`, `SIMULATED_BAR_CLOSE`, `UNKNOWN` |
| Replay mode | `ReplayMode` | `AS_KNOWN_AT_TIME`, `CORRECTED_DATASET` |
| Consumption purpose | `ConsumptionPurpose` | `STRUCTURAL_BREAK_REFERENCE`, `CONTINUATION_BOS`, `PROTECTED_LEVEL_REVERSAL` |

No enum may absorb values from another row. In particular:
- `STALE`, `INVALIDATED`, `SUPERSEDED` are not structural directions.
- `CONSUMED` is a purpose/epoch-scoped fact, not lifecycle.
- `EXPIRED` is not a universal lifecycle value; a cutoff is handled by consumer eligibility policy.
- `LIVE_FORWARD` is not added to `ReplayMode`: live/forward operation is a separately declared lineage class, not a historical replay mode.
- `SetupDirection` is not widened with structural values.
- The existing legacy `Direction` definition remains `BULLISH` / `BEARISH`; migration is explicit, never an implicit rename.

### RP07-PRIM-D2 — Lifecycle vocabulary is closed and RP-06 exact

The lifecycle enum is exactly:
- `CANDIDATE`
- `CONFIRMED`
- `REJECTED`
- `SUPERSEDED`
- `INVALIDATED`

It does not include `CONSUMED`, `EXPIRED`, `STALE`, `ELIGIBLE`, or `PENDING`. Lifecycle transitions are append-only records. The enum describes a record's lifecycle fact, not a mutable universal envelope status.

### RP07-PRIM-D3 — Freshness and eligibility vocabulary

Freshness is evaluated at an explicit cutoff under a versioned consumer/source policy. `NOT_APPLICABLE` is legal only when the consuming contract explicitly permits it. Unknown or unapproved thresholds do not default to fresh.

Eligibility is an explicit decision record:
- `ELIGIBLE`
- `INELIGIBLE`
- `PENDING`

The schema may validate these local values; semantic validation must verify the evidence set, cutoff, policy versions, freshness assessments, lifecycle facts, and lineage.

### RP07-PRIM-D4 — Availability and replay vocabulary

Availability basis is exactly `OBSERVED_RECEIPT`, `SIMULATED_BAR_CLOSE`, or `UNKNOWN`.

- `OBSERVED_RECEIPT` requires a real observed receipt/availability timestamp.
- `SIMULATED_BAR_CLOSE` records an explicit research assumption and is not proof of historical receipt.
- `UNKNOWN` must not be used to pass point-in-time eligibility; `availability_time` is absent/null when genuinely unknown and this conditional rule is enforced semantically as well as structurally.
- Availability cannot be backdated after repair or late arrival.

Replay mode is exactly `AS_KNOWN_AT_TIME` or `CORRECTED_DATASET`. Live/forward lineage is declared separately in lineage metadata. A corrected replay has its own manifest, dataset lineage, identity scope, and consumption ledger.

### RP07-PRIM-D5 — Canonical timestamps

New domain records use a separate `CanonicalUtcTimestamp` primitive; the pre-existing `UtcTimestamp` remains legacy-compatible:
- JSON type: string.
- JSON Schema format: `date-time`.
- Persisted canonical representation MUST use the UTC designator `Z`; offset-bearing timestamps are normalized to UTC before persistence.
- The semantic validator MUST parse the timestamp, validate calendar correctness and UTC normalization, and reject malformed values even if a JSON Schema implementation does not assert `format`.
- Distinct fields remain distinct: event/market time, confirmation time, source receipt time, availability time, recorded time, and evaluation cutoff. The common envelope does not invent one universal `event_time`. The existing legacy `UtcTimestamp` definition continues to accept explicit offsets; only the new `CanonicalUtcTimestamp` requires the canonical `Z` suffix.

The schema's `format` keyword alone is not treated as sufficient validation.

### RP07-PRIM-D6 — Canonical decimal representation for new market-price payloads

New source/structural domain payloads use canonical decimal strings for exact prices and tick sizes, rather than binary floating-point JSON numbers.

Canonical decimal lexical rules:
- base-10 notation only; no exponent notation;
- no leading plus sign or unnecessary leading zeroes;
- no trailing fractional zeroes;
- zero is represented only as `0`;
- negative values are permitted by the generic decimal primitive; a positive-price specialization applies where the instrument/contract requires it.

Tick alignment and OHLC relations are semantic checks performed using exact decimal arithmetic against the applicable historical instrument specification. Numeric epsilon comparisons are prohibited.

The existing legacy `Price` and numeric fields are not silently retyped in-place. Legacy numeric payloads remain in their compatibility branch; new payloads use the canonical decimal primitive. A migration adapter must be explicit and loss-aware.

### RP07-PRIM-D7 — Stable typed identifier families

All identifiers are non-empty, opaque, case-sensitive strings at the common primitive layer. Schema-level aliases communicate semantic role; they do not claim that every ID is a UUID or SHA-256 digest.

The following typed aliases are defined for schema/reference clarity:
- `EventId`
- `SourceLineageId`
- `SourceObservationId`
- `CandleRevisionId`
- `DatasetLineageId`
- `ReplayManifestId`
- `SwingId`
- `StructuralBreakId`
- `TransitionSnapshotId`
- `ProtectedLevelId`
- `BOSRoleId`
- `MSSCandidateId`
- `MSSRoleId`
- `ConsumptionRecordId`
- `LifecycleRecordId`
- `FreshnessAssessmentId`
- `EligibilityDecisionId`
- `CorrectionRecordId`
- `DependencyEdgeId`
- `InvalidationRecordId`
- `ReevaluationRecordId`
- `PolicyId`
- `ContractId`
- `ProducerId`
- `InstrumentId`
- `ReasonCode`
- `CorrelationId`

Each alias references the shared non-empty identifier primitive. Prefix-specific validation may be added only where the identity recipe for that family has been specified and versioned. Provider-issued source IDs and locally generated IDs must both remain representable; the schema must not force source IDs into the derived-event hash format.

### RP07-PRIM-D8 — Deterministic derived IDs and source IDs are different

Derived event IDs follow RP07-ENV-D3: versioned canonical identity projection, RFC 8785 JCS, UTF-8, SHA-256, family-specific prefix, full lowercase digest, no truncation. Source observation/revision identifiers remain governed by their source identity contract and may be provider-issued.

The schema validates the lexical shape available for a family, but recomputation, projection completeness, collision detection, and same-ID/different-content quarantine are semantic-validator responsibilities.

### RP07-PRIM-D9 — Canonical instrument and timeframe references

New records identify instruments by stable `InstrumentId`, not by display symbol alone. A display symbol is optional descriptive metadata and is not an identity key. Venue/feed/source scope and historical contract/specification version remain explicit where they affect identity or price interpretation.

The existing timeframe vocabulary is preserved for compatibility:
`M1`, `M5`, `M15`, `M30`, `H1`, `H4`, `D1`, `W1`, `MN1`.

A timeframe is not inferred from a display string, candle duration, or another event's payload.

### RP07-PRIM-D10 — Typed references and policy provenance

References use semantic typed fields and exact IDs:
- `ContractReference`: `contract_id`, `contract_version`.
- `PolicyReference`: `policy_id`, `policy_version`.
- `SourceLineageReference`: `source_lineage_id`.
- `DatasetLineageReference`: `dataset_lineage_id`.
- `ReplayManifestReference`: `replay_manifest_id`.

A reference's existence and exact version resolution are semantic checks. Missing required policy/contract references fail closed. A generic string cannot be substituted for a required typed reference merely because it is non-empty.

### RP07-PRIM-D11 — Event envelope conditional requirements

The common envelope remains separate from payload and contains the Phase 2 fields:
- `event_id`
- `event_type`
- `identity_recipe_version`
- `schema_version`
- `semantic_contract_id`
- `semantic_contract_version`
- `policy_refs` when materially applicable/required
- `producer_id`
- `producer_version`
- `recorded_at`
- `availability_time`
- `availability_basis`
- `source_lineage_id` when source-scoped
- `dataset_lineage_id` for derived/evaluated records
- `replay_manifest_id` for replay-derived records
- optional `causation_event_ids`
- optional `correlation_id`

Conditional rules:
1. `availability_basis=OBSERVED_RECEIPT` requires non-null `availability_time`.
2. `availability_basis=SIMULATED_BAR_CLOSE` requires non-null assumed `availability_time` and an explicit versioned `availability_assumption_ref` using `PolicyReference`; the reference resolves to the research/assumption provenance.
3. `availability_basis=UNKNOWN` must not carry a fabricated availability timestamp and cannot pass point-in-time consumer eligibility.
4. Replay-derived records require exact dataset lineage and replay manifest references.
5. Derived records require exact dataset lineage.
6. Source ingestion records use source-lineage identity and do not fabricate replay manifests.
7. `recorded_at` is persistence time and is never substituted for source receipt or availability.
8. No mutable universal `status` or `lifecycle_state` is added to the envelope.

### RP07-PRIM-D12 — Legacy CISD compatibility is a separate branch

The existing schema inventory is exact and must be preserved:
- `CandleSnapshot`
- `DeliveryRun`
- `CISDEvent`
- `LiquidityLevel`
- `SweepEvent`
- `DisplacementEvidence`
- `FVGEvent`
- `HTFBiasSnapshot`
- `ModelQualification`

The current root schema is an untagged `oneOf` over those nine definitions. These records do not currently carry a common `event_type` plus `envelope`/ `payload` split. Their existing property names, required fields, numeric price representation, enums, and standalone shape are legacy compatibility facts.

Therefore:
- do not silently wrap historical records in a newly invented envelope;
- do not infer historical `event_type`, producer, availability basis, source lineage, dataset lineage, replay manifest, or receipt timestamps when absent;
- do not rename legacy `Direction` or alter legacy enum values in-place;
- preserve a clearly named legacy branch/definition during schema evolution;
- introduce the new tagged domain-event record as a separate branch with explicit discriminator and payload mapping;
- any migration adapter must declare which fields are genuinely observed, which are transformed, and which are unavailable; missing historical facts remain missing/unknown.

## 3. Reusable schema definitions and implementation status

The implementation phase should add reusable definitions corresponding to:
- primitives: `NonEmptyIdentifier`, `CanonicalDecimal`, `PositiveCanonicalDecimal`, legacy `UtcTimestamp`, and new `CanonicalUtcTimestamp`;
- domain enums: `SetupDirection`, `StructuralDirection`, `LifecycleState`, `FreshnessState`, `EligibilityDecision`, `AvailabilityBasis`, `ReplayMode`, `ConsumptionPurpose`;
- references: `ContractReference`, `PolicyReference`, `SourceLineageReference`, `DatasetLineageReference`, `ReplayManifestReference`;
- typed identifier aliases listed in RP07-PRIM-D7;
- `EventEnvelope`, `DomainEventRecord`, and a separately retained legacy record union.

The common primitives, enums, references, typed identifier aliases, `InstrumentIdentity`, `EventType`, and `EventEnvelope` are present in the current schema. Phase 4B has added the first three typed payloads and their discriminator wrappers; remaining domain-event payload families are not yet implemented.

## 4. Validation boundary

### JSON Schema responsibilities
- local types, required fields, enums, lexical patterns, array uniqueness and object boundaries;
- envelope/payload shape and exact discriminator-to-payload mapping;
- conditional required fields expressible through `if/then/else`;
- preserve legacy payload definitions and strictness.

### Semantic validator responsibilities
- canonical timestamp parsing and UTC normalization;
- decimal canonicalization, exact tick alignment and OHLC relations;
- identity recipe recomputation and collision handling;
- instrument/source/calendar/timeframe compatibility;
- availability basis and evaluation-cutoff eligibility;
- exact contract/policy version resolution;
- replay/dataset lineage consistency;
- dependency graph closure, acyclicity and causal ordering;
- lifecycle/freshness/eligibility consistency;
- BOS/MSS predicates and source-evidence deduplication;
- purpose/epoch consumption uniqueness;
- correction immutability and replay isolation.

## 5. JSON Schema composition and compatibility constraints

The implementation must remain Draft 2020-12. The root must discriminate new records by explicit `event_type`; the selected branch must constrain both the discriminator and payload schema. Payload shape alone must never select a domain event type.

Composition must be tested for the interaction of `$ref`, `oneOf`, `allOf`, `if/then/else`, and `unevaluatedProperties`. In particular, a closed payload definition composed through references must not accidentally reject envelope properties or accidentally permit unknown properties. The legacy root union must remain independently valid.

The exact root arrangement is an implementation detail to be validated with positive and negative fixtures; this record does not assume that a particular `unevaluatedProperties` placement is correct without tests.

## 6. Deferred items

The following remain deferred and must not be guessed in schema:
- numeric freshness thresholds and heartbeat/latency SLOs;
- provider trust ranking and authoritative conflict arbitration;
- retention, archive and compaction policy;
- final provider-specific source-ID lexical formats;
- final instrument symbology/venue canonicalization registry;
- persistence technology and graph storage;
- empirical strategy/freshness validation;
- migration of old numeric prices where exact source precision is unavailable.

## 7. Acceptance criteria for Phase 3

1. Domain enum separation is explicit and matches RP-03/RP-05/RP-06.
2. Legacy `Direction`, `Price`, and nine root event definitions are preserved.
3. Source identifiers are not forced into derived SHA-256 identity syntax.
4. New domain price representation avoids binary floating-point equality.
5. UTC timestamps have a clear lexical and semantic validation boundary.
6. Availability and replay conditional rules are explicit.
7. Envelope fields remain free of mutable universal status.
8. Legacy records are not backfilled with unobserved metadata.
9. Schema implementation must follow the recorded design and compatibility inventory; implementation status is tracked by phase-specific evidence notes.
10. Deterministic fixtures are planned for every conditional and compatibility boundary.

## 8. Phase 3 status

- Common primitive architecture: DECIDED.
- Direction/lifecycle/freshness/eligibility/availability/replay enum domains: DECIDED.
- Canonical decimal representation for new domain payloads: DECIDED.
- Typed identifier families and source/derived identity separation: DECIDED.
- Legacy nine-event compatibility boundary: INVENTORIED / DECIDED.
- EventEnvelope conditional field contract: SPECIFIED.
- Common primitive and EventEnvelope definitions: IMPLEMENTED IN SCHEMA; first three typed domain-event payload mappings PARTIALLY INTEGRATED under RP-07 Phase 4B.
- JSON Schema validator execution: NOT_RUN; JSON syntax and targeted structural preservation checks only.
- Identity generator/reference model: NOT_IMPLEMENTED.
- Deterministic tests: NOT_CREATED.
- Independent review: NOT_COMPLETED.
- Local Windows execution: NOT_EXECUTED.
- Empirical validation: NOT_PERFORMED.
- Strategy approval: NOT_GRANTED.
- Live authorization: NOT_GRANTED.


## Phase 4A implementation note — Common schema definitions (historical phase snapshot)

The shared primitive definitions, domain enums, typed identifier aliases, typed references, instrument identity shape, event-type registry, and `EventEnvelope` have now been added to `CISD_EVENT_CONTRACTS.schema.json` under Draft 2020-12. The nine legacy definitions and the existing root `oneOf` remain unchanged. This is an additive schema change; the new envelope is not yet connected to a root domain-event union because strict event-type-to-payload branches are not yet defined.

- Schema JSON parse: PASS.
- Targeted definition-presence checks: PASS.
- Legacy definition preservation: PASS.
- Legacy root union branch count: 9 (unchanged).
- Full Draft 2020-12 validator: NOT_RUN.
- Conditional envelope behavior fixtures: NOT_CREATED / NOT_RUN.
- Semantic validation: NOT_IMPLEMENTED.


## Phase 4B integration update — Source and Swing payloads

The current schema now contains `SourceCandleRevisionPayload`, `SourceCorrectionPayload`, and `SwingConfirmationPayload`, each bound to its exact event discriminator through a strict wrapper. The root `oneOf` contains ten branches: the nine legacy branches plus the new `DomainEventRecord` union. The union currently contains only these three event families; no permissive generic payload was added.

The envelope now requires `source_lineage_id` for these three event families and `dataset_lineage_id` for derived Swing evidence. `SIMULATED_BAR_CLOSE` requires `availability_assumption_ref`; observed source/correction records require their corresponding payload receipt timestamp.

The canonical decimal lexical pattern was corrected after targeted testing exposed that the earlier pattern rejected valid fractional values. The generic primitive now accepts signed canonical decimals, while `PositiveCanonicalDecimal` rejects zero and negative values.

- Schema JSON parse after updates: PASS.
- Targeted decimal lexical smoke cases: PASS.
- Full Draft 2020-12 validator: NOT_RUN.
- Positive/negative schema fixtures: NOT_CREATED.
- Semantic validator: NOT_IMPLEMENTED.
- Reference-model tests and local execution: NOT_CREATED / NOT_EXECUTED.
