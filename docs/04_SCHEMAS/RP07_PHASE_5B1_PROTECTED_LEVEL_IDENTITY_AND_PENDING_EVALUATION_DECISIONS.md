# RP-07 Phase 5B-1 — Protected Level Identity and Pending Evaluation Decisions

- Decision Record ID: \`QF-CISD-RP07-PHASE-5B1-PROTECTED-LEVEL-IDENTITY-001\`
- Version: 0.1.0
- Status: DESIGN DECISIONS PROPOSED / SCHEMA INTEGRATION PENDING
- Branch: \`assistant/direct-development\`
- Date: 2026-11-22
- Dependencies: RP-01, RP-02, RP-03, RP-04, RP-05; Structural Transition State Machine Contract; Phase 4C payloads; Phase 5A-2a..2e

## 1. Purpose

Resolve two RP-04 evidence questions before schema integration:

- GAP-07: whether a Protected Level requires a separate persisted object/registry record or is a deterministic role of an exact confirmed Swing.
- GAP-08: how RP-04 pending/incomplete protection evaluations are represented without publishing an unprotected direction or inventing a second directional authority.

The decisions below preserve the existing RP-04/RP-05 semantics and the current 16-event DomainEventRecord union. They are design decisions for subsequent schema/validator work, not claims that the schema or runtime has already been updated.

## 2. Normative source review

The following existing contracts were inspected:

- \`RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md\` (RP04-D1..D8).
- \`RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md\` (RP05-D1..D8).
- \`STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md\`.
- \`CISD_EVENT_CONTRACTS.schema.json\`, including \`ProtectedLevelId\`, \`StructuralTransitionSnapshotPayload\`, \`BOSRolePayload\`, \`MSSCandidatePayload\`, \`MSSRoleAcceptedPayload\`, and \`ConsumptionRecordedPayload\`.
- \`CISD_EVENT_INVARIANTS.md\`.

Key canonical facts:
- RP-04 selects one exact confirmed opposite-side Swing under a strict bounded interval and preserves its exact source Swing identity and provenance.
- RP-05 protection replacement after BOS selects a newer Swing under a strict post-continuation interval and a strict strengthening predicate.
- MSS and consumption records already carry both ProtectedLevel and protected Swing references plus protection epoch.
- The StructuralTransitionSnapshot already carries \`active_protected_level_id\`, transition policy, source break references, previous snapshot, evaluation cutoff and reason codes.
- RP-04 pending evaluation must not be represented as a new directional enum or accepted MSS role.

## 3. Decision B1-D1 — Protected Level is a derived role of an exact Swing

**DECISION: No separate persisted ProtectedLevel entity/event is required in the baseline.**

A Protected Level is the designation of one exact, immutable, RP-01-confirmed Swing as the active protection anchor for a particular structural snapshot/protection epoch. It is not a separate price observation and does not own OHLC or source data independently of its Swing.

Canonical identity mapping:

- \`ProtectedLevelId\` is a typed semantic alias of the exact source \`SwingId\`.
- Its serialized identifier value MUST equal the referenced \`SwingId\` value.
- The Protected Level's role/active status is established only by the exact immutable \`StructuralTransitionSnapshot\` that references it as \`active_protected_level_id\`.
- The exact Swing record supplies source candle/revision identity, instrument, timeframe, source lineage, pivot time/price, confirmation and availability evidence.
- The \`protection_epoch_id\` identifies the active tenure/consumption scope; it is not part of the ProtectedLevelId value.

This decision uses the existing typed alias rather than creating a second ID namespace or a mutable registry object. It keeps the Protected Level identity traceable directly to the exact Swing that RP-04 selected.

### 3.1 Required cross-record invariants

For every active or historical Protected Level reference:

1. \`active_protected_level_id\` resolves to exactly one \`SwingConfirmationEvent\` / Swing record.
2. The resolved Swing ID value equals the ProtectedLevelId value exactly.
3. The Swing is the required opposite-side type for the controlling direction: BULLISH -> SwingLow; BEARISH -> SwingHigh.
4. The Swing is RP-01-valid, confirmed, point-in-time eligible, in the same instrument/timeframe/source/replay lineage and available by the snapshot cutoff.
5. The Swing satisfies the RP-04 initialization/reversal interval or RP-05 continuation-protection interval that produced the snapshot.
6. A BOS protection update's \`new_protected_level_id\` resolves to the exact selected strengthening Swing; its \`previous_protected_level_id\` resolves to the prior snapshot's active protection.
7. An MSS candidate/accepted role's \`protected_level_id\` equals \`protected_swing_id\` by identifier value and equals the pre-break snapshot's active ProtectedLevelId.
8. \`CONSUMPTION_RECORDED\` with \`consumed_object_type=PROTECTED_LEVEL\` uses that same exact ID value and the exact applicable \`protection_epoch_id\`.
9. The protection epoch changes whenever the active ProtectedLevelId changes; a same-direction BOS with no protection replacement preserves it.
10. A historical Protected Level remains resolvable after it is superseded; supersession changes active snapshot reference, not the source Swing or its identity.

### 3.2 Why no separate object

A separate persisted ProtectedLevel entity would duplicate:
- source Swing identity;
- exact price and pivot time;
- source candle/revision and lineage;
- confirmation and availability;
- selector policy and selection provenance.

The actual distinction is a time-bounded structural role assignment. That assignment is already captured by immutable transition snapshots and the protection epoch. A second mutable/persisted object would introduce an unnecessary synchronization problem between the object and its source Swing.

If a future requirement introduces ProtectedLevel attributes that cannot be deterministically derived from the exact Swing plus snapshot/epoch/policy context, that is a new evidence gap and requires a separately reviewed schema extension. No such attribute is approved now.

## 4. Decision B1-D2 — Pending protection is an UNKNOWN transition snapshot, not a new event family

**DECISION: Use the existing immutable StructuralTransitionSnapshot as the pending/incomplete evaluation record. Do not add a dedicated pending-protection event in the baseline.**

The existing snapshot is the canonical per-stream directional-state output. For an incomplete RP-04 initialization/reversal evaluation, append a new snapshot with:

- \`structural_direction=UNKNOWN\`;
- exact \`evaluation_cutoff\` and \`as_of_time\`;
- exact \`transition_policy_ref\`;
- \`source_break_event_ids\` containing the exact triggering break;
- \`controlling_break_event_id\` identifying the triggering break when the pending evaluation is tied to a controlling/protected break;
- \`previous_snapshot_id\` linking the prior immutable snapshot when one exists;
- stable \`reason_codes\` describing the precise pending cause;
- no \`active_protected_level_id\`;
- no accepted BULLISH/BEARISH transition kind;
- no newly accepted directional-state epoch.

For first initialization there may be no previous snapshot. The triggering break and evaluation context still remain explicit.

The prior snapshot is never mutated. On a protected-level breach with incomplete opposite protection, the new UNKNOWN snapshot becomes the current evaluation result, while the prior directional snapshot remains available as historical evidence and is not represented as currently valid directional control.

### 4.1 Exact selector result is reproducible, not copied into a second record

The pending evaluation's selector outcome and candidate universe are recomputed deterministically from:

- exact source break and source Swing;
- complete immutable Dataset Manifest/index/coverage ledger;
- resolved source admission and RP-06 eligibility facts;
- exact Calendar and Instrument Specification artifacts;
- exact Protected Level Selector policy;
- exact evaluation cutoff and validation context.

Stable reason codes distinguish at least:
- no eligible protected Swing;
- ambiguous maximal-pivot identity;
- temporal/availability eligibility blocked;
- source integrity or admission blocked;
- dataset/context incomplete or unresolved.

The snapshot stores the exact triggering break, policy, cutoff and reason. The validator report stores the recomputed candidate references/outcome and context hash. We do not duplicate the entire candidate list into a second persisted market event.

A complete candidate universe is mandatory for a semantic conclusion such as "no eligible candidate". If the Dataset Scope or Validation Context is incomplete/blocked, the specialist must return BLOCKED/PENDING and must not claim that the market sequence contains no eligible Swing.

### 4.2 Directional-state and epoch invariants

- UNKNOWN is a structural direction result, not a lifecycle or eligibility state.
- Pending protection is not NEUTRAL.
- A pending evaluation cannot publish an active Protected Level.
- It cannot create an accepted MSS role.
- It cannot qualify Model C2.
- A raw/protected break remains immutable evidence.
- On pending reversal, the broken old protection is not retained as active control in the new UNKNOWN snapshot.
- The old snapshot remains immutable; its historical direction is not erased.
- A new directional_state_epoch_id is created only when a later initialization/reversal is accepted, not when pending evaluation is recorded.
- protection_epoch_id changes when a newly accepted snapshot changes the active ProtectedLevelId. The pending UNKNOWN snapshot has no active protected-level reference and cannot silently preserve the broken level as active.
- The already-recorded RP-05 \`PROTECTED_LEVEL_REVERSAL\` consumption for the breached protection epoch remains append-only even while opposite protection is pending.

## 5. Schema integration requirements

The current JSON Schema already has:
- a typed \`ProtectedLevelId\` alias;
- \`active_protected_level_id\` in StructuralTransitionSnapshot;
- previous/new ProtectedLevel IDs in BOSRolePayload;
- both \`protected_level_id\` and \`protected_swing_id\` in MSS payloads;
- \`PROTECTED_LEVEL\` as a consumed object type;
- \`UNKNOWN\` as an existing StructuralDirection value.

No new root event or DomainEventRecord union branch is required by these decisions.

The next schema integration must add/strengthen semantic conditionals and tests, including:
- equality of ProtectedLevelId and source SwingId values;
- BULLISH/BEARISH active-level side correctness;
- required pending snapshot linkage/reason fields when an UNKNOWN snapshot references a triggering controlling break;
- no active protected level for UNKNOWN/NEUTRAL/CONFLICTED;
- no accepted MSS without accepted opposite transition;
- exact previous/new active protection continuity across BOS snapshots;
- exact protection epoch change/preservation rules.

Do not change existing schema properties until the cross-contract freeze and compatibility review is complete.

## 6. Required deterministic tests

### Protected Level identity
- ProtectedLevelId exactly equals source SwingId.
- Missing or ambiguous Swing reference fails closed.
- Active BULLISH protection must resolve to SwingLow; BEARISH to SwingHigh.
- Wrong instrument/timeframe/source/replay lineage rejected.
- Swing unavailable after cutoff rejected.
- MSS \`protected_level_id\` / \`protected_swing_id\` mismatch rejected.
- MSS protected level differs from pre-break snapshot active level rejected.
- BOS previous/new protection references match pre/post snapshots.
- Protection epoch changes only when active Swing identity changes.
- Superseded Protected Level remains historically resolvable.
- A protected Swing cannot be silently replaced by a raw break reference or continuation Swing of the wrong side.

### Pending protection evaluation
- First initialization without a complete anchor emits UNKNOWN snapshot with exact break/policy/cutoff/reason and no active protection.
- Reversal without new opposite anchor emits UNKNOWN snapshot linked to exact prior snapshot and break.
- Ambiguous maximal-pivot candidates produce pending UNKNOWN, not arbitrary selection.
- Incomplete Dataset Scope produces BLOCKED/PENDING; it must not be reported as NO_ELIGIBLE_PROTECTED_SWING.
- Pending snapshot cannot be accepted MSS or C2 evidence.
- Repeated identical evaluation is idempotent.
- Later-arriving eligible Swing creates a new evaluation/snapshot; prior pending snapshot is unchanged.
- Corrected replay produces distinct lineage/context and does not rewrite the as-known pending result.
- Broken prior protection is absent from the current UNKNOWN snapshot, while its historical snapshot and consumption record remain intact.

## 7. Deferred implementation

- Exact schema conditionals and typed-reference checks: Phase 5B schema integration.
- ProtectedLevel identity validator and pending evaluation semantic validator: Phase 5B/Phase 5 specialist infrastructure.
- RP-04 reference-model implementation and fixtures: later specialist implementation phase.
- No new DomainEventRecord event type is authorized by this decision.
- No existing RP-04/RP-05 strategy semantics are changed.
- No MQL5 adapter or live-trading permission is implied.

## 8. Acceptance status

- GAP-07: RESOLVED AT CONTRACT LEVEL — ProtectedLevel is a derived role of exact SwingId; no separate persisted entity.
- GAP-08: RESOLVED AT CONTRACT LEVEL — pending protection is an UNKNOWN StructuralTransitionSnapshot with exact break/context linkage; no dedicated event family.
- JSON Schema changes: NOT IMPLEMENTED.
- Semantic validator changes: NOT IMPLEMENTED.
- Deterministic tests: NOT IMPLEMENTED.
- Local Windows execution: NOT PERFORMED.
- \`main\`: UNCHANGED.
- Live trading authorization: NOT GRANTED.
