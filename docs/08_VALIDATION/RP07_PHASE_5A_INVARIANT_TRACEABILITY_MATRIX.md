# RP-07 Phase 5A — Invariant Traceability Matrix

- Decision Record ID: `QF-CISD-RP07-PHASE-5A-TRACEABILITY-001`
- Version: 0.1.0
- Status: CONTRACT DESIGN RECONCILED / IMPLEMENTATION GAPS OPEN / NOT AN IMPLEMENTATION ACCEPTANCE
- Branch: `assistant/direct-development`
- Date: 2026-11-22
- Dependencies: RP-01 through RP-06 canonical decision records; RP-07 Phases 1–4F
- Companion architecture: `docs/04_SCHEMAS/RP07_PHASE_5_SPECIALIST_SEMANTIC_VALIDATION_ARCHITECTURE.md`
- Schema: `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`

## 1. Purpose

This matrix converts the decided RP-01 through RP-06 rules into independently auditable validation obligations. It connects each invariant to:

1. its normative authority;
2. the evidence required to recompute or verify it;
3. the current JSON Schema representation;
4. the responsible specialist validator;
5. deterministic test families; and
6. the current evidence-sufficiency disposition.

A rule marked DECIDED is a settled semantic rule. It does not imply that the current schema, event bundle, registry or validator contains enough evidence to prove that rule. Likewise, a schema field mapping does not prove semantic correctness.

This document is a traceability baseline, not approval to change canonical RP-01..RP-06 semantics or begin live trading implementation.

## 2. Normative authority and precedence

| Domain | Normative authority | Specialist owner |
|---|---|---|
| RP-01 Source evidence and Swing | `SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md`; `SWING_CONFIRMATION_CONTRACT.md` | Source & Swing Validator |
| RP-02 Break reference | `RP02_BREAK_REFERENCE_DECISIONS.md`; `STRUCTURAL_BREAK_EVENT_CONTRACT.md` | Break Reference Validator |
| RP-03 Directional authority | `RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md`; `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` | Directional Authority Validator |
| RP-04 Protected structure | `RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md` | Protected Structure Validator |
| RP-05 Continuation/BOS/MSS/consumption | `RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md` | Continuation/BOS/MSS Validator |
| RP-06 Lifecycle/freshness/correction/replay | `RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md`; Phase 4D and 4E contracts | Lifecycle/Replay Validator |

Precedence:
1. DECIDED RP-01..RP-06 decision records and their normative contracts.
2. RP-07 schema serialization; schema shape cannot override domain semantics.
3. Phase 4E generic cross-record integrity and Phase 4F identity verification.
4. Draft catalogues such as `CISD_EVENT_INVARIANTS.md` and the reference-model coverage matrix are supporting catalogues, not independent authorities where they conflict with a DECIDED record.
5. Historical proposals, old code, examples and test expectations cannot silently supersede canonical decisions.

No validator may invent a missing threshold, fallback, tie-break, ordering rule or selector policy.

## 3. Status vocabulary

| Status | Meaning |
|---|---|
| DECIDED | Canonical semantic rule is settled. |
| FIELD_MAPPED | Current schema contains an identifiable field or record mapping; semantic proof may still be required. |
| PARTIAL_MAPPING | Some evidence is represented, but at least one proof input or auditable relationship is not yet established. |
| EVIDENCE_GAP | The required fact or authoritative artifact is not demonstrated as present or resolvable in the current event bundle/registry contract. |
| TEST_DESIGN_PENDING | Required deterministic tests have not yet been fully specified. |
| BLOCKED | A required authority, source, policy, registry or dataset completeness fact is missing or ambiguous. |
| VERIFIED | Reserved for a completed implementation with actual target-environment execution evidence and independent review. It is not assigned in this initial matrix. |

A status can contain more than one label where appropriate, for example `DECIDED / PARTIAL_MAPPING / TEST_DESIGN_PENDING`.

## 4. Schema map baseline

The current schema is Draft 2020-12 with 103 definitions and a root `oneOf` containing nine legacy records plus `DomainEventRecord`. The domain-event union contains 16 event types:

- `SOURCE_CANDLE_REVISION`
- `SOURCE_CORRECTION`
- `SWING_CONFIRMATION`
- `STRUCTURAL_BREAK`
- `STRUCTURAL_TRANSITION_SNAPSHOT`
- `BOS_ROLE`
- `MSS_CANDIDATE`
- `MSS_ROLE_ACCEPTED`
- `CONSUMPTION_RECORDED`
- `LIFECYCLE_TRANSITION`
- `FRESHNESS_ASSESSMENT`
- `CONSUMER_ELIGIBILITY_DECISION`
- `DEPENDENCY_EDGE_RECORDED`
- `INVALIDATION_RECORDED`
- `REEVALUATION_RECORDED`
- `REPLAY_MANIFEST`

Common paths:
- Root union: `#/oneOf`.
- Domain event union: `#/$defs/DomainEventRecord/oneOf`.
- Envelope: `#/$defs/EventEnvelope`.
- Source candle: `#/$defs/SourceCandleRevisionPayload`.
- Source correction: `#/$defs/SourceCorrectionPayload`.
- Swing: `#/$defs/SwingConfirmationPayload`.
- Raw break: `#/$defs/StructuralBreakPayload`.
- Direction snapshot: `#/$defs/StructuralTransitionSnapshotPayload`.
- BOS/MSS/consumption: `#/$defs/BOSRolePayload`, `#/$defs/MSSCandidatePayload`, `#/$defs/MSSRoleAcceptedPayload`, `#/$defs/ConsumptionRecordedPayload`.
- RP-06 records: `#/$defs/LifecycleTransitionPayload`, `#/$defs/FreshnessAssessmentPayload`, `#/$defs/ConsumerEligibilityDecisionPayload`, `#/$defs/DependencyEdgeRecordedPayload`, `#/$defs/InvalidationRecordedPayload`, `#/$defs/ReevaluationRecordedPayload`, `#/$defs/ReplayManifestPayload`.

The source inspection used for this reconciliation was the development-branch schema at the Phase 4F baseline. Exact property paths below are JSON Pointers relative to the named definition.

Phase 5B-3 adds a separate Draft 2020-12 schema at docs/04_SCHEMAS/RP07_EVIDENCE_ARTIFACTS.schema.json (70 definitions / 12 top-level record families at the current authored baseline). The primary event schema remains at 103 definitions, 10 root branches and a 16-type DomainEventRecord union. These Phase 5B-3 changes are committed but not yet locally validated on Windows.

## 5. RP-01 — Source evidence and Swing invariants

