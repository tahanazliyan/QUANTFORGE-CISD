# Structural Transition State Machine — Decision Proposals

- Proposal Set ID: QF-CISD-STRUCTURAL-TRANSITION-DECISIONS-001
- Version: 0.1.0
- Status: PROPOSED / FOR STRATEGY-OWNER REVIEW
- Parent contract: QF-CISD-STRUCTURAL-TRANSITION-001 v0.1.0
- Branch: assistant/direct-development
- Governance: recommendations only; no strategy-owner approval is implied

## 1. Purpose and Decision Principles

This document converts ST-D1 through ST-D12 in the parent Structural Transition State Machine Contract into explicit candidate decisions.

Recommended baselines prioritize:
- deterministic point-in-time replay;
- explicit source Swing and StructuralBreakEvent identity;
- conservative handling of missing, late or ambiguous evidence;
- separation of raw break evidence, structural roles, state transitions and HTF bias;
- no lookahead and no retrospective rewriting;
- a small, testable first implementation surface.

All recommendations remain PROPOSED. They must not be treated as approved trading rules or production implementation instructions.

## 2. Decision Summary

| ID | Topic | Recommended baseline | Approval |
|---|---|---|---|
| ST-D1 | Protected-level selection | Latest eligible confirmed opposite-side Swing formed after the controlling transition anchor and before the candidate break; explicit source ID required | PROPOSED |
| ST-D2 | Initialization | First qualifying break may initialize direction only when its opposite-side protected-level candidate is valid and available | PROPOSED |
| ST-D3 | Continuation/BOS | Same-direction break of a newly eligible continuation level; update protection only from an eligible confirmed opposite-side Swing | PROPOSED |
| ST-D4 | Reversal/MSS | Closed-bar break of the active protected level is sufficient for a candidate reversal transition; no extra HH/LL sequence gate | PROPOSED |
| ST-D5 | Consumption/re-arm | One structural break consumes its exact source level for that transition role; re-arm requires a new eligible confirmed level | PROPOSED |
| ST-D6 | Counter-directional break | Break of a non-protected level is recorded but does not change controlling direction | PROPOSED |
| ST-D7 | Conflict/order | Unordered opposing breaks in one candle/evaluation produce CONFLICTED; OHLC never supplies intrabar order | PROPOSED |
| ST-D8 | UNKNOWN vs NEUTRAL | UNKNOWN for insufficient/invalid evidence; NEUTRAL only after minimum valid observable swing history with no controlling break | PROPOSED |
| ST-D9 | Freshness | No numeric STALE threshold in v1; state freshness is policy-disabled until empirically specified and approved | PROPOSED |
| ST-D10 | Invalidation/correction | Append-only invalidation of affected descendants and deterministic corrected replay; preserve as-known history | PROPOSED |
| ST-D11 | MSS identity | Separate MSS role record linked to one source StructuralBreakEvent; shared evidence counted once | PROPOSED |
| ST-D12 | HTF integration | Independent H1/H4 state streams; H1 remains primary Model C gate, H4 secondary context only unless a future policy is approved | PROPOSED |

## 3. ST-D1 — Protected-Level Selection

### Recommended decision

For a bullish controlling state, the candidate Protected Low is the latest eligible confirmed SwingLow that:
1. belongs to the same symbol and timeframe stream;
2. is confirmed and available no later than the qualifying bullish break evaluation cutoff;
3. is strictly later in market sequence than the prior controlling transition anchor, when one exists;
4. occurs before the qualifying break candle;
5. is not invalidated, superseded under an approved policy, or already consumed for an incompatible role.

For a bearish controlling state, apply the symmetric rule to the latest eligible confirmed SwingHigh.

For initial state establishment, where no prior controlling transition exists, the candidate is the latest eligible confirmed opposite-side swing before the initialization break, subject to all other source-integrity rules.

The selected Swing ID must be passed explicitly into the transition evaluator. The evaluator must not silently select a different Swing.

### Rationale

A protected level should represent the counter-swing that underpins the currently controlling structural leg, not an arbitrary older or newer pivot. Restricting selection to the active leg reduces ambiguity and makes source lineage auditable.

### Alternatives considered

- Always choose the latest confirmed opposite-side swing regardless of its relation to the controlling leg: simpler, but can attach protection to an unrelated pivot.
- Choose the deepest/most extreme swing: introduces retrospective optimization and unstable selection.
- Choose a visually interpreted “major” swing: subjective and non-deterministic.

### Consequences and unresolved detail

