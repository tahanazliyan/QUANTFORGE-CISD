# RP-07 Phase 5B-4D — Consumption Lifecycle and Temporal Conformance

- Decision Record ID: QF-CISD-RP07-PHASE-5B4D-CONSUMPTION-LIFECYCLE-001
- Version: 0.1.0
- Status: ADDITIVE RESOLVER CONFORMANCE DECISION / IMPLEMENTATION AUTHORED / LOCAL VALIDATION PENDING
- Branch: assistant/direct-development
- Date: 2026-11-22
- Authority: RP-02-D4 and RP-05-D6/D7; RP-06 point-in-time availability and immutable replay-lineage rules
- Dependencies: Phase 5B-4A resolver design; Phase 5B-4B source-event bundle; Phase 5B-4C strategy evidence lineage

## 1. Purpose

This addendum makes the existing RP-02/RP-05 purpose-scoped consumption lifecycle executable and unambiguous for the Phase 5B-4 Cross-Record Resolver.

It does not introduce a new consumption purpose, alter a selector, or change any RP-01 through RP-06 market rule. It corrects the resolver's consumer-event mapping, replay-lineage key, and distinction between market event time and evidence availability time.

## 2. Exact consumer-event mapping

Each emitted consumer record requires exactly one matching ConsumptionRecorded event in the same dataset/replay lineage:

| Purpose | Exact consumer event | Consumed object | Applicable epoch | Required policy family |
|---|---|---|---|---|
| `STRUCTURAL_BREAK_REFERENCE` | `STRUCTURAL_BREAK` | Exact `source_swing_id` as `SWING` | None | `BREAK_REFERENCE_SELECTOR` |
| `CONTINUATION_BOS` | `BOS_ROLE` | Exact `continuation_swing_id` as `SWING` | `directional_state_epoch_id` | `CONTINUATION_SELECTOR` |
| `PROTECTED_LEVEL_REVERSAL` | `MSS_CANDIDATE` | Exact `protected_level_id` as `PROTECTED_LEVEL` | `protection_epoch_id` | `PROTECTED_LEVEL_SELECTOR` |

The mapping is normative for the resolver:

- A qualifying emitted StructuralBreak consumes its exact selected Swing for `STRUCTURAL_BREAK_REFERENCE`.
- An accepted BOS role consumes its exact continuation Swing for `CONTINUATION_BOS`.
- Recording an MSS candidate consumes the exact active ProtectedLevel for `PROTECTED_LEVEL_REVERSAL`. Consumption occurs at candidate creation, even when reversal acceptance is still pending.
- `MSS_ROLE_ACCEPTED` must resolve its exact candidate and accepted transition snapshot, but it is not the consumer event for `PROTECTED_LEVEL_REVERSAL`.
- Candidate/rejected/incomplete continuation evaluations do not consume a continuation level. No new purpose is inferred from a role or from a repeated observation.

A consumer without exactly one matching consumption fact is BLOCKED. Multiple matching facts are an integrity failure.

## 3. Purpose-specific identity and epoch key

The deterministic duplicate key is:

`(dataset_lineage_id, consumed_object_type, consumed_object_id, purpose, applicable_epoch)`

The applicable epoch is selected only by purpose:

- `STRUCTURAL_BREAK_REFERENCE`: empty epoch. RP-02 does not scope this purpose to a directional or protection epoch.
- `CONTINUATION_BOS`: exact `directional_state_epoch_id`.
- `PROTECTED_LEVEL_REVERSAL`: exact `protection_epoch_id`.

The dataset lineage is mandatory in the key. The same immutable-looking Swing ID in an original and a corrected/replayed dataset is not one shared consumption fact. A corrected dataset has its own lineage and its own independently evaluated consumption history.

An irrelevant epoch field must never partition `STRUCTURAL_BREAK_REFERENCE` consumption. Conversely, the required epoch for BOS or protected-level reversal cannot be omitted or replaced with the other epoch type.

## 4. Event time versus availability time

The resolver must not collapse market event time, evaluation cutoff and evidence availability into one timestamp.

