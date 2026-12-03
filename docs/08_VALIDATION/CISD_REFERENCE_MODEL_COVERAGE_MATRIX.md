# CISD Reference Model Coverage Matrix

- Version: 0.1.0
- Status: DRAFT / NOT_APPROVED
- Branch: assistant/direct-development
- Scope: deterministic Python reference model and its unit-test suite
- Related:
  - `tools/cisd-validation/reference_model.py`
  - `tools/cisd-validation/tests/test_reference_model.py`
  - `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`
  - `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md`
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_DECISION_PROPOSALS.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md`
  - `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md`\n
  - `docs/04_SCHEMAS/MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md`

## 1. Evidence Status

The repository currently contains **56 authored unittest methods** in `test_reference_model.py`.

This is a source inspection count only. It does not establish that the tests have executed successfully. Until a local Windows test report is received and inspected, execution status remains:

- Test definitions: CREATED.
- Source review: REVIEWED (repository inspection only).
- Local execution: NOT_EXECUTED / AWAITING_LOCAL_EVIDENCE.
- Test pass status: NOT_ESTABLISHED.

## 2. Current Coverage

| Domain | Current implementation | Existing test coverage | Status |
|---|---|---|---|
| Candle classification | Bullish, bearish, doji | Classification, invalid OHLC, tick alignment, NaN/infinite price and tick-size rejection | PARTIAL |
| Delivery Run | Contiguous same-direction closed candles, fixed first Open Origin, directional extreme, 200-bar cap | Origin/extreme, doji start, mixed direction, 200-bar boundary, unclosed candle, mixed tick size | PARTIAL |
| CISD confirmation | Strict closed-candle Close across Origin; confirmation body direction irrelevant | Bullish/bearish, wick-only rejection, equality rejection, unclosed and invalid candle rejection, tick-size mismatch | PARTIAL |
| Liquidity sweep | Penetration threshold and reclaim within 0–3 bars | Both sides, exact 0.02 ATR boundary, reclaim equality rejection, elapsed-bar boundaries, invalid ATR/side, non-finite numeric rejection | PARTIAL |
| Displacement | Direction, body >= 0.8 ATR, body ratio >= 0.60 | Exact body and ratio thresholds, bullish/bearish direction, wrong direction, zero range, invalid ATR/direction, non-finite numeric rejection | PARTIAL |
| FVG geometry | Three-candle gap geometry and width >= 0.05 ATR | Bullish/bearish geometry, exact width boundary both directions, below-threshold width, touching boundaries, invalid ATR/direction, non-finite numeric rejection | PARTIAL |
| Swing confirmation | RP-01 semantic contract decided; RP-07 typed payload integrated; reference model not implemented | No Swing reference-model tests yet | SCHEMA_SPECIFIED / MODEL_NOT_IMPLEMENTED |
| Equal High/Low clustering | Not implemented | None | NOT_IMPLEMENTED |
| HTF structural bias | Design contract created: `HTF_STRUCTURAL_BIAS_CONTRACT.md` (PROPOSED / NOT_APPROVED); reference model not implemented | None | SPECIFIED_PROPOSAL / NOT_IMPLEMENTED |
| MSS | Not implemented | None | NOT_IMPLEMENTED |
| MTF availability/no-lookahead | Not implemented | None | NOT_IMPLEMENTED |
| Session and DST calendar | Not implemented | None | NOT_IMPLEMENTED |
| FVG mitigation lifecycle | Not implemented | None | NOT_IMPLEMENTED |
| Parent Setup lifecycle | Not implemented | None | NOT_IMPLEMENTED |
| Model A/B/C1/C2 evidence qualification | Not implemented | None | NOT_IMPLEMENTED |
| Event lineage and immutable audit history | Not implemented | None | NOT_IMPLEMENTED |

## 3. Required Additions to Existing Implemented Domains

These are test gaps, not permission to change strategy semantics:

1. Candle: zero/negative tick size; all OHLC envelope permutations; exact tick-alignment tolerance; non-finite numeric input policy (now rejected with `INVALID_NUMERIC_INPUT` in implemented numeric paths).
2. Delivery Run: one-candle run; exactly 200 and 201 bars; Origin remains the first candle Open when a later candle extends the extreme; run supersession is not yet represented by the reference model.
3. CISD: exact one-tick crossing above/below Origin; same-tick equality; both directions with confirmation candle body opposing the event; invalid run direction.
4. Sweep: exact 0.02 ATR boundary, zero/negative ATR and invalid liquidity side are now covered. Strict reclaim equality is tested as rejection, consistent with the existing strict greater-than/less-than implementation; retain this convention for explicit strategy review.
5. Displacement: exact 0.60 ratio and 0.8 ATR boundaries, wrong direction, invalid direction and non-positive ATR are now covered. Non-finite numeric inputs are now rejected with `INVALID_NUMERIC_INPUT`; point-in-time ATR provenance remains open.
6. FVG: exact 0.05 ATR boundary is now covered for both bullish and bearish geometry; invalid direction and non-positive ATR are covered. Event ordering/window checks require event-time inputs and remain open.

## 4. New Deterministic Test Work Packages

### WP-RM-01 — Swing Confirmation

Normative contract: `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md` v0.3.0 (DECIDED BASELINE / RP-01 THROUGH RP-06 INTEGRATED). RP-01 decisions are recorded in `docs/04_SCHEMAS/SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md` v1.0.0.

The historical proposal file remains an audit artifact only; it is superseded by the normative RP-01 D1-D5 decisions. Strict extrema, independent dual-pivot behavior, calendar-aware repair, immutable revisions/corrections, and availability basis are DECIDED.

Carried-forward parameters:
- Left bars = 3.
- Right bars = 3.
- A swing becomes available only after all three right-side bars have closed and source data is available.
- No lookahead or retroactive availability.

Normative strict geometry rejects only the tied pivot type; High and Low are evaluated independently, and one outside candle may emit two distinct Swing records. Gap recovery and correction lineage are decided. The reference-model implementation and deterministic tests remain NOT_IMPLEMENTED.

Required tests:
- Confirmed swing high and low.
- Candidate not available before the third right-side close.
- Availability-time ordering and immutable source-window identity.
- Tie and dual-pivot behavior after approval.
- Missing bars and timeframe discontinuity.
- Duplicate pivot identity under identical input.

### WP-RM-02 — HTF Bias and MSS

Design proposal created: `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md` (QF-CISD-HTF-BIAS-001 v0.1.0, PROPOSED / NOT_APPROVED). No reference-model implementation or test execution is claimed.

Candidate resolutions for HTF D1-D9 are documented in `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_DECISION_PROPOSALS.md` (PROPOSED / FOR STRATEGY-OWNER REVIEW); none is approved.

Blocking decisions D1-D9 include swing selection, break lifecycle, direction transition, same-timeframe conflict, freshness, invalidation, H1/H4 aggregation, MSS identity/deduplication, and structural initialization.

Required tests after the structural break/invalidation contract is finalized:
- Bullish and bearish confirmed structure.
- Neutral versus Unknown versus Stale versus Conflicted.
- Bias only consumes source swings and breaks available at evaluation time.
- Bullish MSS requires a closed-bar Close above the latest confirmed Swing High.
- Bearish MSS requires a closed-bar Close below the latest confirmed Swing Low.
- Wick-only break rejection.
- C1 optional MSS versus C2 mandatory MSS.

Blocking specification details:
- Exact swing selection when multiple candidates coexist.
- Break-event lifecycle and invalidation.
- Conflict resolution when bullish and bearish evidence overlap.
- Staleness thresholds.
- H1/H4 aggregation and Model C alignment policy.
- Structural initialization and MSS/bias-event deduplication.

### WP-RM-03 — MTF Temporal Integrity

Required tests:
- HTF bar cannot be consumed before close and confirmation availability.
- Lower-timeframe event cannot backdate HTF evidence.
- Availability-time ordering under asynchronous data arrival.
- Missing/stale HTF source behavior.
- Deterministic replay produces identical event ordering.

### WP-RM-04 — Sessions and DST

Required tests after a versioned calendar contract is selected:
- UTC conversion.
- DST spring-forward and fall-back transitions.
- Session open/close inclusivity.
- Holiday and early-close handling.
- Calendar version is retained in the evaluation snapshot.

Blocking specification details:
- Authoritative timezone database/calendar source.
- Exact session boundaries.
- Holiday treatment and broker/server timestamp normalization.

### WP-RM-05 — FVG Mitigation

Required tests after mitigation semantics are approved:
- Touch, midpoint, and full-fill candidate definitions kept distinct.
- No mitigation inferred from future bars.
- Mitigation availability timestamp.
- Partial versus complete mitigation.
- Re-arm/expiry policy.

Current mitigation semantics are OPEN. Do not implement a production assumption.

### WP-RM-06 — Parent Setup and Model Qualification

Required tests after lifecycle contracts are finalized:
- Parent Setup creation, qualification, expiry, invalidation, and supersession.
- Acyclic lineage.
- Duplicate opportunity prevention.
- Model A does not require Sweep/Displacement/FVG/HTF.
- Model B requires Sweep and CISD.
- C1 requires B evidence, Displacement, FVG, and aligned HTF Bias; MSS optional.
- C2 requires all C1 evidence plus MSS.
- Rejections preserve machine-readable reason codes.
- Evaluation time cannot precede evidence availability.

## 5. Implementation Guardrails

- Do not implement unresolved behavior by assumption.
- Every new rule must cite its requirement and source provenance.
- Every boundary rule must have positive, negative, and exact-boundary tests.
- Reference model must remain deterministic and independent of MT5 APIs.
- Tests must not use future data or wall-clock-dependent behavior.
- Strategy semantics must not be altered merely to make a test pass.
- A passing Python reference suite does not prove MQL5 parity, broker execution correctness, or trading profitability.

## 6. Recommended Execution Order

1. Obtain and inspect the pending local Windows test-run report; the suite now contains 56 authored methods.
2. Run JSON Schema validation separately and retain its report.
3. Close the unambiguous test gaps in the existing implemented functions.
4. Resolve and approve the Swing Confirmation contract's D1-D4 decisions; finalize other blocked structural/calendar/mitigation/lifecycle contracts.
5. Implement WP-RM-01 through WP-RM-06 with tests and evidence.
6. Establish schema-to-reference-model contract tests.
7. Only then begin the MQL5 shared-core implementation.

## 7. Acceptance Gate

This matrix is accepted for planning only when reviewed. It does not certify test execution or implementation correctness.

The reference-model validation gate remains BLOCKED until:
- Local unit tests execute and produce an inspectable report.
- JSON Schema Draft 2020-12 validation executes and passes.
- Implemented invariants have deterministic test coverage.
- All unresolved behaviors remain explicitly blocked or are resolved through versioned decisions.


### WP-RM-07 — Market Structure Event Lifecycle

Design proposal created: `docs/04_SCHEMAS/MARKET_STRUCTURE_EVENT_LIFECYCLE_CONTRACT.md` (QF-CISD-MSTRUCT-LIFECYCLE-001 v0.1.0, PROPOSED / NOT_APPROVED).

Scope:
- Immutable structural evidence and append-only lifecycle events.
- Explicit lineage across Swing, LiquidityLevel, StructuralBreak, consumption, MSS and HTF Bias snapshots.
- Event-time, confirmation-time, availability-time and recorded-time separation.
- Purpose-scoped consumption and duplicate-event prevention.
- Supersession versus invalidation semantics.
- Transitive correction/invalidation propagation and point-in-time replay.
- Shared-source MSS/bias-break linkage without double-counting.

No event schema, invariant, reference-model or MQL5 implementation has been changed. The lifecycle contract intentionally leaves Swing D1-D4 and HTF D1-D9 unresolved and does not approve any of their current proposals.

Required tests after prerequisite decisions and contract approval:
- Event identity, dependency lineage and acyclicity.
- Availability-time enforcement and late-arriving evidence.
- Purpose-scoped consumption and idempotent replay.
- StructuralBreak/MSS shared-source deduplication.
- Append-only supersession and verified invalidation propagation.
- As-known versus corrected-dataset replay.
- Missing lineage, ambiguous ordering and failure-injection behavior.

Status:
- Specification: CREATED / PROPOSED.
- Schema updates: NOT_STARTED.
- Reference-model implementation: NOT_IMPLEMENTED.
- Tests: NOT_CREATED.
- Local execution: NOT_EXECUTED.


### WP-RM-08 — Structural Break Event

Design proposal created: `docs/04_SCHEMAS/STRUCTURAL_BREAK_EVENT_CONTRACT.md` (QF-CISD-STRUCTURAL-BREAK-001 v0.1.0, PROPOSED / NOT_APPROVED).

Scope:
- Closed-bar strict Close comparison against an explicitly supplied eligible structural level.
- Exact source Swing/level identity, provenance and availability-time lineage.
- Candidate versus confirmed break semantics.
- Event identity, idempotency and repeated-close/duplicate prevention.
- Separation of StructuralBreakEvent from CISD, MSS and HTF Bias.
- Same-candle dual-side ambiguity and fail-closed conflict handling.
- Append-only correction, supersession and invalidation behavior.

Blocking dependencies:
- Swing D1-D4 remain unapproved.
- HTF D1 source Swing selection, D2 consumption/re-arm, D3 direction transition, D4 conflict resolution, D6 invalidation, D8 MSS linkage and D9 initialization remain unapproved.
- No production StructuralBreakEvent selection or emission may be implemented until the applicable decisions and contract are approved.

Required tests after approval:
- Strict bullish/bearish one-tick boundaries, equality and wick-only rejection.
- Closed-bar and source availability enforcement.
- Source identity, symbol/timeframe compatibility and provenance.
- Idempotent replay and repeated-break/consumption semantics.
- MSS shared-source lineage without double counting.
- Ambiguous dual-side break handling.
- Correction propagation and as-known versus corrected replay.

Status:
- Specification: CREATED / PROPOSED.
- JSON Schema changes: NOT_STARTED.
- Reference-model implementation: NOT_IMPLEMENTED.
- Tests: NOT_CREATED.
- Local execution: NOT_EXECUTED.

### WP-RM-09 — Structural Transition State Machine

Design proposal created: `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` (QF-CISD-STRUCTURAL-TRANSITION-001 v0.1.0, PROPOSED / NOT_APPROVED).

Scope:
- Per-symbol, per-timeframe immutable structural state snapshots.
- Explicit separation of UNKNOWN, NEUTRAL, BULLISH, BEARISH, CONFLICTED, STALE and INVALIDATED.
- Proposed Protected High/Low designation with exact source Swing identity.
- Strict HH/HL/LH/LL relational labels that do not independently establish trend.
- Continuation versus reversal transition semantics.
- BOS and MSS as distinct structural roles linked to, but not conflated with, StructuralBreakEvent.
- Repeated-break idempotency, source consumption/re-arm dependencies and conflict handling.
- Availability-time, immutable lineage, correction propagation and as-known versus corrected replay.
- Independent H1/H4 state streams; no synthetic cross-timeframe sequence.

Blocking dependencies:
- Swing Confirmation D1-D4 remain PROPOSED / NOT_APPROVED.
- Structural Break source selection and lifecycle decisions remain PROPOSED / NOT_APPROVED.
- HTF Structural Bias D1-D9 remain PROPOSED / NOT_APPROVED.
- State-machine decisions ST-D1 through ST-D12 are proposals only.
- Protected-level selection, initialization, continuation, reversal, break consumption/re-arm, conflict ordering, freshness, invalidation and MSS identity are not approved.

Required tests after approval:
- UNKNOWN versus NEUTRAL initialization boundaries.
- Strict tick-normalized HH/HL/LH/LL classification.
- Protected-level source eligibility and no-retroactive availability.
- Same-direction continuation and protected-level reversal.
- Non-protected counter-directional break handling.
- BOS/MSS role identity and shared-source deduplication.
- Repeated-break idempotency and approved consumption/re-arm behavior.
- Same-candle dual-side and unordered transition conflict handling.
- Immutable state history, correction propagation and point-in-time replay.
- H1/H4 isolation and exact HTF snapshot lineage.

Status:
- Specification: CREATED / PROPOSED.
- Cross-contract review: AUTHOR SELF-REVIEW ONLY.
- Strategy-owner approval: NOT_APPROVED.
- JSON Schema/invariants: NOT_UPDATED.
- Reference-model implementation: NOT_IMPLEMENTED.
- Tests: NOT_CREATED.
- Local execution: NOT_EXECUTED.

Decision proposal companion:
- `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_DECISION_PROPOSALS.md`
- Proposal Set: `QF-CISD-STRUCTURAL-TRANSITION-DECISIONS-001 v0.1.0`
- Covers ST-D1 through ST-D12 with recommended baselines, rationale, alternatives, dependencies and implementation order.
- All decisions: PROPOSED / NOT_APPROVED.
- Strategy-owner review: NOT_COMPLETED.
- No schema, reference-model or test implementation is authorized by the proposal document.


### WP-RM-10 — Cross-Contract Consistency and Structural Contract Closure

Audit created: `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_CROSS_CONTRACT_CONSISTENCY_AUDIT.md` (QF-CISD-CROSS-CONTRACT-AUDIT-001 v0.1.0, AUTHOR SELF-REVIEW ONLY / NOT_APPROVED).

Scope:
- Cross-contract consistency across Swing Confirmation, Structural Break, Structural Transition, HTF Structural Bias and Market Structure Event Lifecycle.
- Typed separation of structural-state, HTF-bias and event-lifecycle domains.
- Raw break source selection versus protected-level selection.
- Directional reversal parity between Structural Transition and HTF Bias.
- Initialization and pending-protection semantics.
- Purpose-scoped consumption, repeated-break and re-arm behavior.
- BOS/MSS role identity and shared-source evidence deduplication.
- Canonical availability-time, evaluation-cutoff and correction dependency-closure rules.
- JSON Schema and semantic invariant coverage gaps.

Findings:
- F-01 through F-03: BLOCKER — state-domain identity, source-selection mismatch and reversal-predicate mismatch.
- F-04: HIGH — initialization/protected-level dependency cycle.
- F-05 through F-08: HIGH/BLOCKER — lifecycle naming collision, consumption/re-arm, missing structural schema records and missing structural invariants.
- F-09 through F-11: MEDIUM — observability threshold, freshness semantics and canonical temporal cutoff.
- F-12 through F-14: HIGH — audit traceability, role deduplication and correction dependency closure.

Required dependencies:
- WP-RM-01 Swing Confirmation.
- WP-RM-02 HTF Bias and MSS.
- WP-RM-07 Market Structure Event Lifecycle.
- WP-RM-08 Structural Break Event.
- WP-RM-09 Structural Transition State Machine.

No strategy decision has been approved by this audit. No JSON Schema, invariant, reference-model or MQL5 implementation was changed.

Status:
- Audit document: CREATED.
- Review: AUTHOR SELF-REVIEW ONLY.
- Independent review: NOT_COMPLETED.
- Strategy-owner approval: NOT_APPROVED.
- Decision closure: NOT_STARTED.
- Schema/invariant implementation: NOT_STARTED.
- Reference-model implementation: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local execution: NOT_EXECUTED.


### WP-RM-11 — Structural Decision Consolidation and Resolution Architecture

Consolidation register created: `docs/04_SCHEMAS/STRUCTURAL_DECISION_CONSOLIDATION_REGISTER.md` (QF-CISD-STRUCTURAL-DECISION-CONSOLIDATION-001 v0.1.0, PROPOSED / NOT_APPROVED).

Scope:
- Consolidates Swing Confirmation D1-D4, HTF Structural Bias D1-D9, Structural Transition ST-D1-ST-D12 and cross-contract audit findings F-01-F-14.
- Establishes typed domain boundaries for Swing evidence, raw StructuralBreakEvent, StructuralTransition state, BOS/MSS roles, HTF Bias projection and lifecycle records.
- Separates raw break-reference selection, protected-level selection and continuation-level selection.
- Proposes Structural Transition as per-timeframe directional authority and HTF Bias as a typed projection, subject to strategy-owner approval.
- Defines a two-phase initialization/protection-completeness option to avoid circular prerequisites and retroactive protection.
- Consolidates purpose-scoped consumption, role identity/deduplication, UNKNOWN/NEUTRAL observability, freshness, temporal cutoffs and correction dependency closure.
- Defines eight dependency-ordered resolution packages RP-01 through RP-08 and explicit schema/reference-model readiness gates.

Consolidated decisions:
- CSD-01 through CSD-13.
- All recommendations remain PROPOSED / NOT_APPROVED.
- Source Swing D1-D4, HTF D1-D9 and Structural Transition ST-D1-ST-D12 are mapped but not approved by consolidation.
- Owner decisions are explicitly required for directional authority, selector separation, initialization representation, protection completeness, neutral observability, freshness, consumption cardinality, evidence deduplication and correction trust/lineage.

Dependencies:
- WP-RM-01 Swing Confirmation.
- WP-RM-02 HTF Bias and MSS.
- WP-RM-07 Market Structure Event Lifecycle.
- WP-RM-08 Structural Break Event.
- WP-RM-09 Structural Transition State Machine.
- WP-RM-10 Cross-Contract Consistency Audit.

Status:
- Consolidation register: CREATED.
- Cross-contract mapping: AUTHOR REVIEWED.
- Independent review: NOT_COMPLETED.
- Strategy-owner approval: NOT_APPROVED.
- Decision approvals recorded: NONE.
- JSON Schema changes: NOT_STARTED.
- Invariant changes: NOT_STARTED.
- Reference-model implementation: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local execution: NOT_EXECUTED.

Acceptance gate:
- Every CSD decision must receive an explicit APPROVE / REJECT / DEFER record.
- No schema or reference-model implementation may assume an unresolved option.
- RP-01 through RP-06 must reach approved semantic boundaries before RP-07 schema/invariant design is accepted.


### WP-RM-12 — Delegated Technical Decision Authority and Evidence Governance

Governance policy created:
`docs/00_CONTROL_CENTER/TECHNICAL_DECISION_AUTHORITY_AND_EVIDENCE_GOVERNANCE.md` (QF-CISD-GOV-TECH-AUTHORITY-001 v1.0.0, ACTIVE PROJECT WORKING POLICY).

Existing governance document updated:
`docs/00_CONTROL_CENTER/DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md`.

Structural decision register updated:
`docs/04_SCHEMAS/STRUCTURAL_DECISION_CONSOLIDATION_REGISTER.md`.

Scope:
- Records the project owner's explicit delegation of technical and strategy-semantic decision authority to ChatGPT.
- Removes the requirement for the owner to approve each specialist technical decision individually.
- Separates technical decision authority from product objectives, capital allocation, live trading authorization and protected-branch release authority.
- Establishes an evidence hierarchy, decision method, status vocabulary and adversarial review requirements.
- Requires explicit distinction between DECIDED, SPECIFIED, IMPLEMENTED, VALIDATED, EMPIRICALLY_SUPPORTED and RELEASE_ELIGIBLE.
- Preserves fail-closed behavior when evidence is insufficient and preserves independent-review limitations.

Decision status:
- Delegation recorded: YES.
- Authority policy: CREATED.
- Existing governance alignment: UPDATED.
- CSD-01 through CSD-13: NOT YET INDIVIDUALLY DECIDED.
- RP-01 through RP-08: NOT YET CLOSED.
- JSON Schema changes: NOT_STARTED.
- Structural reference-model implementation: NOT_STARTED.
- New structural tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Live trading authorization: NOT_GRANTED.

Next work:
- Begin RP-01 — Source Evidence Foundation.
- Reconcile source Swing evidence, source revisions, point-in-time availability and correction provenance.
- Decide the Swing D1-D4 rules under the delegated authority policy before using them as prerequisites for downstream structural contracts.


### WP-RM-13 — RP-01 Source Evidence Foundation

Decision record created:
`docs/04_SCHEMAS/SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md` (QF-CISD-SOURCE-EVIDENCE-DECISIONS-001 v1.0.0).

Updated normative contract:
`docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md` v0.2.0.

Historical proposal set resolved:
`docs/04_SCHEMAS/SWING_CONFIRMATION_DECISION_PROPOSALS.md` v1.0.0.

Scope:
- Unique strict SwingHigh/SwingLow extrema and independent tie rejection.
- Dual-pivot outside-candle handling without OHLC intrabar-order inference.
- Calendar-aware source-window continuity and append-only gap-repair reevaluation.
- Immutable candle source observations/revisions, provenance and content hashes.
- Correction lineage and transitive invalidation of affected descendants only.
- As-known versus corrected-data replay separation.
- Explicit availability basis: OBSERVED_RECEIPT, SIMULATED_BAR_CLOSE or UNKNOWN.
- MQL5 ingestion constraints for current bars, CopyRates ordering, incomplete history and historical specification metadata.

Decision status:
- RP01-D1 through RP01-D5: DECIDED.
- Source evidence rules: SPECIFIED.
- Parent Swing contract integration: UPDATED.
- Historical decision proposal: RESOLUTION NOTICE ADDED.
- JSON Schema changes: DEFERRED TO RP-07.
- Invariant changes: NOT_STARTED.
- Reference-model implementation: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical strategy validation: NOT_PERFORMED.
- Live trading authorization: NOT_GRANTED.

Acceptance notes:
- No synthetic candles are permitted.
- No silent feed mixing is permitted within a Swing source window.
- No historical availability is backdated after repair or correction.
- The 3/3 geometry remains a project baseline, not an empirically proven profitability claim.

Next:
- RP-02 — Break Reference Semantics.
- Establish the exact eligible Swing selection and source-break reference contract, including tie/recency handling, availability cutoff and consumed-source semantics, without conflating it with protected-level or continuation-level selection.


### WP-RM-14 — RP-02 Break Reference Semantics

Decision record: `docs/04_SCHEMAS/RP02_BREAK_REFERENCE_DECISIONS.md` (QF-CISD-RP02-BREAK-REFERENCE-001 v1.0.0).

Normative integration:
- `docs/04_SCHEMAS/STRUCTURAL_BREAK_EVENT_CONTRACT.md` v0.2.0.
- `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md` v0.2.0.
- `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` RP-02 selector-boundary addendum.
- `docs/04_SCHEMAS/STRUCTURAL_DECISION_CONSOLIDATION_REGISTER.md` RP-02 resolution update.

Decisions:
- RP02-D1: raw break, protected-level and continuation-level selectors are distinct versioned policies.
- RP02-D2: candidate eligibility requires exact symbol/timeframe/source lineage, confirmed Swing, RP-01 integrity and point-in-time availability.
- RP02-D3: newest eligible Swing ordered by pivot-candle market time; confirmation/availability are gates, not ranking keys; unresolved maximal-time identity collision blocks selection.
- RP02-D4: one-time purpose-scoped consumption for `STRUCTURAL_BREAK_REFERENCE`; consumed newest reference returns no reference and never falls back to older Swing.
- RP02-D5: explicit evaluation cutoff and no retroactive use of late/corrected evidence.
- RP02-D6: typed selector outcomes and stable blocked/no-reference semantics.

Status:
- RP02-D1 through RP02-D6: DECIDED.
- Raw break-reference specification: UPDATED.
- HTF D1: RESOLVED.
- HTF D2 selector-facing semantics: DECIDED; full lifecycle implementation deferred.
- Protected-level selector: DEFERRED TO RP-04.
- Continuation selector: DEFERRED TO RP-05.
- JSON Schema/invariants: DEFERRED TO RP-07.
- Reference-model implementation: NOT_STARTED.
- Structural tests: NOT_CREATED.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Live trading authorization: NOT_GRANTED.

Required future tests: newest pivot-time selection despite later arrival of older Swing; exclusion of unconfirmed/unavailable Swing; symbol/timeframe/source isolation; maximal-time identity collision; same-price distinct pivots; consumed newest reference with no fallback; independent consumption purposes; no consumption by candidate/rejected break; late source/correction no-retroactivity; deterministic replay.

Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION AND VALIDATION PENDING.


### WP-RM-15 — RP-03 Directional State Authority

Decision record: `docs/04_SCHEMAS/RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md` (QF-CISD-RP03-DIRECTIONAL-AUTHORITY-001 v1.0.0).

Normative integration:
- `docs/04_SCHEMAS/STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` v0.2.0.
- `docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md` v0.3.0.
- `docs/04_SCHEMAS/STRUCTURAL_DECISION_CONSOLIDATION_REGISTER.md` RP-03 resolution update.

Decisions:
- RP03-D1: Structural Transition is sole canonical directional authority per symbol/timeframe; HTF Bias is a projection.
- RP03-D2: structural direction (UNKNOWN/NEUTRAL/BULLISH/BEARISH/CONFLICTED) is separate from lifecycle/freshness/eligibility.
- RP03-D3: non-protected counter-directional break is evidence only; reversal requires active Protected Level break under RP-04 identity/acceptance gates.
- RP03-D4: order by canonical timeframe bar sequence/event time, never arrival order; opposing same-candle OHLC evidence -> CONFLICTED; tick ordering deferred.
- RP03-D5: HTF Bias references exact immutable same-timeframe StructuralTransitionSnapshot.
- RP03-D6: H1 mandatory Model C1/C2 directional gate; H4 secondary context only, no fallback/override/veto by default.
- RP03-D7: point-in-time projection, no late-data retroactivity and deterministic replay.

Resolution status:
- CSD-03: RESOLVED.
- CSD-01/CSD-05 domain separation: DECIDED; schema field migration deferred.
- HTF D3/D4/D7: RESOLVED within RP-03 scope.
- ST-D6/ST-D12: RESOLVED; ST-D7 PARTIALLY RESOLVED.
- Protected-level/initialization: DEFERRED TO RP-04.
- Continuation/BOS/MSS/consumption lifecycle: DEFERRED TO RP-05.
- Freshness/correction: DEFERRED TO RP-06.
- JSON Schema/invariants: DEFERRED TO RP-07.
- Reference model/tests: NOT_STARTED / NOT_CREATED (RP-08).
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Live authorization: NOT_GRANTED.

Required tests: sole authority/projection consistency; no independent HTF flip; protected vs non-protected opposite break; canonical bar ordering independent of arrival order; same-candle opposing OHLC -> CONFLICTED; late evidence no retroactivity; H1/H4 independent streams; missing H1 blocks Model C; H4 disagreement is context only; lifecycle/freshness does not mutate direction; deterministic replay.

Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION AND VALIDATION PENDING.


### WP-RM-16 — Historical Status Reconciliation for RP-01 to RP-03

Earlier sections of this matrix preserve the status and review context that existed when their source proposals were first authored. Where those historical passages say Swing D1-D4, HTF D1-D4/D7, CSD-03, or Structural Transition ST-D6/ST-D7/ST-D12 were unapproved/proposed, those statements are superseded by the later decision records and integrations:
- RP-01: `docs/04_SCHEMAS/SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md`.
- RP-02: `docs/04_SCHEMAS/RP02_BREAK_REFERENCE_DECISIONS.md`.
- RP-03: `docs/04_SCHEMAS/RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md`.

Current authority status is determined by those decision records and the latest contract versions, not by historical proposal snapshots. RP-04 through RP-06 remain pending; RP-07/RP-08 schema, reference-model and test work remain unimplemented.


### WP-RM-17 — RP-04 Protected Structure & Initialization

Decision record: docs/04_SCHEMAS/RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md (QF-CISD-RP04-PROTECTED-STRUCTURE-001 v1.0.0).

Normative integration:
- docs/04_SCHEMAS/STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md v0.3.0.
- docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md v0.4.0.
- docs/04_SCHEMAS/STRUCTURAL_DECISION_CONSOLIDATION_REGISTER.md RP-04 resolution update.

Decisions:
- RP04-D1: Protected Low/High is selected from the strict interval after the exact broken source Swing pivot and before the break candle; select newest eligible candidate by pivot market time.
- RP04-D2: exact source identity, same-stream lineage, temporal gates, ambiguity blocking and no fallback.
- RP04-D3: directional state requires complete active protection (BULLISH -> Protected Low; BEARISH -> Protected High).
- RP04-D4: non-circular initialization from RP-02 raw break plus independent RP-04 anchor selection.
- RP04-D5: missing protection after initial/reversal break -> pending evaluation and UNKNOWN; prior snapshots immutable.
- RP04-D6: baseline observability requires two distinct eligible confirmed SwingHighs and two distinct eligible confirmed SwingLows; 2+2 is not empirically calibrated.
- RP04-D7: point-in-time availability, correction lineage and deterministic replay.
- RP04-D8: active protection remains stable until a permitted accepted transition; continuation updates are RP-05.

Resolution:
- CSD-04: RESOLVED.
- CSD-09: baseline semantics RESOLVED; empirical calibration remains open.
- ST-D1/ST-D2/ST-D4: RESOLVED within RP-04.
- ST-D8: RESOLVED for UNKNOWN/NEUTRAL baseline.
- HTF D9: RESOLVED.
- RP-05 continuation/BOS/MSS/protection replacement and consumption/re-arm remain deferred.
- RP-06 freshness/correction lifecycle remains deferred.
- RP-07 JSON Schema/invariants and RP-08 reference model/tests remain unimplemented.

Required tests: bounded anchor interval; bullish/bearish symmetry; strict interval boundaries; latest eligible pivot-time candidate; unavailable/late candidate; ambiguous maximal-time identity; source-lineage mismatch; no fallback; no ATR/body/visual filter; initialization without prior direction; no candidate -> UNKNOWN/pending; protected-break without new anchor -> UNKNOWN/pending; 2+2 observability boundary; incomplete source continuity; late evidence no retroactivity; correction replay immutability; stable protection against newer unqualified swings; exact HTF projection and no independent selection.

Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION AND VALIDATION PENDING.


### WP-RM-18 — RP-05 Continuation, BOS/MSS Roles and Consumption

Decision record: docs/04_SCHEMAS/RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md (QF-CISD-RP05-CONTINUATION-ROLES-CONSUMPTION-001 v1.0.0).

Normative integration:
- docs/04_SCHEMAS/STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md v0.4.0.
- docs/04_SCHEMAS/STRUCTURAL_BREAK_EVENT_CONTRACT.md v0.3.0.
- docs/04_SCHEMAS/HTF_STRUCTURAL_BIAS_CONTRACT.md v0.5.0.
- docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md remains DRAFT / NOT_APPROVED; its MSS predicate is clarified by RP-05.

Decisions:
- RP05-D1: independent continuation selector; bullish requires a newer confirmed SwingHigh above prior controlling high; bearish requires newer confirmed SwingLow below prior controlling low; exact lineage, cutoff, newest pivot-time, ambiguity blocking and no fallback.
- RP05-D2: BOS is a same-direction strict closed-bar break of the exact selected continuation level; one BOS role, same-direction snapshot update.
- RP05-D3: protection updates only from a confirmed/available opposite-side Swing in the strict RP-04 anchor interval that strengthens protection; otherwise retain prior protection.
- RP05-D4: MSS is a strict closed-bar break of the exact active Protected Level against current direction; accepted only with RP-04 opposite protection completeness.
- RP05-D5: displacement remains separate from MSS; one source break may support transition and MSS role but counts once.
- RP05-D6: append-only purpose/epoch-scoped consumption; no time/retest/reclaim re-arm; new Swing identity required.
- RP05-D7: repeated/overlapping evidence idempotency, one selected BOS level per candle, same-candle opposing OHLC -> CONFLICTED.
- RP05-D8: C1 MSS optional; C2 requires accepted direction-matched H1 MSS linked to exact accepted H1 transition and bias snapshot.

Resolution:
- CSD-06: RESOLVED semantically; serialization RP-07, correction propagation RP-06.
- CSD-12: RESOLVED.
- ST-D3, ST-D5, ST-D11: RESOLVED.
- HTF D2 and D8: RESOLVED within RP-05.
- RP-06 freshness/expiry/correction lifecycle remains deferred.
- RP-07 schema/invariants and RP-08 reference model/tests remain unimplemented.

Required tests:
- continuation selector excludes swings at/before prior accepted break candle;
- strict HH/LL extension and tick-normalized equality;
- pivot confirmation/availability cutoff and source lineage;
- newest eligible candidate and maximal-time ambiguity;
- consumed newest candidate has no older fallback;
- strict closed-bar BOS and wick/equality rejection;
- one BOS per continuation level/epoch; repeated close idempotency;
- bullish/bearish protection strengthening symmetry;
- no anchor retains old protection; equal/weaker candidate cannot replace;
- protection update candidate late/unavailable/ambiguous handling;
- exact protected-level break vs non-protected counter-break;
- MSS candidate vs accepted MSS with RP-04 completeness;
- MSS does not require displacement; Model C displacement/FVG gates remain separate;
- one shared source break counted once across StructuralBreak/BOS/MSS/HTF update;
- purpose-scoped consumption does not globally block other purposes;
- no time/retest/reclaim re-arm; new Swing identity re-arm;
- C1 optional MSS; C2 requires accepted direction-matched H1 MSS;
- H4 cannot substitute for H1; pending MSS cannot qualify C2;
- same-candle opposing OHLC -> CONFLICTED;
- late evidence, corrected replay and deterministic identity.

Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION AND VALIDATION PENDING.


Historical WP-RM-02 and earlier WP-RM-09 MSS proposal/test wording (including "latest confirmed SwingHigh/SwingLow") is retained only as an audit snapshot. The normative MSS predicate and current required tests are superseded by RP05-D4/D5/D8 and WP-RM-18: exact active Protected Level break, RP-04 acceptance, H1 C2 gate, and independent displacement/FVG features.


## WP-RM-19 — RP-06 Lifecycle, Freshness, Correction and Replay

**Decision source:** `docs/04_SCHEMAS/RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` v1.0.0.

Required reference-model/test coverage:
- lifecycle, freshness and consumer eligibility are independent typed dimensions;
- STALE does not imply INVALIDATED; SUPERSEDED preserves earlier-cutoff historical validity;
- invalidation requires exact cause and dependency path;
- correction reaches actual direct/transitive descendants only; unaffected branches remain unchanged;
- missing/cyclic/ambiguous lineage quarantines affected projection and fails closed;
- correction/retry is idempotent and preserves original consumption history;
- AS_KNOWN_AT_TIME excludes revisions unavailable at each cutoff;
- CORRECTED_DATASET has distinct replay manifest, event identity and consumption ledger;
- identical replay manifest is deterministic;
- missing/unapproved freshness threshold -> UNKNOWN and no required consumer eligibility;
- Model A/B do not inherit H1/H4 gate; C1 requires eligible H1; C2 additionally requires exact accepted H1 MSS; H4 cannot substitute;
- late evidence/correction cannot rewrite earlier decisions;
- MT5 partial/-1/not-ready/unsynchronized CopyRates is unavailable/pending, not empty market;
- reconnect alone does not restore eligibility; repair must be reconciled and availability must not be backdated.

Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION AND VALIDATION PENDING. No RP-06 tests have been executed.


## WP-RM-20 — RP-07 Canonical Event Envelope and Identity

**Architecture source:** `docs/04_SCHEMAS/RP07_CANONICAL_EVENT_ENVELOPE_IDENTITY_ARCHITECTURE.md` v0.1.0.

Required reference-model and validator coverage:

- envelope and payload remain distinct; event discriminator must select exactly one matching payload schema;
- event identity is stable across schema-only serialization upgrades when semantic identity is unchanged;
- changed source revision, semantic role, dependency set, relevant policy/contract version or replay lineage produces the appropriate distinct identity;
- identity projection excludes recorded-at, transport message ID, retry count, host and schema serialization version;
- identical canonical identity projection produces identical event ID across process/retry order;
- same event ID with a different canonical identity projection is quarantined as an identity conflict; last-write-wins is prohibited;
- duplicate JSON object keys, non-finite numbers and non-canonical exact-price representations are rejected before identity hashing;
- availability basis is explicit; UNKNOWN and SIMULATED_BAR_CLOSE cannot be misrepresented as observed receipt;
- derived records require exact dataset/replay lineage; corrected replay is isolated from as-known lineage and consumption;
- unknown event type fails closed; event_type/payload mismatch is rejected;
- schema version, semantic contract version and policy versions remain separately resolvable;
- causation/correlation metadata never substitutes for dependency graph edges;
- envelope contains no mutable universal status; lifecycle/freshness/eligibility/consumption are independent records;
- Draft 2020-12 composition and final object closure are tested, including `unevaluatedProperties` behavior.

Status: ARCHITECTURE DECIDED / ENVELOPE AND INITIAL DOMAIN UNION PARTIALLY INTEGRATED / REFERENCE MODEL NOT_IMPLEMENTED / TESTS NOT_CREATED / FULL VALIDATION NOT_EXECUTED.


## WP-RM-21 — Common Primitives, Typed IDs & Legacy Compatibility

**Status:** TEST DESIGN SPECIFIED / REFERENCE MODEL NOT IMPLEMENTED / TESTS NOT CREATED

**Source decision record:** `docs/04_SCHEMAS/RP07_COMMON_PRIMITIVES_AND_TYPED_IDENTIFIERS.md`
**Coverage target:** RP-07 Phase 3 common types, envelope prerequisites and legacy compatibility.

Required deterministic test families:

1. **Enum domain separation**
   - SetupDirection accepts only BULLISH/BEARISH.
   - StructuralDirection accepts only UNKNOWN/NEUTRAL/BULLISH/BEARISH/CONFLICTED.
   - LifecycleState accepts only CANDIDATE/CONFIRMED/REJECTED/SUPERSEDED/INVALIDATED.
   - FreshnessState accepts only FRESH/STALE/UNKNOWN/NOT_APPLICABLE.
   - EligibilityDecision accepts only ELIGIBLE/INELIGIBLE/PENDING.
   - CONSUMED, EXPIRED, STALE, and ELIGIBLE are rejected in the wrong domains.
   - Legacy Direction remains BULLISH/BEARISH.

2. **Availability and replay**
   - OBSERVED_RECEIPT requires an observed availability timestamp.
   - SIMULATED_BAR_CLOSE requires explicit assumption provenance.
   - UNKNOWN cannot carry a fabricated timestamp or pass point-in-time eligibility.
   - Replay mode is only AS_KNOWN_AT_TIME or CORRECTED_DATASET.
   - Live/forward lineage is not accepted as a historical replay mode.
   - Corrected and as-known lineage references cannot be interchanged.

3. **Canonical timestamps**
   - UTC Z representation is accepted.
   - Offset-bearing timestamps are rejected from canonical persisted records or normalized before persistence.
   - Invalid calendar dates and malformed timestamps are rejected by semantic parsing even when schema format assertion is disabled.
   - Recorded time is never substituted for source availability.

4. **Canonical decimal and price**
   - Canonical decimal lexical forms are accepted; exponent notation, leading plus, unnecessary leading zeroes and trailing fractional zeroes are rejected.
   - Exact tick alignment succeeds/fails at decimal boundaries without binary epsilon.
   - Legacy numeric Price remains valid only in the legacy payload branch.
   - New domain payloads reject numeric JSON prices where canonical decimal strings are required.

5. **Typed identifiers**
   - Each typed alias rejects empty strings.
   - Provider-issued source IDs remain representable without SHA-256 prefix requirements.
   - Derived IDs are checked against their family-specific full-digest identity recipe by semantic validation.
   - Same ID with a different canonical identity projection/payload is quarantined as an identity conflict.

6. **Typed references and envelope prerequisites**
   - Contract/policy references require exact ID and version.
   - Derived records require dataset lineage.
   - Replay-derived records require replay manifest and dataset lineage.
   - Source-ingestion records do not fabricate replay manifests.
   - Envelope has no mutable universal status/lifecycle_state.
   - Causation/correlation metadata does not satisfy typed dependency-edge requirements.

7. **Legacy compatibility**
   - The nine legacy root branches remain individually valid with their existing required fields and enums.
   - No legacy record is forced to provide event_type, envelope, payload, producer, source lineage, replay manifest or historical receipt time when absent.
   - Legacy numeric Price and Direction semantics remain unchanged.
   - A legacy payload cannot be silently interpreted as a new tagged domain event.

8. **Draft 2020-12 composition**
   - Exact event_type-to-payload mapping is enforced for new records.
   - Unknown event_type and mismatched payload fail.
   - $ref/oneOf/allOf/if-then-else/unevaluatedProperties interactions are tested with positive and negative fixtures.
   - Unknown properties are rejected at the intended envelope and payload boundaries without accidentally rejecting valid composed properties.

**Execution status:** The common primitive and envelope definitions are present. Full schema validator and semantic validator remain pending; no Phase 3 fixture suite has been executed.


## WP-RM-21 implementation evidence update

The additive schema provides common primitive/enum/typed-reference definitions and `EventEnvelope`. The legacy nine definitions remain unchanged. The root now contains ten branches: the original nine legacy branches plus one strict `DomainEventRecord` union. JSON parsing and targeted structure/decimal-pattern smoke checks passed; this is not full Draft 2020-12 validation. Conditional fixtures, semantic validator tests, and local execution remain NOT_CREATED / NOT_RUN.


## WP-RM-22 — RP-07 Phase 4B Source Revision, Correction and Swing Payloads

**Decision source:** `docs/04_SCHEMAS/RP07_PHASE_4B_SOURCE_AND_SWING_PAYLOAD_CONTRACTS.md` v0.1.0.

**Schema implementation:** `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`.
**Semantic invariant catalogue:** `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md` v0.2.0.

Required schema and semantic-validator test families:

1. **SOURCE_CANDLE_REVISION — valid and invalid records**
   - provider-issued revision identity accepted;
   - local monotonic observation revision accepted;
   - neither/both revision identity alternatives rejected;
   - canonical instrument, timeframe, source feed and source lineage required;
   - bar open/close timestamps and versioned calendar reference required;
   - positive canonical OHLC/tick-size values accepted;
   - malformed OHLC envelope rejected semantically;
   - exact historical tick alignment accepted/rejected without binary epsilon;
   - unclosed/forming bar cannot be admitted;
   - OBSERVED_RECEIPT requires envelope availability and payload source_received_time;
   - SIMULATED_BAR_CLOSE requires a versioned availability_assumption_ref;
   - UNKNOWN cannot carry fabricated availability_time;
   - source revision content hash recomputation and duplicate/conflict handling.

2. **SOURCE_CORRECTION — append-only lineage**
   - valid correction links distinct original and corrected revision IDs;
   - both revisions resolve to the same source/feed, instrument, timeframe and bar-open logical key;
   - missing original/corrected revision rejected;
   - equal old/new content hashes rejected for a material correction;
   - missing correction provenance/reason rejected;
   - observed correction requires correction_source_received_time;
   - correction availability cannot be backdated;
   - untrusted/ambiguous provider correction is quarantined;
   - only exact dependent Swing windows and true descendants are invalidated;
   - original as-known replay and consumption history remain immutable.

3. **SWING_CONFIRMATION — seven-candle geometry**
   - exactly seven unique source candle revision IDs in canonical order;
   - pivot index is exactly 3; left/right confirmation counts are exactly 3;
   - strict unique SwingHigh and SwingLow;
   - equal-high rejection affects only SwingHigh;
   - equal-low rejection affects only SwingLow;
   - dual-pivot outside candle produces two distinct Swing IDs and shared window identity;
   - pivot candle revision is the fourth window element;
   - confirmation candle revision is the seventh window element;
   - mixed instrument/timeframe/source lineage rejected;
   - missing/duplicate/out-of-order/calendar-discontinuous/unclosed dependency rejected;
   - pivot price matches source High or Low according to swing_type;
   - availability is no earlier than confirmation, all dependency availability and evaluation completion;
   - deterministic identity and correction/replay isolation.

4. **Envelope/payload discrimination and compatibility**
   - exact SOURCE_CANDLE_REVISION discriminator maps only to SourceCandleRevisionPayload;
   - exact SOURCE_CORRECTION discriminator maps only to SourceCorrectionPayload;
   - exact SWING_CONFIRMATION discriminator maps only to SwingConfirmationPayload;
   - event-type/payload mismatch rejected;
   - unknown event types fail closed;
   - undeclared envelope/payload properties rejected;
   - all nine legacy records remain valid without invented envelope metadata;
   - legacy numeric Price and Direction remain unchanged.

5. **Canonical decimal lexical boundaries**
   - accept 0, 0.1, 0.001, 1, 1.25 and generic -0.5;
   - positive decimal specialization accepts only strictly positive values;
   - reject leading zeroes, trailing fractional zeroes, exponent notation, plus sign and negative zero;
   - exact tick alignment remains semantic, not a regex assertion.

**Current evidence:** JSON parse PASS; targeted decimal regular-expression smoke cases PASS. Fifteen positive schema fixtures exist (nine legacy plus six domain-event fixtures); twenty-two negative schema probes are authored. Full Draft 2020-12 validation NOT_RUN. Fixture/validator execution NOT_EXECUTED. Semantic validator NOT_IMPLEMENTED. Local Windows execution NOT_EXECUTED.


## WP-RM-23 — RP-07 Phase 4C Schema Validation Execution Evidence

**Evidence source:** user-executed Windows validation output, 2026-11-21.

- Isolated Python environment: `%LOCALAPPDATA%\\QUANTFORGE-CISD\\schema-venv`.
- `jsonschema`: 4.26.0 (environment previously verified).
- Schema definitions checked: 87.
- Positive fixtures accepted: 24/24.
- Negative probes rejected: 31/31.
- Direct validator exit code: 0.
- Result: `SCHEMA_VALIDATION_PASSED`.

The full local orchestrator also reran schema validation successfully. Its compile stage reported `BLOCKED_SOURCE_NOT_CREATED` because `QUANTFORGE_CISD.mq5` does not yet exist; this is not a compiler failure. Orchestrator exit code 2 is therefore not a full-pipeline pass.

This evidence does not establish semantic cross-record invariants, reference-model unit-test success, MQL5 compilation, Strategy Tester correctness, or trading performance.

## WP-RM-24 — RP-07 Phase 4D Lifecycle, Eligibility, Dependency and Replay Schema Integration

**Decision source:** `docs/04_SCHEMAS/RP07_PHASE_4D_LIFECYCLE_ELIGIBILITY_DEPENDENCY_REPLAY_CONTRACTS.md` v0.1.0.

Seven strict payload/wrapper families have been integrated:

- `LIFECYCLE_TRANSITION`
- `FRESHNESS_ASSESSMENT`
- `CONSUMER_ELIGIBILITY_DECISION`
- `DEPENDENCY_EDGE_RECORDED`
- `INVALIDATION_RECORDED`
- `REEVALUATION_RECORDED`
- `REPLAY_MANIFEST`

Schema structure currently reports 103 definitions, 16 tagged domain-event branches and 10 root branches (the original nine legacy branches plus the tagged domain-event union). The schema's internal `$ref` structural scan reports no unresolved references.

Seven positive fixtures and eight negative schema probes were added for Phase 4D. The combined fixture suite now contains 31 positive records and 39 negative probes.

**Execution status:** Phase 4D Draft 2020-12 meta-validation and fixture execution are PENDING on the user's isolated Windows environment. The structural scan is not a substitute for the validator. Cross-record semantic validator and reference-model tests remain NOT_IMPLEMENTED / NOT_RUN.


## WP-RM-25 — RP-07 Phase 4D Local Schema Validation Evidence

**Evidence source:** user-executed Windows validation report, 2026-11-21.

- Isolated interpreter: `%LOCALAPPDATA%\\QUANTFORGE-CISD\\schema-venv\\Scripts\\python.exe`.
- Schema definitions: 103.
- Positive fixtures accepted: 31/31.
- Negative probes rejected: 39/39.
- Validator exit code: 0.
- Result: `SCHEMA_VALIDATION_PASSED`.

The report-capture workflow is now standardized in `tools/local-validation/Run-SchemaValidationWithClipboard.ps1`: synchronize the approved branch, run the isolated validator, write a report under LocalAppData, and copy that same report to Clipboard. This is an operational convenience, not semantic-validation evidence.

**Remaining:** cross-record semantic validator and coherent multi-event fixtures are NOT_IMPLEMENTED / NOT_RUN; reference-model integration and MQL5 source/compile remain separate gates.


## WP-RM-26 — RP-07 Phase 4E Cross-Record Semantic Validator

**Decision source:** `docs/04_SCHEMAS/RP07_PHASE_4E_CROSS_RECORD_SEMANTIC_VALIDATION_CONTRACT.md` v0.1.0.

**Implementation artifacts:**
- `tools/cisd-validation/validate_semantics.py`
- `tools/cisd-validation/semantic_smoke_bundle.json`
- `tools/cisd-validation/test_validate_semantics.py`
- `tools/local-validation/Run-LocalValidation.ps1`
- `tools/local-validation/Run-SchemaValidationWithClipboard.ps1`

**Authored implementation coverage:**
- strict duplicate-key/non-finite JSON parsing and schema prerequisite;
- closed event-type to typed-domain-ID registry;
- duplicate/conflicting event and domain-record identity detection;
- typed reference resolution, type mismatch, ambiguity and cross-dataset rejection;
- canonical UTC and availability/recorded-time ordering;
- point-in-time evidence cutoff and UNKNOWN availability rejection;
- lifecycle predecessor/state continuity, branch/cycle detection and invalidation cause presence;
- freshness evidence and ELIGIBLE decision consistency;
- dependency self-edge, temporal ordering, cycle and ordered invalidation path checks;
- reevaluation trigger/target/invalidation reference checks;
- as-known/corrected replay manifest output/input lineage checks.

**Unit-test inventory:** thirteen authored tests currently cover the coherent positive bundle, missing typed reference, UNKNOWN availability, dependency cycle, stale freshness under ELIGIBLE, lifecycle predecessor mismatch, duplicate domain identity, replay output-lineage mismatch, deterministic finding ordering, exact duplicate-delivery idempotency, same-event-ID content conflict, cross-dataset reference rejection, and typed-reference mismatch.

**Target-Windows execution evidence (2026-11-21):**
- Synchronized approved branch at commit `35ac0b28acdc0167f45955b0e15307e83a0d75aa`; sync exit 0; working tree CLEAN.
- Draft 2020-12 schema: 103 definitions, 31/31 positive fixtures, 39/39 negative probes rejected; exit 0.
- Semantic unit tests: 13/13 passed; exit 0.
- Coherent bundle: 6 events, 9 invariant families, 0 findings; `SEMANTIC_VALIDATION_PASSED`; exit 0.
- Overall Phase 4E gates: schema, semantic unit tests and semantic bundle all PASSED.

**Evidence boundary:** this verifies the executed baseline suite, not exhaustive RP-06 coverage or specialist semantic correctness.

**Explicit exclusions:** RFC 8785/JCS and SHA-256 identity recomputation; full RP-01 Swing-window and source-correction semantics; RP-02/RP-04 structural selection; RP-03 transition authority; RP-05 BOS/MSS/consumption epoch correctness; strategy C1/C2 qualification; MQL5 compile, Strategy Tester, broker execution and trading authorization remain separate gates.


## WP-RM-27 — RP-07 Phase 4F Canonical Event Identity Projection Decision

**Decision source:** `docs/04_SCHEMAS/RP07_PHASE_4F_CANONICAL_EVENT_IDENTITY_VERIFICATION.md` v0.1.0.

The identity projection recipe `1.0.0` is now explicitly defined. It includes the recipe version, event type, semantic contract ID/version, availability basis, complete typed payload, and present policy/source/dataset/replay/availability provenance members. It excludes event ID itself, schema version, producer metadata, persistence time, causation IDs and correlation ID.

The canonicalization contract is RFC 8785 JCS over the projection, UTF-8 encoding, SHA-256, full 64-character lowercase digest, and a deterministic event-family prefix. Unknown recipe versions and event types fail closed. The Phase 4E validator is not yet changed; integration is gated on dedicated conformance and identity tests.

**Execution status:** DECISION RECORDED / IMPLEMENTATION PENDING / NO JCS OR IDENTITY PASS CLAIMED.

**Next acceptance gates:** RFC 8785 Appendix B vectors, Unicode/property-order tests, projection inclusion/exclusion tests, SHA-256 known-answer tests, per-event-family fixtures, and target-Windows execution.


## WP-RM-28 — RP-07 Phase 4F Canonical Identity Implementation Baseline

**Decision source:** `docs/04_SCHEMAS/RP07_PHASE_4F_CANONICAL_EVENT_IDENTITY_VERIFICATION.md` v0.1.0.

**Implementation artifacts:**
- `tools/cisd-validation/identity_contract.py`
- `tools/cisd-validation/test_identity_contract.py`
- `tools/cisd-validation/validate_identity.py`
- `tools/cisd-validation/identity_smoke_bundle.json`
- `tools/cisd-validation/requirements-identity.txt`
- `tools/local-validation/Run-Phase4FIdentityValidationWithClipboard.ps1`

The implementation uses the pinned, hash-verified `rfc8785==0.1.4` package; applies a closed envelope projection allowlist; rejects unknown event types, unsupported recipes, duplicate JSON keys, non-finite values and invalid Unicode; computes full SHA-256 event IDs; and validates the dedicated bundle after the Draft 2020-12 schema gate.

**Authored tests:** RFC 8785 Appendix B number samples, RFC section 3 canonical serialization sample, UTF-16 property ordering, SHA-256 known answer, strict JSON rejection, projection inclusion/exclusion, array-order behavior, unsupported recipe/event type, unknown envelope member, missing required member and event-ID mismatch.

**Execution status:** IMPLEMENTATION CREATED / TESTS AUTHORED / TARGET-WINDOWS EXECUTION PENDING. No Phase 4F pass is claimed. The existing Phase 4E validator and fixtures are intentionally unchanged.
