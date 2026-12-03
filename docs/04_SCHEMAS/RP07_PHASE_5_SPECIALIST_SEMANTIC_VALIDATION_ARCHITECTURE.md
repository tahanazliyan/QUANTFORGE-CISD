# RP-07 Phase 5 — Specialist Semantic Validation Architecture

- Decision Record ID: `QF-CISD-RP07-PHASE-5-SPECIALIST-SEMANTIC-ARCH-001`
- Version: 0.1.0
- Status: ARCHITECTURE BASELINE DECIDED / TRACEABILITY AUDIT AUTHORED / SPECIALIST IMPLEMENTATION NOT STARTED
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Dependencies: RP-01 through RP-06 canonical decision records; RP-07 Phases 1–4F

## 1. Purpose

Phase 5 defines the specialist semantic-validation layer that verifies whether persisted CISD records are true to the canonical RP-01 through RP-06 rules, rather than merely well-formed and cross-reference-consistent.

The completed RP-07 Phase 4 gates provide distinct responsibilities:

- Phase 4A–4D: typed schema and event-family contracts.
- Phase 4E: generic cross-record consistency, typed references, temporal availability, dependency graph, lifecycle, freshness, eligibility and replay-lineage checks.
- Phase 4F: canonical event identity projection and deterministic identity verification.

Those gates do not independently recompute the market-structure truth represented by a record. Phase 5 closes that gap with specialist validators.

A Phase 5 pass means only that the supplied immutable evidence and records conform to the implemented RP-01 through RP-06 semantic rules for the declared dataset, replay lineage, cutoff and policy versions. It does not prove strategy profitability, predictive value, MQL5 execution correctness, broker behavior or permission to trade.

## 2. Normative authority and source precedence

The specialist validators MUST derive their rules from the following canonical decision records and contracts:

| Domain | Normative authority |
|---|---|
| RP-01 Source evidence and Swing | `SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md`; `SWING_CONFIRMATION_CONTRACT.md` |
| RP-02 Break reference | `RP02_BREAK_REFERENCE_DECISIONS.md`; `STRUCTURAL_BREAK_EVENT_CONTRACT.md` |
| RP-03 Directional authority | `RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md`; `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` |
| RP-04 Protected structure | `RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md` |
| RP-05 Continuation, BOS, MSS and consumption | `RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md` |
| RP-06 Lifecycle, freshness, correction and replay | `RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md`; Phase 4D and Phase 4E contracts |

Precedence rules:

1. Explicit DECIDED RP-01 through RP-06 decision records and their normative contracts are the source of truth.
2. RP-07 schema definitions serialize those decisions; schema shape does not override domain semantics.
3. Phase 4E and Phase 4F define generic record-integrity and identity gates; they do not replace specialist predicates.
4. `CISD_EVENT_INVARIANTS.md` and `CISD_REFERENCE_MODEL_COVERAGE_MATRIX.md` are working catalogues. Where a catalogue is marked DRAFT / NOT_APPROVED, it is not an independent authority and must be reconciled against the canonical decision records.
5. Historical proposals, examples, comments, old code and test expectations cannot silently supersede a DECIDED rule.

No specialist validator may invent a missing rule, threshold, fallback, ordering convention, tie-break or policy default. Any unresolved input or policy required by a rule produces an explicit blocked/ineligible outcome, not an inferred value.

## 3. Validation boundaries

### 3.1 Layered pipeline

The integrated validation pipeline is ordered as follows:

1. Strict JSON parsing: reject duplicate object keys, non-finite numbers and invalid encodings.
2. Draft 2020-12 schema validation: reject malformed or unsupported event records.
3. Phase 4F identity verification: recompute the registered canonical identity projection and SHA-256 identity.
4. Phase 4E generic cross-record validation: resolve typed references and verify generic temporal, lineage, lifecycle, freshness, dependency and replay consistency.
5. Build a read-only, immutable validation context and exact indexes for source revisions, domain records, policies, instrument specifications, calendars, dependencies and replay lineage.
6. RP-06 admission preflight: establish the applicable dataset/replay lineage, availability basis, evaluation cutoff, source correction status and point-in-time eligibility of evidence.
7. RP-01 source and Swing validation.
8. RP-02 break-reference selection and raw structural-break validation.
9. RP-03 canonical directional-authority and transition validation.
10. RP-04 protected-level selection, protection completeness and initialization/reversal validation.
11. RP-05 continuation selection, BOS/MSS role and purpose/epoch-scoped consumption validation.
12. RP-06 closure validation: lifecycle chains, freshness/consumer eligibility consistency, correction dependency closure, invalidation, reevaluation and replay invariants.
13. Integrated cross-contract validation and deterministic report generation.