| Invariant ID | Normative rule | Minimum proof evidence | Current schema mapping | Owner / required test families | Disposition |
|---|---|---|---|---|---|
| RP01-SRC-001 | Logical candle identity is source/feed + canonical instrument + timeframe + bar open time. | Resolved source/feed identity, instrument ID, timeframe, bar-open time and source lineage. | `SourceCandleRevisionPayload`: `source_feed_id`, `instrument.instrument_id`, `timeframe`, `bar_open_time`; event envelope `source_lineage_id`. | Source & Swing; duplicate logical-key, source mismatch, identity collision. | DECIDED / FIELD_MAPPED |
| RP01-SRC-002 | A source revision is immutable; material changes create a new revision. | Distinct revision IDs, canonical content and recomputed content hash; persisted prior revision. | `candle_revision_id`, `source_revision_identity`, `content_hash`; `SourceCorrectionPayload` old/new IDs and hashes. | Source & Swing; duplicate delivery, same-ID changed-content, append-only correction. | DECIDED / PARTIAL_MAPPING |
| RP01-SRC-003 | Exactly one provider revision ID or local monotonic observation revision is used. | One valid identity alternative and monotonicity within the logical candle key. | `#/$defs/SourceRevisionIdentity/oneOf`. | Source & Swing; each branch positive, both/neither rejected, monotonic sequence. | DECIDED / FIELD_MAPPED |
| RP01-SRC-004 | OHLC envelope is valid and exact tick alignment uses the applicable historical tick size. | OHLC, historical tick size/specification version, exact decimal arithmetic. | `SourceCandleOHLC`; `SourceInstrumentSpecificationSnapshot.specification_version`, `tick_size`. | Source & Swing; OHLC permutations, exact tick boundaries, non-finite/decimal rejection. | DECIDED / PARTIAL_MAPPING |
| RP01-SRC-005 | Bar boundaries conform to the applicable versioned market/session calendar. | Resolvable calendar implementation/version, instrument/session applicability, open/close boundary validation. | `calendar_reference.calendar_id`, `calendar_version`; `bar_open_time`, `bar_close_time`. | Source & Swing; session boundaries, holiday/weekend, DST, invalid boundary. | DECIDED / PARTIAL_MAPPING |
| RP01-SRC-006 | Only closed candles may be used; forming/current bars are ineligible. | Authoritative bar-closure fact or a source contract that proves closure at the evaluation cutoff. | `bar_close_time` exists; no explicit `is_closed` property in the inspected `SourceCandleRevisionPayload`. | Source & Swing; forming bar, close-boundary equality, late/incomplete feed cases. | DECIDED / EVIDENCE_GAP |
| RP01-SWG-006 | A Swing window has exactly seven unique candle revisions, in canonical market-time order, with pivot at index 3. | Seven resolved revisions and exact sequence ordering. | `SwingConfirmationPayload.source_window_candle_revision_ids` min/max 7, unique; `pivot_window_index=3`; left/right count const 3. | Source & Swing; cardinality, duplicate, order, pivot membership. | DECIDED / FIELD_MAPPED |
| RP01-SRC-008 | All seven revisions share instrument, timeframe, source lineage and dataset context. | Resolved event records and envelope lineage for every member. | Swing payload instrument/timeframe; Swing event envelope requires source and dataset lineage; candle events carry source lineage. | Source & Swing; mixed instrument/timeframe/provider/dataset. | DECIDED / PARTIAL_MAPPING |
| RP01-SRC-009 | Seven bars are valid, strictly ordered and calendar-contiguous; legitimate closures are not gaps. | Complete calendar sequence and all actual source bars; proof no expected bar is absent. | Seven revision IDs and calendar reference are represented; completeness of the source sequence is not self-proving in the Swing payload. | Source & Swing; missing, duplicate, out-of-order, valid closure, repaired gap. | DECIDED / EVIDENCE_GAP |
| RP01-SWG-001 | SwingHigh is the unique strict maximum High in the seven-bar window. | All seven resolved High values and exact decimal comparison. | `swing_type=SWING_HIGH`, `pivot_price`, `pivot_candle_revision_id`, source-window IDs. | Source & Swing; unique max, equal-high tie, non-max pivot. | DECIDED / FIELD_MAPPED |
| RP01-SWG-002 | SwingLow is the unique strict minimum Low in the seven-bar window. | All seven resolved Low values and exact decimal comparison. | Same Swing payload fields; `swing_type=SWING_LOW`. | Source & Swing; unique min, equal-low tie, non-min pivot. | DECIDED / FIELD_MAPPED |
| RP01-SWG-003 | High and Low predicates are independent; one outside candle may emit two distinct Swing records. | Same exact window, separate high/low recomputations, distinct IDs, no inferred intrabar order. | `swing_type`, `swing_id`, shared source-window IDs; no explicit paired-event relation. | Source & Swing; dual-pivot, one-sided tie, no OHLC intrabar ordering. | DECIDED / PARTIAL_MAPPING |
| RP01-SWG-004 | Pivot price/time equal the pivot source candle's High/Low and close time. | Resolved pivot revision and exact value/time comparison. | `pivot_price`, `pivot_time`, `pivot_candle_revision_id`; source OHLC and bar times. | Source & Swing; mismatched price/time, tick representation. | DECIDED / FIELD_MAPPED |
| RP01-SWG-005 | Confirmation time is the third right-side candle close; availability is no earlier than all required source availability, confirmation and computation completion. | Rightmost source revision, its close time, each source availability and actual evaluation completion. | `confirmation_candle_revision_id`, `confirmation_time`; envelope availability fields. | Source & Swing; early confirmation, late source, simulated/unknown basis, no backdating. | DECIDED / PARTIAL_MAPPING |
| RP01-AVAIL-001 | OBSERVED_RECEIPT requires observed receipt timestamps; SIMULATED_BAR_CLOSE is an explicit assumption; UNKNOWN cannot qualify point-in-time decisions. | Envelope basis/time, source receipt time, assumption policy, cutoff and data admission. | `EventEnvelope.availability_basis`, conditional `availability_time` and `availability_assumption_ref`; source/correction payload receipt timestamps required by event wrapper when OBSERVED_RECEIPT. | Source & Swing + Lifecycle/Replay; missing receipt, fabricated UNKNOWN time, simulated assumption, cutoff. | DECIDED / FIELD_MAPPED |
| RP01-CORR-001 | Corrections append new revisions and affect only actual dependent descendants. | Original/corrected revision resolution, logical-key equality, differing hashes, exact dependency closure. | `SourceCorrectionPayload`; Phase 4D dependency/invalidation records. | Source & Swing + Lifecycle/Replay; same-key correction, wrong-key rejection, direct/transitive dependency scope. | DECIDED / PARTIAL_MAPPING |

