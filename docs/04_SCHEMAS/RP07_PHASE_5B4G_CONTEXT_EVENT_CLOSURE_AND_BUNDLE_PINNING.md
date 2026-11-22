# RP-07 Phase 5B-4G — Context Event Closure and Source-Bundle Pinning

- Decision Record ID: QF-CISD-RP07-PHASE-5B4G-CONTEXT-EVENT-CLOSURE-001
- Version: 0.1.0
- Status: ADDITIVE RESOLVER CONFORMANCE DECISION / IMPLEMENTATION AUTHORED / LOCAL VALIDATION PENDING
- Branch: assistant/direct-development
- Date: 2026-11-22
- Authority: Phase 5B-4A Resolver Design; Phase 5B-4B Source Event Bundle Contract; Phase 5B-4C Model Evidence Lineage; Phase 5B-4E Context Finding Scope

## 1. Problem

A sealed Validation Context can depend on a Source Event Bundle containing DomainEvent records and strategy evidence. The resolver originally finalized Context status before executing the ProtectedLevel, MSS, BOS and Consumption cross-record stages. Findings emitted by those later stages could therefore fail the global report while leaving the dependent Context marked READY.

A second gap allowed a versioned QUALIFIED ModelQualification to resolve strategy evidence IDs from the transport bundle even when its immutable Context Request did not pin the Source Event Bundle hash. In that case the Context did not cryptographically bind the exact strategy evidence set consumed by the qualification.

A third edge case counted byte-equivalent duplicate deliveries of the same Validation Context as multiple uses of one Context Request, despite the immutable-record idempotency rule.

## 2. Decision G4G-D1 — Finalize Context status after all upstream event-plane checks

The deterministic execution order is frozen as:

1. strict bundle/schema admission;
2. evidence hash and DomainEvent identity verification;
3. Phase 4E semantic/dependency validation;
4. immutable typed indexing;
5. Dataset Manifest, Revision Index, Coverage Ledger and source evidence validation;
6. ProtectedLevel, pending snapshot, MSS, BOS and Consumption cross-record validation;
7. Validation Context status derivation from its complete dependency closure;
8. ModelQualification validation.

Context readiness MUST include every finding emitted by the ProtectedLevel and BOS/Consumption stages when the corresponding record belongs to the Context's exact dependency closure. The global report remains bundle-scoped; Context status remains dependency-scoped as defined in Phase 5B-4E.

This order does not create a dependency cycle: ProtectedLevel and consumption checks resolve immutable events, swings, snapshots and policies; they do not require a READY Context. ModelQualification remains downstream of Context readiness.

## 3. Decision G4G-D2 — QUALIFIED ModelQualification requires one exact Source Event Bundle pin

Every new versioned ModelQualification with decision QUALIFIED MUST use a Validation Context whose immutable Context Request declares exactly one Source Event Bundle reference.

The reference must identify the exact top-level bundle ID and version. Its content hash must resolve through the Phase 5B-4B SOURCE_EVENT_BUNDLE v1.0.0 JCS/SHA-256 projection, covering the exact six source-event/strategy-evidence arrays.

Consequences:

- zero Source Event Bundle references is a BLOCKER for QUALIFIED;
- more than one reference is unsupported by transport version 1.0.0 and is a BLOCKER;
- a wrong bundle ID/version or hash mismatch prevents Context readiness and qualification verification;
- all CISD, Sweep, Displacement, FVG, H1 Bias and referenced DomainEvent evidence used by the qualification is transitively bound by this one exact bundle digest;
- ModelQualification itself remains outside the Source Event Bundle projection and retains its separate Phase 5B-3 MODEL_QUALIFICATION hash recipe;
- PENDING, REJECTED and INVALID qualifications do not gain or lose their decision semantics from this new QUALIFIED prerequisite.

The resolver must not infer a bundle from populated arrays when the Context Request omitted the reference.

## 4. Decision G4G-D3 — Exact duplicate Context deliveries are idempotent

Byte-equivalent deliveries with the same immutable Validation Context typed key count as one logical Context when enforcing the rule that each Context Request is consumed by exactly one sealed Context.

Two non-identical Context records under the same immutable key remain an immutable-key conflict. Two distinct Context identities consuming the same request remain a request-use-count violation. This does not weaken duplicate conflict detection or allow first/last-wins resolution.

## 5. Decision G4G-D4 — Dependency closure includes typed payload identities

The Context dependency identifier set must include every recognized stable record-reference identity used by the DomainEvent and strategy evidence contracts, not only EventEnvelope.event_id. This includes transition_snapshot_id, structural_transition_snapshot_id, active/protected Swing and ProtectedLevel IDs, pre/post/previous snapshot IDs, controlling/source break event IDs, consuming event IDs, consumed object IDs, candle revision IDs, strategy evidence IDs, lifecycle/correction IDs, and array-valued event references such as source_break_event_ids. Array-valued identity references are collected element-by-element. Scope labels such as instrument_id and dataset_lineage_id remain excluded.

## 6. Required deterministic tests

- A finding emitted by a late ProtectedLevel/event-plane stage and tied to a referenced source-event bundle record changes that Context from READY to INVALID.
- An unrelated event-plane finding outside the Context dependency closure does not poison that Context.
- A QUALIFIED Model A/B/C1/C2 record cannot be VERIFIED when its Context Request has zero Source Event Bundle references.
- A Context Request with exactly one correct bundle pin continues to resolve.
- Exact duplicate Context delivery remains idempotent for request-use counting.
- Context dependency closure includes payload-level structural identities and array-valued event references.
- Conflicting duplicate Context content and distinct Contexts sharing one request remain blocked.

## 7. Acceptance boundary

The implementation is authored on `assistant/direct-development`; local Windows validation remains pending. These rules do not prove full RP-01..RP-06 specialist correctness, grant ModelQualification beyond the deterministic evidence checks, authorize trading, or change `main`.