RP-06 therefore has two explicit passes: an admission preflight before evidence can be consumed by RP-01 through RP-05, and a closure pass that validates the complete lifecycle/correction/replay record set. These are two stages of one RP-06 validator family, not two competing authorities.

A later gate cannot upgrade an earlier failure or blocked prerequisite. No validator repairs, mutates, backfills, reorders or silently normalizes persisted input.

### 3.2 Result semantics

The integrated run uses three top-level outcomes:

- `SPECIALIST_VALIDATION_PASSED`: every required validator completed and no semantic finding violates the declared contracts.
- `SPECIALIST_VALIDATION_FAILED`: available, schema-valid evidence contradicts one or more normative rules.
- `SPECIALIST_VALIDATION_BLOCKED`: a prerequisite, required source fact, policy, calendar, instrument specification, lineage or evaluation context is missing, ambiguous or unavailable, so the relevant semantic conclusion cannot safely be made.

A blocked result is not a pass and is not automatically proof that the market event is false.

Within a domain validator, domain outcomes such as `SELECTED`, `NO_ELIGIBLE_REFERENCE`, `AMBIGUOUS_SWING_ORDER`, `UNKNOWN`, `NEUTRAL`, `CONFLICTED`, `PENDING` and `INELIGIBLE` remain domain results. They must not be collapsed into the validator's execution status. For example, a correctly recorded `CONFLICTED` structural state can be semantically valid; an incorrectly recorded directional state in the presence of unresolved same-candle opposing evidence is a semantic failure.

### 3.3 Read-only specialist interface

Each specialist implements the same conceptual contract:

- Input: immutable event bundle, immutable validation context, exact cutoff, declared lineage, exact policy/contract versions and prerequisite results.
- Output: deterministic validation result containing validator ID/version, checked invariant IDs, findings, evidence references, and domain recomputation/comparison outcomes.
- Side effects: none.

Specialists must not depend on event array order unless the relevant canonical contract explicitly defines an ordered sequence. They must not query a mutable live market feed during validation. All inputs needed to reproduce a result must be captured in the validation bundle or referenced by immutable, versioned evidence.

## 4. Specialist validator responsibilities

### 4.1 RP-01 — Source Evidence and Swing Validator

**Responsibility:** recompute source admission and Swing truth from exact source candle revisions.

Required checks include:

- Exact logical candle identity, source/feed, instrument, timeframe, dataset/revision lineage and applicable instrument-specification revision.
- Finite, valid OHLC; `High >= max(Open, Close)`, `Low <= min(Open, Close)`, `High >= Low`.
- Canonical decimal and exact tick-size alignment using decimal/integer-tick arithmetic; no binary-float epsilon or tolerance-based equality.
- Closed-bar eligibility; a forming candle cannot participate in Swing confirmation.
- Seven actual source candle revisions in the canonical 3-left / candidate / 3-right window.
- Exact ordering, uniqueness, same declared source lineage and calendar-aware continuity; no synthetic or interpolated candles.
- Strict unique maximum for SwingHigh and strict unique minimum for SwingLow.
- High and Low predicates are independent. One outside candle may emit two distinct Swing identities; OHLC must not be used to infer intrabar order.
- Confirmation and availability times must reflect the third right-side close, all required source availability and actual evaluation completion.
- Missing, duplicate, out-of-order, malformed, unclosed or calendar-inconsistent source windows cannot confirm a Swing.
- A repaired source window creates a later appended evaluation; it cannot backdate availability or mutate the earlier incomplete result.
- A correction affects only Swing windows that actually reference the corrected source revision, with downstream invalidation handled through exact dependency edges.

Required blocked conditions include unavailable historical instrument specifications, missing calendar version, unknown source lineage, unresolved revision identity, unknown point-in-time availability where eligibility is required, or insufficient evidence to prove seven-bar continuity.

### 4.2 RP-02 — Break Reference and Structural Break Validator

**Responsibility:** independently recompute the exact raw break-reference selector and the strict closed-bar break predicate.

Required checks include:

- Break-reference selection policy is distinct from protected-level and continuation-level policies.
- Exact instrument, timeframe, side, source/replay lineage and evaluation context.
- Swing must be RP-01-valid, confirmed and available by the evaluation cutoff.
- Pivot time must strictly precede the closed break candle; confirmation and availability are gates, not ranking keys.
- Select the newest eligible Swing by pivot-candle market time.
- Multiple distinct identities at the maximal pivot time produce ambiguity; no arrival-order, insertion-order, price or lexical-ID tie-break.
- Select first, then check purpose-specific `STRUCTURAL_BREAK_REFERENCE` consumption. If the newest eligible candidate is consumed, return no eligible reference; do not fall back to an older candidate.
- A qualifying bullish break is a strict closed-bar close above the exact selected SwingHigh; a qualifying bearish break is a strict closed-bar close below the exact selected SwingLow, using canonical tick-normalized comparison.
- Candidate, rejected or incomplete evaluations do not create consumption.
- A raw break remains evidence only; it is not automatically a direction transition, BOS, MSS or trade authorization.

### 4.3 RP-03 — Structural Direction and Transition Authority Validator

**Responsibility:** recompute the sole canonical directional state for each exact instrument/timeframe stream and validate immutable transition history.

Required checks include:

- Structural Transition is the only directional authority; HTF Bias is a projection of exactly one immutable StructuralTransitionSnapshot.
- Structural direction is limited to `UNKNOWN`, `NEUTRAL`, `BULLISH`, `BEARISH`, `CONFLICTED`.
- Lifecycle, freshness, invalidation and consumer eligibility must not be represented as directional states.
- A raw break cannot independently change direction.
- Reversal requires a strict closed-bar break of the exact currently active Protected Level and must pass RP-04 protection-completeness acceptance.
- Counter-directional breaks of non-protected Swings do not reverse the controlling state.
- Events are ordered by canonical market bar sequence and break-candle identity, never by arrival, processing, database or event-ID order.
- Opposing valid breaks attributed to the same OHLC candle cannot be intrabar-ordered; the state must be `CONFLICTED` for the affected stream/cutoff.
- H1 and H4 are independent streams. H1 is the mandatory Model C1/C2 direction gate; H4 is descriptive context and has no default veto.
- Identical inputs, cutoff, lineage and policy versions must produce identical transition snapshots.
- Late evidence cannot rewrite an earlier as-known snapshot.

### 4.4 RP-04 — Protected Structure and Initialization Validator

**Responsibility:** recompute protected-anchor selection and verify that directional initialization/reversal is protection-complete and non-circular.

Required checks include:

- Protected-level selection uses its own versioned policy and never reuses the RP-02 or RP-05 selector.
- For initialization, the opposite-side candidate pivot lies strictly after the exact broken source Swing pivot and strictly before the break candle open time.
- Candidate confirmation and availability are no later than the break evaluation cutoff.
- Select the newest eligible candidate by pivot market time; maximal-time identity ambiguity fails closed without fallback.
- A raw break without a complete exact protected anchor cannot publish BULLISH/BEARISH; it yields an explicit pending evaluation and UNKNOWN for the current evaluation.
- BULLISH requires exactly one active Protected Low and no active Protected High; BEARISH requires exactly one active Protected High and no active Protected Low.
- UNKNOWN and NEUTRAL have no active directionally controlling protection; CONFLICTED cannot authorize directional consumers.
- The baseline observability floor for NEUTRAL is at least two distinct eligible confirmed SwingHigh identities and two distinct eligible confirmed SwingLow identities, with source integrity and continuity and no unresolved same-timeframe conflict. The exact versioned policy must be retained.
- After an active protection is broken, the old direction cannot remain current, but the opposite direction cannot be accepted until new opposite protection is complete.
- Protected identity remains stable except through a valid accepted transition or RP-05-authorized continuation protection update.
- No ATR, percentage-distance, body, visual-prominence or discretionary selector filter may be added.

### 4.5 RP-05 — Continuation, BOS, MSS and Consumption Validator

**Responsibility:** recompute continuation-level selection, role classification, protection updates, MSS acceptance and purpose/epoch-scoped consumption.

Required checks include:

- Continuation selector is distinct from break-reference and protected-level selectors.
- In BULLISH state, continuation candidate is a confirmed SwingHigh strictly after the latest accepted controlling/continuation break candle and strictly above the prior controlling bullish break-reference price. BEARISH is the exact mirrored SwingLow rule.
- Candidate must be source-integrity-valid and available by cutoff; newest pivot-time candidate wins; ambiguity and consumed-newest outcomes do not fall back.
- BOS requires the exact selected continuation Swing and a strict closed-bar close through it in the controlling direction.
- BOS is a same-direction state update, not an MSS and not a directional reversal.
- A BOS does not automatically replace protection. A replacement must satisfy the strict post-continuation-pivot / pre-BOS interval and strict strengthening rule; otherwise prior protection remains with an explicit result.
- MSS candidate requires a strict closed-bar breach of the exact active Protected Level against the controlling direction. A wick, equality, non-protected opposite Swing or inactive protection is not MSS.
- Accepted MSS requires RP-04 opposite protection completeness and an accepted opposite transition. A pending candidate cannot satisfy Model C2.
- Displacement is independent and is not a predicate for structural MSS.
- Consumption is append-only, exact-identity and purpose-scoped:
  - `STRUCTURAL_BREAK_REFERENCE`: exact selected Swing, per RP-02.
  - `CONTINUATION_BOS`: exact continuation Swing plus `directional_state_epoch_id`.
  - `PROTECTED_LEVEL_REVERSAL`: exact active protection plus `protection_epoch_id`; the breach consumes the protection epoch even if opposite protection remains pending.
- Same-direction BOS preserves the directional-state epoch. Accepted initialization/reversal changes it. A change in active Protected Level identity changes the protection epoch.
- No time-, retest-, reclaim-, candle-count- or manual-based re-arm is allowed for the same source identity. A new distinct eligible Swing is required.
- Duplicate consumption keys are idempotent; corrected replay uses a distinct lineage and consumption ledger.
- C2 requires the exact accepted H1 MSS role, exact pre-transition snapshot and accepted transition/snapshot, aligned with setup direction and available by the ModelQualification cutoff. C1 does not require MSS.

### 4.6 RP-06 — Lifecycle, Freshness, Eligibility, Correction and Replay Validator

**Responsibility:** validate the temporal and historical epistemology that controls whether RP-01 through RP-05 evidence can be consumed.

Admission preflight checks:

- Exact dataset/replay lineage and evaluation cutoff are explicit.
- Availability basis is exactly `OBSERVED_RECEIPT`, `SIMULATED_BAR_CLOSE` or `UNKNOWN`; these meanings are never interchanged.
- `UNKNOWN` availability cannot support point-in-time eligibility.
- `SIMULATED_BAR_CLOSE` remains an explicit research assumption, never historical receipt proof.
- Late evidence is unavailable to earlier cutoffs even if its market event time is earlier.
- Verified invalidation and lifecycle facts effective by the cutoff are applied only through exact causal dependency paths.

Closure checks:

- Lifecycle, freshness and consumer eligibility remain independent dimensions.
- `STALE` is not `INVALIDATED`; `SUPERSEDED` is not deletion; `CONSUMED` is not lifecycle; `EXPIRED` is not a universal lifecycle state.
- Freshness uses only an explicitly approved, versioned policy. No numeric TTL, bar-count expiry or timeframe threshold is invented.
- Missing/unapproved required freshness policy yields UNKNOWN or blocked/ineligible consumer result, never an assumed FRESH result.
- Correction records preserve old/new source revision identities, hashes, provenance and actual receipt/availability.
- Invalidation follows only exact recorded dependency edges and ordered causal paths. Temporal proximity, shared instrument/timeframe or mere later creation does not establish dependency.
- As-known and corrected-dataset replay remain separate immutable lineages; corrected replay does not overwrite earlier decisions or reuse the original consumption ledger.
- Re-evaluation appends new results; it cannot backdate availability or mutate prior records.
- Source outage, unsynchronized or partial history and unresolved provider correction block dependent qualification without synthesizing market evidence.
- Identical input lineage, cutoff, policies and replay manifest must be deterministic and idempotent.

## 5. Shared validation context and arithmetic

The integrated context must be immutable and contain, or resolve by exact immutable reference:

- canonical instrument identity and timeframe;
- source/feed and source revision identity;
- source and dataset/replay lineage;
- candle OHLC as canonical decimal values;
- the instrument specification and tick-size revision applicable to each source candle;
- versioned market/session calendar and timezone/DST rules;
- event, confirmation, source receipt, availability, evaluation cutoff and recorded timestamps where applicable;
- exact event, Swing, break, transition, protection, BOS/MSS, consumption and dependency identities;
- schema, semantic-contract, selector, transition, freshness and consumer-policy versions;
- replay manifest and correction set;
- availability basis and provenance.