| RP01-EVD-001 | Raw source payload identity is proven from exact immutable bytes, not a declared digest alone. | Exact bytes resolved by raw_payload_ref and recomputed SHA-256 equal to SourceObservation.raw_payload_hash. | RP-07 evidence artifact schema: SourceObservation raw_payload_ref/raw_payload_hash; implementation: rp01_evidence_integrity.py. | Evidence Integrity; missing bytes, text-vs-bytes, payload tamper, duplicate reference. | DECIDED / IMPLEMENTATION AUTHORED / WINDOWS VALIDATION PENDING |
| RP01-EVD-002 | Hashable evidence records must verify against their existing canonical JCS/SHA-256 recipe. | Exact record body, approved recipe version, recomputed content_hash. | evidence_hash_contract.py recipes; rp01_evidence_integrity.py reuses verify_record_content_hash. | Evidence Integrity; malformed recipe, unknown field, tamper, wrong digest. | DECIDED / IMPLEMENTATION AUTHORED / WINDOWS VALIDATION PENDING |
| RP01-EVD-003 | Evidence references resolve by exact record family and identity; hash-bearing references must match target content_hash. | Typed reference, unique target record, ID/version/hash agreement. | RP-07 typed reference definitions; rp01_evidence_integrity.py. | Evidence Integrity; missing, ambiguous, wrong type/version/hash, duplicate identity. | DECIDED / PARTIAL IMPLEMENTATION / WINDOWS VALIDATION PENDING |
| RP01-EVD-004 | Linked source evidence must agree on feed, adapter, instrument, timeframe, bar identity, lineage and capability-profile applicability where those fields are defined. | Resolved linked records and exact declared scope fields. | SourceObservation, SourceCapabilityProfile, SourceAdmissionAssessment, SourceSynchronizationAssessment and ValidationContext refs. | Evidence Integrity; cross-feed, cross-instrument, timeframe and bar-key mismatch. | DECIDED / PARTIAL IMPLEMENTATION / WINDOWS VALIDATION PENDING |

## 6. RP-02 — Break-reference invariants

| Invariant ID | Normative rule | Minimum proof evidence | Current schema mapping | Owner / required test families | Disposition |
|---|---|---|---|---|---|
| RP02-BR-001 | Raw break-reference, protected-level and continuation-level selectors are independent policies. | Exact policy IDs/versions and registry artifacts; selector family must not alias another. | `StructuralBreakPayload.selection_policy_ref`; PolicyReference type. Protected/continuation selector policies are represented in their role payloads/snapshots where present. | Break Reference; policy alias rejection and cross-purpose isolation. | DECIDED / PARTIAL_MAPPING |
| RP02-BR-002 | Candidate must match instrument/timeframe/source lineage, side, confirmation, availability, integrity and strict pivot-before-break ordering. | Full eligible Swing set, exact break candle, cutoff, lineage and lifecycle/invalidation state. | `StructuralBreakPayload` links source Swing, break candle, instrument/timeframe, cutoff and policy refs. | Break Reference; each eligibility gate independently tested. | DECIDED / PARTIAL_MAPPING |
| RP02-BR-003 | Newest eligible candidate is ranked by pivot-candle market time, not confirmation or arrival time. | Complete candidate set and pivot market times. | Source Swing refs and selection policy ref; no explicit persisted candidate-set snapshot. | Break Reference; pivot-vs-confirmation ordering and late arrival. | DECIDED / EVIDENCE_GAP |
| RP02-BR-004 | Ambiguous maximal pivot-time identity fails closed; no arbitrary tie-break. | All maximal-time candidates and their distinct identities. | No dedicated selector-result/candidate-set payload in current 16-event union. | Break Reference; same-time collision, ID/arrival-order permutation. | DECIDED / PARTIAL_MAPPING |
| RP02-BR-005 | Select newest eligible first, then check purpose-scoped consumption; consumed newest yields no fallback. | Candidate ranking result, consumption facts available by cutoff and lineage. | `ConsumptionRecordedPayload` with consumed object, purpose and lineage/epoch fields; break payload links exact Swing. | Break Reference; consumed newest/no older fallback, late consumption, replay idempotency. | DECIDED / PARTIAL_MAPPING |
| RP02-BR-006 | Structural break is strict closed-bar Close > SwingHigh or Close < SwingLow; equality/wick-only is not a break. | Exact selected level price and exact closed break candle Close. | `StructuralBreakPayload.source_level_price`, `break_close_price`, `comparison_operator`, break candle revision ID; direction-conditioned schema constraints. | Break Reference; equality, one-tick crossing, wick-only, wrong side/operator. | DECIDED / FIELD_MAPPED |

## 7. RP-03 — Directional-authority invariants

| Invariant ID | Normative rule | Minimum proof evidence | Current schema mapping | Owner / required test families | Disposition |
|---|---|---|---|---|---|
| RP03-DIR-001 | One Structural Transition authority per instrument/timeframe stream; HTF Bias is a projection, not a second engine. | Ordered immutable snapshots and exact source snapshot references for any projection. | `StructuralTransitionSnapshotPayload`; legacy HTF bias remains a separate compatibility record and requires cross-record specialist reconciliation. | Directional Authority; duplicate authority, projection mismatch. | DECIDED / PARTIAL_MAPPING |
| RP03-DIR-002 | Direction domain is UNKNOWN/NEUTRAL/BULLISH/BEARISH/CONFLICTED; lifecycle/freshness/eligibility are separate. | Typed direction and independently typed lifecycle/freshness/eligibility records. | `StructuralDirection`; Phase 4D typed enums and payloads. | Directional Authority; enum separation and invalid mixed-state cases. | DECIDED / FIELD_MAPPED |
| RP03-DIR-003 | Raw break alone cannot change direction; reversal requires strict closed-bar break of exact active Protected Level and RP-04 acceptance. | Pre-state snapshot, exact active protected identity, break, opposite anchor completeness and accepted transition. | `StructuralBreakPayload`; `StructuralTransitionSnapshotPayload` controlling break, active protected level, epochs, transition kind. | Directional Authority; raw break without transition, wrong protected ID, incomplete reversal. | DECIDED / PARTIAL_MAPPING |
| RP03-DIR-004 | Opposing same-timeframe breaks on one OHLC candle are unordered and yield CONFLICTED. | Exact same break-candle identity and opposing valid break records; no authoritative tick ordering. | Snapshot direction enum and source break event IDs; semantic validator must compare break-candle identity. | Directional Authority; same-candle opposing breaks, arrival-order permutations. | DECIDED / PARTIAL_MAPPING |
| RP03-DIR-005 | H1 and H4 are independent streams; H1 is mandatory Model C1/C2 gate; H4 is secondary and no default veto. | Timeframe-specific snapshots and qualification references. | Snapshot timeframe; legacy `ModelQualification` root branch; current domain union has no dedicated C1/C2 qualification event. | Directional Authority; H1 missing, H4 disagreement, no H4 veto, no cross-timeframe mixing. | DECIDED / EVIDENCE_GAP |
| RP03-DIR-006 | Market sequence ordering, not arrival/insertion/ID order, governs state transitions. | Canonical timeframe bar identity/order and same-candle conflict treatment. | Break candle revision IDs and close times; exact canonical sequence may require calendar resolution. | Directional Authority; late arrival, same-time conflict, distinct-bar ordering. | DECIDED / PARTIAL_MAPPING |

## 8. RP-04 — Protected-structure invariants