The exact definition of “after the controlling transition anchor” must be aligned with the approved Swing and Structural Break lifecycle policies. If no eligible candidate exists, do not fabricate a protected level; directional initialization or protection update is blocked according to ST-D2/ST-D3.

## 4. ST-D2 — Structural Initialization

### Recommended decision

A timeframe starts in UNKNOWN until the minimum valid source history is available.

A first qualifying bullish or bearish StructuralBreakEvent may initialize BULLISH or BEARISH respectively only when:
- the break satisfies the Structural Break Event Contract;
- its source Swing is confirmed and available;
- the opposite-side protected-level candidate required by ST-D1 exists and is available;
- the break and candidate level have compatible symbol/timeframe identity;
- no unresolved same-timeframe ordering conflict exists.

If valid observable swing history exists but no qualifying controlling break has occurred, the state may be NEUTRAL under ST-D8.

A first break without a valid protected-level candidate must not create a fully initialized directional state in this recommended baseline.

### Rationale

This prevents a direction label from being emitted without the counter-structure required to define what would invalidate or reverse it.

### Alternatives considered

- Initialize direction from any first break without protected structure: faster but creates incomplete state.
- Require two sequential same-direction breaks: conservative but may delay initialization and is not currently supported by an approved strategy requirement.

### Consequences

Initialization requires both break evidence and a valid opposite-side swing candidate. Tests must prove that late-arriving pivots cannot be used retroactively.

## 5. ST-D3 — Continuation and BOS

### Recommended decision

Within BULLISH state, a same-direction break may be assigned the bullish BOS role only when it breaks a newly eligible confirmed SwingHigh selected by the approved continuation-level policy. BEARISH is symmetric for a confirmed SwingLow.

A continuation break:
- creates a new immutable break/role/transition linkage;
- does not rewrite the prior controlling transition;
- updates the active protected level only when a new eligible opposite-side Swing has been confirmed and was available before the continuation break;
- otherwise retains the existing protected level, provided that level remains valid under lifecycle policy.

A continuation break that lacks an eligible continuation level may remain a raw StructuralBreakEvent but must not be promoted to BOS by heuristic inference.

### Rationale

BOS is a relationship to an existing directional state, not merely a synonym for any break in the same direction.

### Alternatives considered

- Every same-direction break is BOS: risks duplicate/meaningless BOS labels.
- Require a fresh HL/HH or LH/LL pair before every continuation: may overconstrain the system and adds a separate sequence rule.

### Consequences

The continuation-level eligibility and consumed-level re-arm rule must be versioned and tested. Protection must never be updated using a swing that became available after the break.

## 6. ST-D4 — Reversal and MSS

### Recommended decision

A closed-bar StructuralBreakEvent that strictly breaks the currently active protected level in the opposing direction is sufficient to create a candidate MSS role and candidate directional reversal, provided:
- the protected level is valid and available;
- the break is evaluated under the exact controlling state snapshot;
- source selection and event ordering are unambiguous;
- no dependency is invalidated or unresolved.

No additional HH/HL/LH/LL sequence confirmation is required after the protected-level break in this baseline proposal. The protected-level break itself is the structural transition predicate.

The new direction becomes controlling only after the reversal transition is accepted by the state machine. Its new opposite-side protected level must be established under ST-D1. If the required new protected level cannot be established, the transition result must explicitly indicate incomplete protection or remain blocked; it must not silently claim a fully initialized state.

### Rationale

This gives MSS a precise relationship to the prior protected structure and avoids requiring a second confirmation that may duplicate the same evidence.

### Alternatives considered

- Require both protected-level break and a subsequent HH/LL sequence: delays transition and may double-count later evidence.
- Treat any break of the latest opposite-side swing as MSS: loses the distinction between protected and non-protected levels.

### Consequences

The team must approve whether a directional state transition can be emitted when the new protected-side candidate is unavailable. Recommended fail-closed behavior is to block full directional transition until protection is valid.

## 7. ST-D5 — Break Consumption and Re-Arm

### Recommended decision

A StructuralBreakEvent references one exact source level and one exact source Swing. Once accepted for a structural transition role, that source level is consumed for that same transition role.

Repeated closes beyond the same consumed level:
- do not create duplicate independent BOS/MSS or transition evidence;
- may be retained as observations linked to the original event;
- cannot re-arm themselves merely because another candle closes beyond the level.

Re-arm requires a distinct newly confirmed and available eligible Swing/level under the approved selection policy. Re-arm must create an explicit lifecycle or eligibility record; it must not mutate the consumed source level back to active.