### 4.1 Raw StructuralBreak reference

For `STRUCTURAL_BREAK_REFERENCE`:

- Consumption `event_time` equals the exact StructuralBreak `break_candle_close_time`.
- The StructuralBreak and its source Swing must resolve in the same dataset lineage.
- The source Swing must match the exact source-level identity, instrument and timeframe; its polarity must agree with the break direction.
- Swing confirmation must be no later than the break candle close.
- The Swing must be available no later than the StructuralBreak event's own availability time.
- The StructuralBreak event availability must not precede its exact break_candle_close_time; it may be later.
- The ConsumptionRecorded availability time must not precede the StructuralBreak availability time.

The bar close is a market-time fact, not proof that a provider had delivered the final bar by that instant. Therefore, a legitimate observed-receipt-based StructuralBreak and its consumption record may become available after `break_candle_close_time`. The resolver MUST NOT reject that evidence merely because its availability timestamp is later than the market event time.

The later selector evaluation must independently check whether this append-only consumption fact was available by that selector's exact point-in-time cutoff. This resolver does not invent that cutoff.

### 4.2 BOS and MSS candidate consumption

For `CONTINUATION_BOS` and `PROTECTED_LEVEL_REVERSAL`:

- Consumption `event_time` equals the exact consumer's evaluation cutoff.
- The consumer and ConsumptionRecorded event must both be available no later than that cutoff.
- Consumption availability must not precede the consumer event's availability.
- BOS consumption must match the pre-transition directional-state epoch.
- Protected-level reversal consumption must match the exact pre-transition active ProtectedLevel, protection epoch and directional-state context.

## 5. Policy and lineage controls

- Every ConsumptionRecorded event must resolve an exact immutable Policy Artifact from the purpose-specific family in the table: `BREAK_REFERENCE_SELECTOR`, `CONTINUATION_SELECTOR` or `PROTECTED_LEVEL_SELECTOR`.
- Event payloads use the compact `policy_id` + `policy_version` reference defined by the event contract. The resolver must resolve that exact immutable registry key, reject conflicting ID/version content, verify the purpose-specific family and enforce the policy effective interval. If a reference also supplies a content hash, it must match the resolved artifact.
- The policy must be effective at the consumer event time specified above; no generic `CONSUMPTION` policy family is introduced.
- Consumer, consumed object and consumption record must share the exact dataset lineage.
- A cross-lineage reference is BLOCKED; it is never repaired by selecting an ID match from another replay.
- Exact duplicate facts remain idempotent only when the complete immutable content is identical. Conflicting content or duplicate purpose/object/epoch facts are not silently merged.

## 6. Required deterministic tests

The Phase 5B-4 unit suite includes explicit tests for:

1. MSS candidate ownership of protected-level consumption.
2. Consumption while MSS acceptance is still pending.
3. Rejection when an accepted MSS role is incorrectly used as the consumption consumer.
4. Mandatory raw StructuralBreak reference consumption.
5. Legitimate raw-break consumption availability after market bar close.
6. Consumption-key isolation across dataset/replay lineages.
7. Exclusion of irrelevant directional epochs from raw-break consumption identity.
8. Exact CONSUMPTION policy-family enforcement.
9. Rejection of consumption availability that predates its consumer.
10. Rejection of a raw break whose source Swing was not confirmed by the break close.
11. Rejection of a raw break whose source Swing polarity disagrees with the break direction.
12. Rejection of a pending MSS candidate whose exact source StructuralBreak cannot be resolved.

The local runner additionally requires the exact expected unit-test count of 59; a successful `unittest` exit code with undiscovered test methods is insufficient.

## 7. Acceptance boundary

This addendum is an implementation contract and test-design decision. The authored unit tests are not a local execution result.

Phase 5B-4 remains NOT LOCALLY VALIDATED until the integrated Windows runner passes and its full report is reviewed. This gate does not establish complete RP-01..RP-06 specialist conformance, full C1/C2 positive qualification, MQL5 adapter correctness, EA compilation, Strategy Tester performance, profitability, or permission to trade live.