| Invariant ID | Normative rule | Minimum proof evidence | Current schema mapping | Owner / required test families | Disposition |
|---|---|---|---|---|---|
| RP04-PROT-001 | Bullish break protection is SwingLow strictly after source SwingHigh pivot and strictly before break candle; bearish is mirrored. | Exact source Swing, break candle and every candidate Swing in bounded interval. | Snapshot `active_protected_level_id`; StructuralBreak source Swing; policy refs. No dedicated Protected-Level selection event/payload in the 16-event union. | Protected Structure; interval boundaries, wrong-side, wrong-lineage. | DECIDED / PARTIAL_MAPPING |
| RP04-PROT-002 | Select newest eligible candidate by pivot time; ambiguity or missing candidate fails closed; no fallback. | Complete bounded candidate set, cutoff and exact selector policy. | Selected active protected level ID and transition policy are represented; candidate set and selector outcome are not explicitly serialized. | Protected Structure; newest candidate, tie ambiguity, no fallback, late candidate. | DECIDED / EVIDENCE_GAP |
| RP04-PROT-003 | Directional state is accepted only with complete opposite-side protection. | Exact break, selected protected anchor, all source dependencies and accepted transition. | Direction snapshot requires active protected level, protection epoch, directional epoch and transition kind for BULLISH/BEARISH. | Protected Structure; break-only initialization, complete/incomplete anchor. | DECIDED / PARTIAL_MAPPING |
| RP04-PROT-004 | BULLISH has exactly one active Protected Low; BEARISH exactly one active Protected High; UNKNOWN/NEUTRAL/CONFLICTED cannot publish active directional protection. | Protected-level type, direction, cardinality and lifecycle at snapshot cutoff. | Snapshot stores one `active_protected_level_id`; type/cardinality requires resolving the referenced protected-level object. | Protected Structure; wrong-side protection, missing/duplicate active level, non-directional state. | DECIDED / PARTIAL_MAPPING |
| RP04-PROT-005 | UNKNOWN vs NEUTRAL uses the versioned observability floor (at least two eligible highs and two eligible lows in valid continuous segment). | Complete admitted source segment and four distinct confirmed/available Swing identities by cutoff. | Snapshot direction and reason codes; observability policy ref may be referenced, but the complete source segment is not embedded. | Protected Structure; 2+2 boundary, missing one side, invalid segment, late swing. | DECIDED / EVIDENCE_GAP |
| RP04-PROT-006 | If active protection is broken but opposite protection is incomplete, current evaluation is UNKNOWN/pending; old historical snapshots remain immutable. | Prior snapshot, exact break, candidate anchor search result and pending evaluation record. | Snapshot can represent UNKNOWN and source breaks; no dedicated pending transition-evaluation event is present in the 16-event union. | Protected Structure; incomplete reversal, ambiguous anchor, old snapshot immutability. | DECIDED / EVIDENCE_GAP |

## 9. RP-05 — Continuation, BOS, MSS and consumption invariants

| Invariant ID | Normative rule | Minimum proof evidence | Current schema mapping | Owner / required test families | Disposition |
|---|---|---|---|---|---|
| RP05-CONT-001 | Continuation selector is independent; selects newest eligible same-direction extension Swing after the controlling break under strict price/time rules. | Prior controlling break, exact candidate set, source lineage, cutoff and policy version. | `BOSRolePayload` links continuation Swing and policy; no selector-result/candidate-set event. | Continuation/BOS/MSS; temporal/price eligibility, wrong selector, ambiguity. | DECIDED / PARTIAL_MAPPING |
| RP05-BOS-001 | BOS requires active same direction, exact selected continuation level, strict closed-bar break, point-in-time eligibility and unused purpose/epoch. | Pre-state snapshot, selected Swing, break candle, source break, consumption ledger and policy. | `BOSRolePayload`; `StructuralBreakPayload`; `ConsumptionRecordedPayload`. | Continuation/BOS/MSS; bullish/bearish, equality, wick-only, wrong level, already consumed. | DECIDED / PARTIAL_MAPPING |
| RP05-BOS-002 | BOS preserves direction and directional_state_epoch_id; it is not MSS or reversal. | Pre/post snapshots and epoch identity comparison. | Snapshot `directional_state_epoch_id`, `protection_epoch_id`, `transition_kind`; BOS payload pre/post snapshot refs. | Continuation/BOS/MSS; same-direction BOS epoch stability and role separation. | DECIDED / FIELD_MAPPED |
| RP05-BOS-003 | Protection may strengthen after BOS only from eligible anchors in strict interval and cannot weaken; no candidate retains prior protection. | Old/new protected IDs/prices, candidate set, BOS and cutoff. | BOS payload optional old/new protected level IDs; snapshot active protected level and protection epoch. | Continuation/BOS/MSS; monotonic strengthening, no-anchor retention, ambiguity. | DECIDED / PARTIAL_MAPPING |
| RP05-MSS-001 | MSS candidate is strict closed-bar break of exact active Protected Level against current direction. | Pre-state snapshot, exact active protected identity/epoch and break candle. | `MSSCandidatePayload` links protected level/Swing, protection epoch, pre-transition snapshot and source break. | Continuation/BOS/MSS; wrong/nonactive level, equality, wick-only. | DECIDED / FIELD_MAPPED |
| RP05-MSS-002 | MSS is accepted only with complete RP-04 opposite protection and accepted opposite transition; otherwise candidate cannot satisfy C2. | Candidate, opposite anchor, accepted transition and exact post snapshot. | `MSSRoleAcceptedPayload` links candidate and pre/accepted snapshots; semantic cross-record proof required. | Continuation/BOS/MSS; accepted vs pending, missing protection, wrong transition. | DECIDED / PARTIAL_MAPPING |
| RP05-MSS-003 | Displacement is independent of MSS; it is a separate Model C requirement. | Separate displacement evidence and model qualification evidence. | Legacy `DisplacementEvidence` and `ModelQualification` root branches; no new domain event type for qualification in current union. | Continuation/BOS/MSS; MSS without displacement, Model C gate enforcement. | DECIDED / PARTIAL_MAPPING |
| RP05-CONS-001 | Consumption is append-only, purpose-scoped and epoch-scoped; no time/retest/reclaim re-arm. | Exact consumed object, purpose, consuming event, applicable epoch, lineage and availability. | `ConsumptionRecordedPayload` with conditional object-type and epoch requirements. | Continuation/BOS/MSS; duplicate purpose/epoch, independent purposes, no re-arm, corrected replay. | DECIDED / FIELD_MAPPED |
| RP05-MODEL-001 | C1 MSS optional; C2 requires accepted H1 MSS aligned with setup and exact H1 transition used by mandatory H1 bias gate. | Full ModelQualification, H1 bias projection, accepted MSS, setup direction and common lineage/cutoff. | Legacy `ModelQualification` root branch; no domain qualification event in 16-event union. | Continuation/BOS/MSS; C1 optional MSS, C2 exact H1 linkage, H4 not substituting. | DECIDED / EVIDENCE_GAP |

## 10. RP-06 — Lifecycle, freshness, dependency, correction and replay invariants