Price comparison and equality MUST use exact canonical decimal or integer-tick arithmetic. Binary floating-point epsilon, implicit rounding, inferred tick size, current-spec substitution for historical bars, and undocumented tolerance are prohibited.

If a required context field is absent from the current Phase 4B/4C/4D payloads or referenced evidence, Phase 5 must first record a schema/contract gap. The validator must return BLOCKED for the affected conclusion. It must not silently add defaults or derive unavailable facts from local machine state.

## 6. Findings, determinism and test strategy

Every finding must contain:

- stable invariant ID and finding code;
- severity and domain validator ID/version;
- affected event/record ID and JSON pointer where applicable;
- exact evidence references and relevant cutoff/lineage;
- expected rule and observed contradiction or missing prerequisite;
- deterministic concise message.

Finding order is deterministic: invariant/finding code, domain validator, event/record ID, then JSON pointer. Findings must not depend on dictionary iteration, event-array order, host clock, random IDs or parallel completion order.

Each invariant family requires:

1. At least one coherent positive fixture.
2. Isolated negative fixtures that violate one invariant at a time.
3. Boundary fixtures for strict versus equal comparisons and cutoff boundaries.
4. Ambiguity fixtures proving no arbitrary tie-break or fallback.
5. Temporal fixtures for late, unavailable, corrected and as-known evidence.
6. Lineage fixtures for same-ID cross-dataset/replay rejection.
7. Metamorphic tests proving permutation invariance where input ordering is not normative.
8. Idempotency tests for exact duplicate delivery and conflicting same-identity content.
9. Differential checks that recompute the expected domain result independently of the event record being validated.

A validator must not merely compare one derived record against another derived record if both could share the same upstream error. Where possible, it must recompute from the lowest authoritative source evidence (for example, seven exact source candle revisions for Swing geometry).

No test may be counted as execution evidence until it runs in the target Windows environment or an explicitly approved CI environment and its report is captured.

## 7. Legacy reference-model isolation

The existing `tools/cisd-validation/reference_model.py` and `tools/cisd-validation/tests/test_reference_model.py` are an earlier exploratory CISD reference model. They contain separate delivery-run, CISD confirmation, sweep, displacement and FVG helpers. They are not the RP-01 through RP-06 specialist semantic validators.

The existing module uses floating-point inputs and a tolerance-based tick-alignment check, and includes legacy strategy predicates such as the delivery-run limit and sweep/displacement/FVG thresholds. Those behaviors MUST NOT be imported into the RP specialist validators or treated as canonical RP-01 through RP-06 semantics.

For safety and auditability:

- preserve the existing files and their historical tests;
- do not delete, silently rewrite or merge them into the specialist validator package;
- treat them as a separately named legacy/exploratory reference-model suite;
- new RP validators must use canonical decimal/tick arithmetic and only the approved RP decision records;
- any future migration or retirement of legacy helpers requires a separate explicit review and traceable decision.

## 8. Implementation work packages and gates

Phase 5 is divided into the following sequential work packages:

| Work package | Scope | Exit condition |
|---|---|---|
| 5A | Authority, field-sufficiency and invariant traceability audit | Every RP invariant maps to an authoritative decision, required evidence fields, validator owner and test family; missing schema facts are recorded |
| 5B | RP-01 source admission and Swing reference validator | Source and seven-candle Swing predicates independently recomputed with positive, negative, boundary, repair and correction fixtures |
| 5C | RP-02 break-reference and raw-break validator | Three selector domains remain separate; selection, consumption and strict break outcomes are recomputed |
| 5D | RP-03 directional authority validator | Snapshot/transition history, same-candle conflict and HTF projection rules are verified |
| 5E | RP-04 protected structure and initialization validator | Bounded anchor selection, protection completeness, UNKNOWN/NEUTRAL and pending initialization/reversal are verified |
| 5F | RP-05 continuation/BOS/MSS/consumption validator | Exact selectors, roles, protection update, epoch identity and no-rearm rules are verified |
| 5G | RP-06 specialist closure validator | Lifecycle, freshness, correction dependency closure, invalidation, reevaluation and replay are verified |
| 5H | Integrated specialist conformance | All validators execute deterministically over coherent end-to-end bundles and cross-contract adversarial cases |

