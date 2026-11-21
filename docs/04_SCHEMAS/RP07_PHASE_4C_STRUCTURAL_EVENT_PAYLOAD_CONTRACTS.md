# RP-07 Phase 4C — Structural Event, Role and Consumption Payload Contracts

- Decision Record ID: `QF-CISD-RP07-PHASE-4C-STRUCTURAL-PAYLOADS-001`
- Version: 0.1.0
- Status: CONTRACT BASELINE DECIDED / JSON SCHEMA INTEGRATED / LOCAL VALIDATION PENDING
- Package: RP-07 — Schema & Invariant Engineering
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Dependencies: RP-01 through RP-06; RP-07 Phases 2, 3 and 4B

## 1. Scope

Six existing semantic families are serialized: STRUCTURAL_BREAK, STRUCTURAL_TRANSITION_SNAPSHOT, BOS_ROLE, MSS_CANDIDATE, MSS_ROLE_ACCEPTED and CONSUMPTION_RECORDED. No new strategy predicate, threshold, selector or directional authority is introduced.

Lifecycle, freshness, consumer eligibility, dependency, invalidation, reevaluation and replay payloads remain deferred.

## 2. Shared envelope

All six wrappers use EventEnvelope, exact event_type, source_lineage_id, dataset_lineage_id and one closed typed payload. OBSERVED_RECEIPT requires availability_time; SIMULATED_BAR_CLOSE requires availability_time and availability_assumption_ref; UNKNOWN omits availability_time and cannot qualify point-in-time use. recorded_at is persistence time only. No mutable lifecycle/freshness/eligibility status is added.

## 3. STRUCTURAL_BREAK

Payload binds exact Swing-derived level and source Swing, instrument/timeframe, break candle revision, close time/price, strict comparison operator, selection policy, break-predicate policy and evaluation cutoff. Bullish means SWING_HIGH and strict Close > level; bearish means SWING_LOW and strict Close < level. Closed-bar only. Equality/wick-only do not qualify. Raw break remains evidence, not BOS/MSS/transition. Non-Swing structural sources are excluded from this baseline.

## 4. STRUCTURAL_TRANSITION_SNAPSHOT

Immutable sole directional state for one instrument/timeframe. Carries direction, as-of/cutoff, transition kind/policy, source break references, predecessor/controlling break, directional/protection epochs, active Protected Level and reason codes. Directional snapshots require complete active opposite-side protection, controlling break and both epochs. UNKNOWN/NEUTRAL/CONFLICTED do not publish active directionally controlling protection. Same-direction BOS preserves directional epoch; accepted initialization/reversal changes it. Protection epoch changes only when active protection identity changes.

## 5. BOS_ROLE

Accepted BOS links exact source break, RP05-D1 continuation Swing, pre/post snapshots, break candle, cutoff, continuation policy and protection-update outcome. Direction must match the controlling state. BOS preserves direction, creates a new snapshot and consumes the exact Swing once. Protection replacement follows RP05-D3 strengthening-only strict interval; absence retains prior protection, ambiguity fails closed. BOS is not MSS.

## 6. MSS_CANDIDATE and MSS_ROLE_ACCEPTED

Candidate links exact active Protected Level, protected Swing, protection epoch, source break, break candle and pre-break snapshot. Accepted role additionally links the candidate and accepted opposite-direction transition snapshot. A protected-level breach consumes PROTECTED_LEVEL_REVERSAL even if opposite protection is pending; pending candidate is not accepted MSS and cannot satisfy C2. Displacement is independent. C1 MSS optional; C2 requires eligible direction-matched accepted H1 MSS linked to exact H1 transition used by bias.

## 7. CONSUMPTION_RECORDED

Append-only purpose-scoped fact. CONTINUATION_BOS uses directional_state_epoch_id; PROTECTED_LEVEL_REVERSAL uses protection_epoch_id; STRUCTURAL_BREAK_REFERENCE follows RP-02 and is not conflated with RP-05 epochs. Duplicate delivery is idempotent. Re-arm requires a new distinct eligible Swing identity; time/retest/reclaim/repeated closes do not re-arm. Corrected replay has separate lineage.

## 8. Schema and semantic boundary

The schema adds six payloads, six strict wrappers, three new typed identifiers (StructuralLevelId, DirectionalStateEpochId, ProtectionEpochId) and six DomainEventRecord branches. Existing BOSRoleId, MSSCandidateId and MSSRoleId are reused. Nine legacy root branches remain unchanged. Schema checks shape/discriminator/primitive constraints; cross-record identity, temporal order, selector correctness, decimal comparisons, epoch cardinality and graph semantics require the semantic validator.

## 9. Required tests

- Strict break direction, equality, one-tick-inside, wick-only and unclosed rejection.
- Exact Swing/level/candle/instrument/timeframe/lineage references and cutoff.
- Raw break versus BOS/MSS/transition role separation.
- Directional snapshot protection completeness and epoch rules.
- BOS selector identity, no reuse, protection strengthening and ambiguity.
- MSS candidate/accepted separation and pending protection rejection for C2.
- Accepted MSS pre/post snapshot and direction matching.
- Shared source break deduplication.
- Consumption purpose/epoch key, idempotency, no re-arm and replay isolation.
- H1/H4 separation and exact H1 C2 MSS lineage.

## 10. Status

Contract baseline DECIDED; schema integration CREATED in development branch; semantic validator NOT IMPLEMENTED; Phase 4C fixtures CREATED (24 positive cases and 31 negative probes); local Windows schema validation PASSED (87 definitions, 24/24 positive, 31/31 negative); reference-model integration PENDING; MQL5 implementation NOT STARTED; independent review NOT COMPLETED; empirical validation NOT PERFORMED; live authorization NOT GRANTED.

Schema validity is not semantic validity, empirical support, model eligibility or trade authorization.