| Invariant ID | Normative rule | Minimum proof evidence | Current schema mapping | Owner / required test families | Disposition |
|---|---|---|---|---|---|
| RP06-LIFE-001 | Lifecycle, freshness and consumer eligibility are independent dimensions. | Separate append-only typed records and no cross-domain enum substitution. | LifecycleTransitionPayload, FreshnessAssessmentPayload, ConsumerEligibilityDecisionPayload. | Lifecycle/Replay; invalid enum crossover, historical state preservation. | DECIDED / FIELD_MAPPED |
| RP06-FRESH-001 | No universal TTL; freshness policy is versioned and scoped; unknown/unapproved threshold fails closed. | Resolvable policy artifact, source health, instrument/timeframe/evidence class/consumer/cutoff. | FreshnessAssessmentPayload policy_ref, cutoff, state and evidence IDs. | Lifecycle/Replay; missing policy, UNKNOWN, FRESH/STALE boundary, consumer scope. | DECIDED / PARTIAL_MAPPING |
| RP06-AVAIL-001 | UNKNOWN availability cannot qualify; SIMULATED_BAR_CLOSE remains an explicit assumption, not observed receipt. | Envelope basis, assumption reference, all required evidence availability and consumer cutoff. | EventEnvelope conditional availability rules; eligibility payload evidence IDs/cutoff. | Lifecycle/Replay; UNKNOWN ELIGIBLE rejection, simulated/observed distinction. | DECIDED / FIELD_MAPPED |
| RP06-DEP-001 | Dependency graph is explicit, directed, acyclic and lineage-consistent. | Resolved typed upstream/downstream refs, edge time, policy and dataset/replay lineage. | DependencyEdgeRecordedPayload upstream/downstream RecordReference and policy. | Lifecycle/Replay; self-edge, cycle, cross-lineage, duplicate edge. | DECIDED / PARTIAL_MAPPING |
| RP06-INV-001 | Invalidation references the actual causal path and affects only true descendants. | Cause/target refs and ordered dependency edge path; full dependency graph. | InvalidationRecordedPayload cause_ref, target_ref, dependency_edge_ids and affected boundary. | Lifecycle/Replay; valid path, wrong path, unrelated descendant, incomplete closure. | DECIDED / FIELD_MAPPED |
| RP06-REVAL-001 | Reevaluation is append-only; prior results remain immutable; no backdating. | Trigger, target refs, prior/result refs and evaluation cutoff. | ReevaluationRecordedPayload trigger_event_id, target_refs, prior_result_refs, resulting_record_refs, cutoff. | Lifecycle/Replay; append-only, reference resolution, late trigger. | DECIDED / FIELD_MAPPED |
| RP06-REPLAY-001 | AS_KNOWN_AT_TIME and CORRECTED_DATASET are distinct immutable lineages. | Manifest mode, input/output lineage, correction selection, cutoff and parent lineage. | ReplayManifestPayload with replay_mode, input/output dataset lineage, correction IDs and parent manifest. | Lifecycle/Replay; mode mismatch, correction IDs, output lineage collision. | DECIDED / PARTIAL_MAPPING |
| RP06-REPLAY-002 | Replay must preserve policy/contract/calendar/source revision selection and deterministic scope. | Resolvable immutable policy/contract/calendar artifacts and complete dataset manifest/content identity. | ReplayManifestPayload contract_refs, policy_refs, source revision selection policy, window and cutoff; source candles carry calendar references. | Lifecycle/Replay; missing registry artifact, changed policy, incomplete input set, reproducibility. | DECIDED / EVIDENCE_GAP |
| RP06-TIME-001 | Late evidence cannot rewrite an earlier as-known decision or be backdated. | Actual availability and prior evaluation cutoffs across all dependencies. | Envelope availability, payload market/confirmation times, eligibility/replay cutoffs. | Lifecycle/Replay; late arrival, cutoff boundary, replay determinism. | DECIDED / PARTIAL_MAPPING |

## 11. Cross-cutting identity and event-integrity invariants

| Invariant ID | Rule | Mapping / owner | Disposition |
|---|---|---|---|
| RP07-ID-001 | Canonical identity projection is versioned, deterministic and excludes delivery/host/recording noise as defined by Phase 4F. | Phase 4F identity recipe and envelope; Identity gate before all specialists. | IMPLEMENTED BASELINE / LOCAL PHASE 4F EXECUTION REPORTED; not a specialist semantic pass. |
| RP07-ID-002 | Duplicate event ID with identical canonical projection is idempotent; same ID with changed projection is conflict/quarantine. | Phase 4F identity validator and event index. | IMPLEMENTED BASELINE / LOCAL PHASE 4F EXECUTION REPORTED. |
| RP07-ENV-001 | Exact event discriminator, closed envelope/payload and known event types are prerequisites. | DomainEventRecord and 16 typed event wrappers. | IMPLEMENTED SCHEMA BASELINE / LOCAL SCHEMA EXECUTION REPORTED. |
| RP07-SEM-001 | Generic Phase 4E checks consistency; specialist validators independently recompute domain truth. | Phase 4E validator followed by RP-01..RP-06 specialists. | ARCHITECTURE DECIDED / SPECIALIST IMPLEMENTATION NOT STARTED. |

## 12. Consolidated evidence-gap register

These are not all confirmed schema defects. Each is a question of whether the fact is represented, externally resolvable, or reproducibly derivable from the declared immutable dataset.