A single source break may be linked to multiple semantic roles only where explicitly allowed by approved identity policy; it remains one underlying evidence item.

### Rationale

This prevents repeated-bar double counting and makes replay idempotent.

### Alternatives considered

- Allow every close beyond a level to create a new event: creates event inflation.
- Automatically re-arm after price returns inside: ambiguous and not supported by the current lifecycle contract.

### Consequences

Consumption and re-arm state must be persisted and deterministic. The exact event identity and role-scoped consumption fields require schema design after approval.

## 8. ST-D6 — Counter-Directional Breaks of Non-Protected Levels

### Recommended decision

A break against the controlling direction that does not violate the active protected level is recorded as counter-directional structural evidence but does not change BULLISH/BEARISH state.

It must not:
- be labeled MSS solely because its direction is opposite;
- invalidate the current controlling state;
- automatically move the protected level;
- be counted as an independent reversal confirmation.

The event may be exposed to research analytics and conflict monitoring. Any future confidence score or warning behavior requires a separate approved contract.

### Rationale

This preserves the distinction between a local counter-move and a structural reversal.

### Alternatives considered

- Flip direction on any opposite-side break: overreacts to internal structure.
- Ignore the event entirely: loses useful audit and research evidence.

## 9. ST-D7 — Conflict and Event Ordering

### Recommended decision

If opposing structural breaks are both detected in one OHLC candle, or if their chronological/availability order cannot be established deterministically, the evaluation returns CONFLICTED and no directional transition is selected.

OHLC high/low ordering must never be inferred.

Ordered tick data may resolve an ambiguity only after a separate policy specifies:
- the trusted tick source and sequence guarantees;
- timestamp precision and duplicate handling;
- symbol/session continuity;
- the exact mapping from tick order to structural event order;
- fallback behavior when tick integrity is insufficient.

Cross-timeframe disagreement remains separate from same-timeframe CONFLICTED state.

### Rationale

Conservative ambiguity handling protects deterministic replay and avoids fabricating market chronology.

### Alternatives considered

- Assume the adverse side occurred first: conservative for execution simulation but still invents structural chronology.
- Use candle direction or close location to infer order: unsupported by OHLC data.

## 10. ST-D8 — UNKNOWN versus NEUTRAL

### Recommended decision

UNKNOWN is returned when the system cannot establish that the required source history is sufficiently complete, valid, available and internally consistent. Examples include:
- insufficient confirmed swing history;
- missing/duplicate/out-of-order candles;
- unconfirmed or unavailable source Swing;
- unresolved source identity or provenance;
- unsupported policy version;
- incomplete dependency lineage.

NEUTRAL is allowed only when:
- the configured minimum history window is complete and valid;
- the required number/type of confirmed swings for the selected initialization policy are available;
- all evidence is available by the evaluation cutoff;
- no controlling directional transition has been established;
- no unresolved conflict or invalidation exists.

### Recommended minimum-history candidate

At least two confirmed SwingHigh records and two confirmed SwingLow records, with their source windows and availability metadata valid, before a no-direction result may be classified NEUTRAL.

This is a conservative testable starting point, not a claim that four pivots are universally sufficient. The final minimum must be calibrated against initialization fixtures and approved before implementation.

### Alternatives considered

- Treat any absence of direction as NEUTRAL: conflates missing evidence with a valid market condition.
- Require a fixed number of bars only: does not guarantee sufficient confirmed swing structure.

## 11. ST-D9 — Freshness and STALE

### Recommended decision

Do not enable automatic STALE transitions in v1 until a measurable freshness policy has been researched, versioned and approved.

A state snapshot remains a valid historical snapshot for its as-of time. A consumer may reject it as too old only under an explicit consumer freshness requirement; that rejection must not mutate the historical snapshot.

Candidate freshness dimensions for research:
- completed bars since the last controlling transition;
- elapsed time in the relevant timeframe calendar;
- source feed health and last valid candle availability;
- market/session closures and instrument trading calendar.

No arbitrary wall-clock timeout is authorized by this proposal.

### Rationale

Freshness is a consumer/policy question as well as a market-state question. An otherwise valid historical state should not be silently rewritten because time passed.

### Alternatives considered

- Fixed elapsed-time threshold: ignores timeframe and market calendar.
- Fixed completed-bar threshold: easier to reproduce but may not reflect feed outages or session closures.

## 12. ST-D10 — Correction and Invalidation

### Recommended decision