Each work package must have its own decision/implementation record, stable invariant IDs, coverage-matrix entries, fixtures, unit tests, command-line validation output and target-Windows execution evidence.

No work package may mark a requirement VERIFIED based solely on schema presence, authored tests, code review or a smoke bundle that does not exercise the invariant.

## 9. Acceptance criteria

Phase 5 architecture is accepted when:

- [x] Canonical authority and precedence are explicit.
- [x] Generic Phase 4E/4F responsibilities are separated from specialist domain semantics.
- [x] Each RP-01 through RP-06 domain has one accountable specialist validator.
- [x] RP-06 preflight and closure responsibilities are separated without creating competing lifecycle authorities.
- [x] Missing evidence/policy is fail-closed and does not trigger invented defaults.
- [x] Exact decimal/tick arithmetic and read-only deterministic validation are mandatory.
- [x] Legacy reference-model code is explicitly isolated from the new RP specialist validators.
- [x] Sequential implementation work packages and evidence gates are defined.
- [x] Phase 5A structural invariant-traceability audit completed on Windows (7/7 tests; zero findings; 12 evidence gaps remain open).
- [ ] RP-01 through RP-06 specialist validators implemented.
- [ ] Integrated specialist adversarial suite executed.
- [ ] Target-Windows validation evidence captured.
- [ ] Independent semantic review completed.

## 10. Explicit exclusions

Phase 5 does not authorize:

- changing or relaxing any DECIDED RP-01 through RP-06 rule;
- adding undocumented strategy predicates, numeric freshness thresholds or selector fallbacks;
- changing the approved event identity recipe without a new decision;
- training or self-modifying a model to alter deterministic market-structure rules;
- Arena Agent execution or automated code promotion;
- MQL5 EA implementation, Strategy Tester claims, broker connectivity or order execution;
- live trading, AutoTrading, capital allocation or production deployment.

## 11. Current status — 2026-11-22

- RP-07 Phase 5 architecture: DECIDED / DOCUMENTED.
- Phase 5A traceability baseline: AUDITED ON WINDOWS; 52 RP-01..RP-06 invariants, 12 explicitly cross-linked evidence gaps and 42 gap↔invariant links; 7/7 audit tests passed with zero findings.
- Phase 5A automated traceability audit: LOCALLY VALIDATED ON WINDOWS; result `PHASE5A_TRACEABILITY_AUDIT_PASSED`, generated `2026-11-22T14:16:59.4907872Z` UTC, audited commit `5d9506f6b9f95200db053eaeaf0735d4ea8a43ff`, 7/7 tests, zero findings. Scope is structural only; 12 evidence gaps remain OPEN.
- Phase 4E/4F: locally validated; see the Phase 5A matrix execution inventory for exact user-reported counts and scope.
- Phase 5B3/5B4/5B5: locally validated for their declared schema/hash, generic cross-record and C1/C2 fixture scopes; none is a substitute for RP specialist semantic validation.
- RP-01 Source & Swing: Phase 5B6 increment 1 authored; target-Windows validation pending; full admission policy interpreter and authoritative source/registry evidence remain open. RP-02 through RP-06 specialist implementation: NOT STARTED.
- Existing legacy reference model: PRESERVED / OUTSIDE RP SPECIALIST SCOPE.
- `main`: UNCHANGED.
- Live trading authorization: NOT_GRANTED.


### Phase 5B6 — RP-01 implementation increment 1 (2026-11-22)

- Status: IMPLEMENTATION AUTHORED / TARGET-WINDOWS VALIDATION PENDING.
- Module: `tools/cisd-validation/rp01_source_swing.py`.
- Tests: `tools/cisd-validation/test_rp01_source_swing.py` (26 authored test methods).
- Runner: `tools/local-validation/Run-Phase5B_RP01SourceSwingValidationWithClipboard.ps1`.
- Scope: source-admission evidence preflight; OHLC and exact tick checks; seven-revision source-window integrity; per-revision historical calendar/specification binding; independent strict SwingHigh/Low recomputation; dual-pivot; point-in-time availability and cutoff.
- Explicit limitation: SOURCE_ADMISSION policy body interpretation, raw-payload/admission hash verification, actual registry/calendar resolution, source-specific finality proof, synchronization range reconciliation, correction dependency closure and MT5/provider acquisition are not implemented in this increment.
- No provider or broker has been selected. All twelve Phase 5A evidence gaps remain open. Authored tests are not considered passed until the local Windows report is inspected.