| Gap ID | Related invariant IDs | Evidence question | Why it matters | Initial disposition | Required resolution |
|---|---|---|---|---|
| GAP-01 | RP01-SRC-006; RP01-SWG-005 | How is a source candle authoritatively known to be closed? | A bar_close_time alone is not proof that a provider supplied a final, non-forming revision. | CONTRACT DEFINED / SOURCE PROFILE PENDING | 5A-2c separates market-bar closure from source finality; provider capability profiles and evidence remain pending. |
| GAP-02 | RP01-SRC-005; RP01-SRC-009; RP01-SWG-006; RP03-DIR-006 | Can every calendar_id/version resolve to immutable rules including sessions, holidays and DST? | Seven bars cannot be proven contiguous without the actual calendar artifact. | CONTRACT DEFINED / AUTHORITATIVE SOURCE PENDING | 5A-2a defines immutable Calendar artifacts; 5A-2b/2d define expected-slot and context resolution. Actual feed calendar artifacts/resolver remain pending. |
| GAP-03 | RP01-SRC-004; RP01-SWG-001; RP01-SWG-002; RP01-SWG-004; RP02-BR-006 | Can every instrument specification version resolve to historical tick-size rules and effective interval? | Exact tick alignment must use the specification applicable to each historical candle, not current terminal settings. | CONTRACT DEFINED / AUTHORITATIVE SOURCE PENDING | 5A-2a defines immutable historical tick-size artifacts and exact resolution; real source artifacts and resolver remain pending. |
| GAP-04 | RP01-SRC-009; RP02-BR-002; RP02-BR-003; RP04-PROT-001; RP04-PROT-002; RP04-PROT-005; RP05-CONT-001; RP05-BOS-001 | Does the dataset prove complete source coverage for a selector's candidate universe? | Newest-eligible selection is not reproducible if the bundle omits candidate events or source intervals. | CONTRACT DEFINED / IMPLEMENTATION PENDING | 5A-2b defines Dataset Manifest, expected slots, revision index and coverage ledger; generator/evaluator and source evidence remain pending. |
| GAP-05 | RP02-BR-001; RP04-PROT-001; RP04-PROT-002; RP04-PROT-005; RP05-CONT-001; RP06-FRESH-001; RP06-REPLAY-002 | Are all policy_refs resolvable to immutable policy content, version and effective scope? | Policy IDs without retrievable policy bodies cannot reproduce selector or freshness decisions. | CONTRACT DEFINED / POLICY BODY SCHEMAS PENDING | 5A-2a defines immutable Policy artifacts and family separation; executable body schemas remain pending. |
| GAP-06 | RP02-BR-003; RP02-BR-004; RP02-BR-005; RP04-PROT-002; RP05-CONT-001; RP05-BOS-001 | Are selector candidate sets and typed outcomes auditable? | RP-02/RP-04/RP-05 require newest/ambiguity/no-fallback semantics. Recomputing from a complete bundle may suffice; otherwise selection evidence is incomplete. | DETERMINISTIC RECOMPUTATION BASELINE / VALIDATOR PENDING | Recompute from a proven-complete immutable dataset and exact policy/context; do not add selector-result events unless a later evidence gap proves they are necessary. |
| GAP-07 | RP03-DIR-001; RP03-DIR-003; RP04-PROT-001; RP04-PROT-002; RP04-PROT-003; RP04-PROT-004; RP05-MSS-001; RP05-MSS-002 | Is a ProtectedLevel object resolvable from active_protected_level_id? | Snapshot stores an ID, but the current 16-event union has no dedicated protected-level selection event/payload. | DECIDED AT CONTRACT LEVEL / SCHEMA PENDING | Phase 5B-1: ProtectedLevelId is a typed alias whose value equals the exact source SwingId; active role is snapshot/epoch-scoped. No separate entity/event. |
| GAP-08 | RP03-DIR-003; RP04-PROT-003; RP04-PROT-005; RP04-PROT-006; RP05-MSS-002; RP05-MODEL-001 | Is there a persisted pending protection evaluation for RP-04 incomplete initialization/reversal? | Snapshot direction UNKNOWN and reason codes alone may not retain exact selector outcome/candidate context. | DECIDED AT CONTRACT LEVEL / SCHEMA PENDING | Phase 5B-1: append an UNKNOWN StructuralTransitionSnapshot with exact break, prior snapshot where present, policy, cutoff and reason; recompute candidate set from complete context. No new event family. |
| GAP-09 | RP03-DIR-005; RP05-MSS-003; RP05-MODEL-001 | Where are C1/C2 qualification records serialized in the new event architecture? | RP-05 C2 requires exact H1 transition/MSS linkage and point-in-time evidence; legacy ModelQualification remains a root record. | DECIDED AT CONTRACT LEVEL / SCHEMA PENDING | Phase 5B-2: preserve root ModelQualification; C2 mss_event_id resolves only to MSS_ROLE_ACCEPTED and must link to the exact H1 transition projected by the qualification's H1 bias snapshot. |
| GAP-10 | RP06-DEP-001; RP06-INV-001; RP06-REVAL-001; RP06-REPLAY-001; RP06-REPLAY-002; RP06-TIME-001 | Does replay manifest pin the complete dataset content and calendar/timezone scope? | A lineage ID and time window alone may not prove identical replay inputs. | CONTRACT DEFINED / INTEGRATION PENDING | 5A-2b binds exact manifest/index/ledger and registry hashes; 5A-2d resolves them. Phase 4D ReplayManifest schema/reference integration remains pending. |
| GAP-11 | RP01-SRC-002; RP01-SWG-005; RP01-AVAIL-001; RP06-AVAIL-001; RP06-TIME-001 | Is actual source receipt evidence auditable beyond a timestamp value? | OBSERVED_RECEIPT must mean observed receipt, not merely an asserted timestamp. | CONTRACT DEFINED / ADAPTER EVIDENCE PENDING | 5A-2c requires actual acquisition observation, receipt clock provenance and content binding; source-specific wrappers/adapters remain pending. |
| GAP-12 | RP01-SRC-005; RP01-SRC-006; RP01-SRC-009; RP01-CORR-001; RP02-BR-002; RP06-FRESH-001; RP06-DEP-001 | Is source/feed health and synchronization coverage represented for every relevant interval? | An outage or incomplete history must block dependent qualification and must not be mistaken for an empty market sequence. | CONTRACT DEFINED / ADAPTER EVIDENCE PENDING | 5A-2b defines per-slot coverage and sync evidence references; 5A-2c defines scoped readiness/reconciliation; actual adapter evidence remains pending. |

## 13. Test design baseline

Every specialist invariant must have, where applicable:

1. Positive canonical fixture.
2. Negative fixture that violates exactly one predicate.
3. Boundary fixture for strict/inclusive/time/price/cardinality edges.
4. Ambiguity fixture for non-unique maximal candidates or unordered evidence.
5. Late-arrival fixture proving cutoff behavior.
6. Correction fixture proving append-only and dependency-scoped impact.
7. Replay fixture proving as-known/corrected lineage separation.
8. Determinism fixture with permuted event delivery order but identical canonical inputs.

Tests must assert stable machine-readable finding codes and deterministic ordering. A passing JSON Schema test is not a substitute for specialist semantic recomputation.

## 14. Required specialist execution order

1. Strict JSON parsing.
2. Draft 2020-12 schema validation.
3. Phase 4F identity verification.
4. Phase 4E generic cross-record validation.
5. Immutable validation context construction and registry resolution.
6. RP-06 admission preflight: lineage, availability, cutoff, correction status and required freshness.
7. RP-01 Source & Swing validation.
8. RP-02 Break Reference validation.
9. RP-03 Directional Authority validation.
10. RP-04 Protected Structure validation.
11. RP-05 Continuation/BOS/MSS/consumption validation.
12. RP-06 lifecycle/correction/replay closure.
13. Integrated deterministic report.

No later validator may upgrade an earlier failure or blocked prerequisite. A blocked result is not a pass and is not proof that the market event is false.

## 15. Current implementation/evidence status