When a verified source correction invalidates a Swing, StructuralBreakEvent or other dependency:
1. append an invalidation/supersession record for the affected source;
2. traverse explicit downstream lineage;
3. append invalidation/supersession records only for true dependent transitions and snapshots;
4. preserve all original records and their prior availability times;
5. create a distinct corrected-dataset replay with new source revision identity;
6. preserve the as-known-at-the-time replay separately.

Do not invalidate unrelated state branches merely because they share a symbol or timeframe. If dependency lineage is incomplete, quarantine the affected evaluation and fail closed rather than assuming it is unaffected.

A later opposite break is not a source correction and does not invalidate an earlier transition.

### Rationale

Append-only correction handling is required for auditability and point-in-time reproducibility.

## 13. ST-D11 — MSS Identity and Evidence Deduplication

### Recommended decision

StructuralBreakEvent remains the underlying price-break evidence. BOS and MSS are distinct role records or role-link records that reference the exact source break and controlling state snapshot.

For an MSS role, retain at minimum:
- mss_role_id;
- direction;
- source_structural_break_event_id;
- broken_protected_level_id;
- prior_controlling_state_snapshot_id;
- resulting_transition_id;
- policy/contract version;
- event and availability timestamps;
- reason codes and provenance.

The source break may also be used by the HTF bias update if an approved policy permits it. In that case, all consumers reference the same source evidence identity; evidence aggregation counts it once.

C2 requires a qualifying MSS role under its approved contract. C1 does not require MSS. A generic StructuralBreakEvent alone must not satisfy the MSS gate.

### Rationale

This allows semantic reuse without duplicate evidence or conflation of event identities.

## 14. ST-D12 — HTF Integration

### Recommended decision

Each timeframe maintains an independent structural state machine. H1 is the primary HTF structural-bias source for Model C; H4 is secondary context and is not a silent fallback.

For the current Model C proposal:
- C1 requires an available, valid, direction-aligned H1 structural-bias snapshot.
- C2 requires the C1 evidence plus a qualifying MSS role under the approved MSS policy.
- H4 is retained as separately versioned context for research and audit.
- H1/H4 disagreement is represented as cross-timeframe disagreement, not automatically as same-timeframe CONFLICTED.
- No majority vote, weighted score, H4 veto or automatic H4 substitution is authorized by this proposal.

Any change to the current H1-primary Model C gate requires a separate versioned decision and strategy-owner approval.

### Rationale

This preserves the existing timeframe roles and prevents hidden aggregation logic.

## 15. Cross-Decision Dependencies and Implementation Order

Recommended dependency order:
1. Approve Swing Confirmation D1-D4 and version the source Swing semantics.
2. Approve Structural Break source selection, consumption, identity and conflict policies.
3. Approve ST-D1 and ST-D2 before state initialization or protected-level assignment.
4. Approve ST-D3 through ST-D7 before BOS/MSS transition evaluation.
5. Approve ST-D8 and ST-D9 before publishing state-quality/freshness semantics.
6. Approve ST-D10 and ST-D11 before claiming correction-safe replay or Model C2 MSS qualification.
7. Approve ST-D12 before implementing HTF/Model C integration.
8. Update JSON Schema and semantic invariants only after record shapes and decisions stabilize.
9. Implement a pure deterministic reference state machine and tests.
10. Run local Windows validation and preserve actual reports before MQL5 parity work.

## 16. Required Review Questions

Strategy-owner review should explicitly record, for each decision:
- APPROVE, REJECT or DEFER;
- approved alternative, if different from the recommendation;
- rationale;
- effective contract/policy version;
- affected schema, invariant, reference-model and test changes;
- migration/replay impact, if any.

Silence, continued development, commit creation or author self-review is not approval.

## 17. Status

- Proposal document: CREATED when committed.
- Parent contract: remains PROPOSED / NOT_APPROVED.
- Independent review: NOT_COMPLETED.
- Strategy-owner approval: NOT_APPROVED.
- Swing dependency decisions: OPEN / NOT_APPROVED.
- Structural Break dependency decisions: OPEN / NOT_APPROVED.
- JSON Schema changes: NOT_STARTED.
- Cross-field invariant changes: NOT_STARTED.
- Reference-model implementation: NOT_STARTED.
- Tests for these decisions: NOT_CREATED.
- Local test execution: NOT_EXECUTED.
- MQL5 implementation: NOT_STARTED.

No production state transition, BOS/MSS qualification, HTF bias behavior or trading action is authorized by this proposal set.