| Gate | Status |
|---|---|
| RP-01..RP-06 canonical semantic decisions | DECIDED; canonical decision records remain normative authority. |
| Phase 4A–4D primary schema integration | INTEGRATED; 103 definitions; latest reported Windows schema result: 36/36 positive and 58/58 negative probes rejected. |
| Phase 4E generic semantic validator | IMPLEMENTED; latest reported Windows run: 13/13 tests, six-event semantic bundle, zero findings; `SEMANTIC_VALIDATION_PASSED`. |
| Phase 4F canonical event identity validator | IMPLEMENTED; latest reported Windows run: 21/21 tests, one-event identity bundle, zero findings; `IDENTITY_VALIDATION_PASSED`; pinned RFC 8785 package 0.1.4. |
| Phase 5 specialist architecture | DECIDED; sequential work packages 5A through 5H and validation boundaries documented. |
| Phase 5A traceability baseline | 52/52 RP-01..RP-06 invariant rows contain authority context, proof evidence, schema mapping, owner/test family and disposition; 12 evidence gaps are recorded and explicitly linked to affected invariant IDs. |
| Phase 5A automated audit | LOCALLY VALIDATED ON WINDOWS against commit `5d9506f6b9f95200db053eaeaf0735d4ea8a43ff`; 7/7 adversarial unit tests passed; repository audit `PHASE5A_TRACEABILITY_AUDIT_PASSED`; 52 invariants, 12 gaps, 42 gap↔invariant links, zero findings. Structural traceability only; evidence gaps remain OPEN and specialist semantics are not validated. |
| Phase 5A-2a..2d Registry, Dataset, Source Admission and Context Resolver contracts | CONTRACTS FROZEN; machine-readable evidence schema integrated (70 definitions); generic evidence resolution exercised by Phase 5B4. Source/vendor authority proof and specialist recomputation remain separate gaps. |
| Phase 5B-1 ProtectedLevel/pending-evaluation decisions | CONTRACT BASELINE FROZEN; ProtectedLevel alias is schema-mapped and exact Swing alias resolution is covered by Phase 5B4 Resolver tests; RP-04 selector/completeness semantics remain unimplemented. |
| Phase 5B-2 ModelQualification/C1-C2 evidence contract | CONTRACT BASELINE FROZEN; C1/C2 evidence references and H1/MSS cross-record gates locally validated in Phase 5B5; specialist RP-01..RP-06 recomputation remains unimplemented. |
| Phase 5B-3A Cross-contract field/reference/status freeze | DOCUMENTED / COMMITTED; included in the reported Phase 5B3 Windows validation baseline. |
| Phase 5B-3B eleven JCS/SHA-256 evidence recipes | IMPLEMENTED; 22/22 evidence-hash unit tests passed on Windows; `PHASE5B3_VALIDATION_PASSED`. |
| Phase 5B-3C Evidence artifact schema | 70 definitions; 15/15 positive fixtures and 37/37 negative probes passed on Windows. |
| Primary schema regression after Phase 5B-3 | 103 definitions; 36/36 positive fixtures and 58/58 negative probes passed on Windows. |
| Phase 5B4 cross-record evidence resolver | IMPLEMENTED; 63/63 unit tests passed; positive context had one context/16 records/zero errors or blockers; Model A/B smoke VERIFIED; empty bundle failed closed as expected. |
| Phase 5B5 C1/C2 cross-record qualification | IMPLEMENTED; 11/11 tests passed; independent C1 and C2 full resolver runs both `CROSS_RECORD_VALIDATION_PASSED` / `VERIFIED`, zero findings/errors/blockers. |
| RP-01 Source & Swing specialist validator | Phase 5B6 increment 1 IMPLEMENTATION AUTHORED; source-admission evidence preflight and deterministic seven-candle geometry added; 26 authored tests; target-Windows execution PENDING. Full source policy interpretation, raw evidence hash verification, registry/calendar resolution, correction closure and authoritative source evidence remain OPEN. |
| RP-02 Break Reference specialist validator | NOT STARTED. |
| RP-03 Directional Authority specialist validator | NOT STARTED. |
| RP-04 Protected Structure specialist validator | NOT STARTED. |
| RP-05 Continuation/BOS/MSS/Consumption specialist validator | NOT STARTED. |
| RP-06 lifecycle/correction/replay specialist closure validator | NOT STARTED. |
| Integrated specialist adversarial suite | NOT STARTED. |
| MQL5 EA compilation / Strategy Tester | NOT ESTABLISHED. |
| Broker execution / profitability | NOT ESTABLISHED. |
| Live-trading authorization | NOT GRANTED. |

Phase 4E/4F, Phase 5B3, Phase 5B4 and Phase 5B5 statuses above reflect the supplied Windows validation report generated at `2026-11-22T13:50:36.1236001Z` against implementation commit `cecaddd7e6161d607a779e1ba0216a50a9115bdd`. The Phase 5B5 result confirms deterministic C1/C2 fixture and cross-record qualification behavior only; it is not specialist semantic conformance evidence.

Phase 5A's audit exit condition is traceability completeness: every RP-01..RP-06 invariant must map to normative authority, minimum proof evidence, a schema/evidence location, an accountable validator/test family, and an explicit disposition; every known missing source/schema/policy fact must be recorded in the gap register. Closing this audit does not resolve the 12 gaps and does not mark any specialist invariant VERIFIED.
## 16. Phase 5B-3 traceability additions

The following obligations extend this matrix. They define the implementation and test obligations introduced by the Phase 5A-2/5B-1/5B-2 contracts; they do not change RP-01..RP-06 domain semantics.

| Invariant ID | Normative obligation | Machine-readable mapping | Required semantic/test work | Current disposition |
|---|---|---|---|---|
| RP07-REG-001 | Registry artifacts are immutable by exact type/ID/version and content hash; effective scope is half-open UTC. | RP07_EVIDENCE_ARTIFACTS.schema.json: RegistryArtifactReference, CalendarRegistryArtifact, InstrumentSpecificationRegistryArtifact, PolicyRegistryArtifact. | Exact key uniqueness, artifact hash recomputation, scope applicability, effective interval, no latest-version fallback. | DECIDED / FIELD_MAPPED; hash/schema checks passed in Phase 5B3; registry/context resolution exercised in Phase 5B4. |
| RP07-DATASET-001 | Dataset coverage is exact per feed/instrument/timeframe/half-open interval and pinned calendar; no global completeness inference. | DatasetManifest, CoverageScope, CoverageLedger, ExpectedSlot, NonTradingInterval, SourceRevisionIndex. | Recompute expected slots, coverage counts, gap dispositions, schedule/DST behavior and manifest/index/ledger hash links. | DECIDED / FIELD_MAPPED; generic references/hashes/counts exercised by Phase 5B4; complete calendar/coverage proof remains open under GAP-02/GAP-04. |
| RP07-SOURCE-ADM-001 | Raw observations, bar closure, source finality, availability basis and admission are distinct evidence dimensions. | SourceObservation, SourceCapabilityProfile, SourceAdmissionAssessment; AvailabilityBasis. | Receipt provenance, no fabricated receipt, capability-policy check, finality proof, cutoff and append-only admission result. | DECIDED / FIELD_MAPPED; generic admission/reference resolution exercised in Phase 5B4; source-specific truth and receipt proof remain open under GAP-01/GAP-11. |
| RP07-SYNC-001 | A synchronization assessment reports exact requested/returned scope and missing ranges; it does not alone prove source finality or market-data truth. | SourceSynchronizationAssessment. | Recompute counts/bounds/range gaps; allow zero-row results without fabricated bounds; reconcile adapter evidence and source snapshot. | DECIDED / FIELD_MAPPED; cross-record synchronization refs and Revision Index pinning exercised in Phase 5B4; source adapter health proof remains open under GAP-12. |
| RP07-CONTEXT-001 | A sealed Validation Context resolves only exact immutable refs, hash, scope, cutoff, policy and lineage; blocked/incomplete cannot be upgraded downstream. | ValidationContextRequest, ValidationContext, ComponentResolution. | Resolver verifies every destination hash, effective interval, scope, replay lineage and component status deterministically. | DECIDED / IMPLEMENTED; Phase 5B4 Resolver 63/63 and positive/Fail-Closed smoke validation passed. |
| RP07-HASH-001 | Each non-event record family has a distinct versioned JCS/SHA-256 projection; stored hash is recomputed, never repaired. | evidence_hash_contract.py; evidence_hash_known_answer_vectors.json; Phase 5B-3B catalog. | All-family allowlists, KATs, JCS vectors, field inclusion/exclusion, simple-string-set/array-order tests and unsupported-recipe tests; typed-reference set ordering and immutable-key conflict checks remain semantic-resolver obligations. | DECIDED / IMPLEMENTED; 22/22 hash tests passed on Windows in Phase 5B3. |
| RP07-PROT-001 | ProtectedLevelId is the exact SwingId alias; directional protection is established only by an eligible exact Swing and protection epoch. | Primary schema StructuralTransitionSnapshotPayload.active_protected_level_id; 5B-1 contract. | Exact ID equality, Swing type/direction, lineage/cutoff/eligibility and bounded RP-04/RP-05 selection. | DECIDED / SHAPE_MAPPED; exact alias/polarity checks exercised by Phase 5B4; RP-04 selector recomputation remains unimplemented. |
| RP07-PENDING-001 | UNKNOWN pending evaluation is distinct from NEUTRAL; it has no active ProtectedLevel or directional/protection epoch and requires a reason. | Primary schema StructuralTransitionSnapshotPayload conditionals. | Recompute candidate completeness from full Dataset Manifest/context; distinguish no candidate from blocked/incomplete evidence. | DECIDED / SHAPE_MAPPED; pending-state schema shape remains integrated; complete RP-04 candidate-completeness recomputation remains unimplemented. |
| RP07-QUAL-001 | New ModelQualification binds exact cutoff, qualification policy, manifest/lineage, replay and sealed context. | Primary schema ModelQualification opt-in version 1.0.0 and MODEL_QUALIFICATION policy family. | Resolve C1/C2 evidence graph; exact H1 Bias/MSS accepted event/snapshot linkage; hash and immutable replay checks. | DECIDED / IMPLEMENTED FOR CROSS-RECORD GATE; Phase 5B5 C1/C2 local E2E 11/11; specialist domain recomputation remains unimplemented. |

A schema-valid record is not automatically admitted, complete, hash-consistent, semantically eligible or qualified. FIELD_MAPPED means the schema can carry the stated evidence; only a validator that recomputes the relevant cross-record rules may establish the stronger disposition.

## 17. Next execution package

**Completed gate: Phase 5A traceability-closure audit on Windows.**

Run `tools/local-validation/Run-Phase5AClosureValidationWithClipboard.ps1` after synchronizing the development branch. The runner will:

1. execute the Phase 5A traceability-audit unit tests;
2. parse all RP-01..RP-06 invariant tables and verify the expected 52 unique invariant rows and domain counts;
3. verify that each invariant row has non-empty proof evidence, schema mapping, accountable owner/test family and disposition;
4. verify the 12 consolidated evidence gaps and their explicit links to canonical invariant IDs;
5. verify that every `EVIDENCE_GAP` invariant is covered by at least one registered gap;
6. verify the seven normative RP-01..RP-06 authority documents and the primary/evidence Schema definition baselines (103/70);
7. emit a deterministic machine-readable report and copy the report to the local validation area/Clipboard.

**Observed local audit marker:** `PHASE5A_TRACEABILITY_AUDIT_PASSED` (2026-11-22T14:16:59.4907872Z UTC).

Scope boundary: this audit checks traceability completeness and gap-register integrity. It does not resolve the 12 evidence gaps, validate source truth, recompute market-structure semantics, or mark any RP-01..RP-06 specialist invariant VERIFIED. Phase 4F/5B3/5B4/5B5 Windows pass evidence is separately recorded above.

**Next implementation package:** Phase 5B — RP-01 Source Evidence and Swing Specialist. Start from immutable source candle revisions, source observations/admissions, exact seven-bar windows and the versioned calendar/instrument-specification artifacts. Build the RP-01 validator independently from raw source evidence; do not import the legacy `reference_model.py` or its floating-point/tolerance-based rules. The validator must fail closed on missing finality, calendar, tick-size or point-in-time receipt proof.


## 18. Phase 5A target-Windows traceability audit — execution evidence

- Result: `PHASE5A_TRACEABILITY_AUDIT_PASSED`
- GeneratedAt: `2026-11-22T14:16:59.4907872Z` (UTC)
- Branch: `assistant/direct-development`
- Audited implementation commit: `5d9506f6b9f95200db053eaeaf0735d4ea8a43ff`
- Working tree at report capture: clean (empty status field).
- Unit tests: **7/7 passed**, process exit code 0.
- Repository audit: process exit code 0; **52** unique invariants; domain counts RP01=16, RP02=6, RP03=6, RP04=6, RP05=9, RP06=9; **12** evidence gaps; **42** gap-to-invariant links; **9** evidence-gap invariants; **7** normative authority documents; primary/evidence schema definitions **103/70**; **0 findings**.
- Local report: `%LOCALAPPDATA%\\QUANTFORGE-CISD\\validation\\RP07-Phase5A\\RP07_Phase5A_TraceabilityAudit_Latest.txt`.

**Acceptance boundary:** this is a structural traceability/documentation audit only. It confirms that invariant rows and the evidence-gap register are structurally linked and that the expected authority/schema baselines are present. It does not resolve any of the 12 evidence gaps, establish source truth, execute RP-01..RP-06 semantic validators, or qualify any specialist. All 12 gaps remain OPEN. The next work package is RP-01 Source Evidence & Swing Specialist, beginning with source admission and deterministic seven-candle Swing reconstruction.


## 19. Phase 5B6 — RP-01 Source & Swing implementation increment 1

**Status:** IMPLEMENTATION AUTHORED / TARGET-WINDOWS VALIDATION PENDING.

Implementation:
- `tools/cisd-validation/rp01_source_swing.py`
- `tools/cisd-validation/test_rp01_source_swing.py`
- `tools/local-validation/Run-Phase5B_RP01SourceSwingValidationWithClipboard.ps1`

The initial implementation adds:
1. Source-admission evidence preflight with fail-closed handling for unresolved source profile, SOURCE_ADMISSION policy, calendar, historical specification, finality, availability and synchronization requirements.
2. OHLC envelope checks and exact Decimal tick alignment; binary floating-point prices are not accepted.
3. Seven unique source revisions in exact canonical 3-left / pivot / 3-right order.
4. Per-revision resolution of historical Calendar and Instrument Specification artifacts; no assumption that one current tick size or calendar version applies to all seven bars.
5. Independent strict SwingHigh and SwingLow recomputation, including two distinct outputs when one outside candle is the unique strict maximum and minimum.
6. Availability no earlier than the latest source availability, third-right close and evaluation completion; cutoff violations block output.

**Evidence boundary:** 26 unit tests are authored but have not yet been executed on the target Windows environment. The Source Admission function is an evidence preflight, not a complete policy interpreter: it requires a trusted, exact policy decision supplied by the upstream policy resolver and does not independently recompute provider finality, raw payload bytes/hash, or registry artifact hashes. The Swing evaluator likewise consumes caller-resolved calendar/specification artifacts and exact per-revision ADMITTED decisions; it does not itself implement timezone/DST or expected-slot generation.

**Open obligations:** policy-body grammar/interpreter, cryptographic verification and exact linking of observation/admission records, full synchronization/range reconciliation, calendar/registry resolvers, source-specific capability profile approval, correction/dependency closure and real source evidence. GAP-01 through GAP-12 remain OPEN. No provider is selected and no MT5 acquisition adapter is implemented.
