# HTF Structural Bias — Decision Proposals

- Proposal Set ID: QF-CISD-HTF-BIAS-DECISIONS-001
- Version: 0.1.0
- Status: PROPOSED / FOR STRATEGY-OWNER REVIEW
- Parent contract: QF-CISD-HTF-BIAS-001 v0.1.0
- Branch: assistant/direct-development

## 1. Purpose and Governance

This document converts the nine blocking questions in `HTF_STRUCTURAL_BIAS_CONTRACT.md` into explicit candidate decisions with a recommended baseline, rationale, alternatives and consequences.

These are recommendations, not approvals. No strategy-owner decision is implied by authorship, commit, review, or the existence of a recommendation. The parent contract remains PROPOSED / NOT_APPROVED until the required decisions are explicitly approved and versioned.

The proposals prioritize deterministic replay, point-in-time correctness, conservative handling of ambiguous data, and a small initial implementation surface.

## 2. Decision Summary

| ID | Topic | Recommended baseline | Approval state |
|---|---|---|---|
| D1 | Swing selection | Latest eligible confirmed swing of the required type before the break candle | PROPOSED |
| D2 | Break lifecycle | A swing can be consumed by one qualifying break; preserve it and append a break/consumption event | PROPOSED |
| D3 | Direction transition | Direction persists until a qualifying opposite structural break; initialization requires sufficient structure | PROPOSED |
| D4 | Same-timeframe conflict | Same candle breaking both sides is CONFLICTED without ordered tick evidence; otherwise process closed bars chronologically | PROPOSED |
| D5 | Freshness | Bar-count-based freshness, evaluated per timeframe; initial numeric threshold deferred to evidence review | PROPOSED |
| D6 | Invalidation | Verified source correction invalidates dependent derived records through append-only supersession/recomputation | PROPOSED |
| D7 | H1/H4 aggregation | H1 alone is the mandatory Model C primary gate; H4 is secondary context and does not override H1 | PROPOSED |
| D8 | MSS identity | MSS remains a distinct event; a shared source break may satisfy both roles only when explicitly linked and not double-counted as two independent observations | PROPOSED |
| D9 | Initialization | Require valid confirmed swing context and an available qualifying break; otherwise UNKNOWN, not a guessed direction | PROPOSED |

## 3. Detailed Proposals

### D1 — Swing Selection

**Recommended:** For a candidate bullish break, select the most recent eligible confirmed SwingHigh on the same symbol and timeframe whose availability is no later than the break evaluation cutoff. For a candidate bearish break, select the most recent eligible confirmed SwingLow under the same constraints.

Eligibility must also require that the swing has not already been consumed by a prior qualifying break under the approved D2 lifecycle.

**Rationale:** This is mechanically reproducible and avoids introducing undefined "protected swing" terminology into the first reference implementation.

**Alternatives:** Protected swing sequence; last unbroken structural pivot; hierarchical major/minor swing classification.

**Consequence:** This simple rule may classify more local breaks than a discretionary protected-swing model. If research shows that this is not the intended market-structure concept, a new versioned selection policy is required rather than a silent implementation adjustment.

### D2 — Break Lifecycle

**Recommended:** A confirmed break appends a structural-break event referencing the exact swing and break candle. The referenced swing transitions to a consumed-for-break state for that break direction and cannot independently generate another break event. The original swing record remains immutable.

Do not infer the next protected swing from the break itself. A subsequent eligible confirmed swing is recorded independently; the rule that establishes a protected level remains subject to D3 and later review.

**Rationale:** Prevents duplicate events from repeated closes beyond the same level while preserving the evidence trail.

**Alternatives:** Permit repeated break events; consume only after retest; use a protected-swing state machine.

**Consequence:** Retest-based re-arming is excluded from the initial baseline unless separately specified.

### D3 — Direction Transition

**Recommended:** Treat the latest valid structural direction as persistent state:
- A qualifying bullish break establishes BULLISH.
- A qualifying bearish break establishes BEARISH.
- A later qualifying opposite-direction break changes the state.
- A later same-direction break refreshes structural evidence but does not create a second independent direction.
- NEUTRAL is reserved for an adequately observable initialized structure with no controlling directional break under the approved state machine.
- UNKNOWN is used before sufficient valid structure exists.

The precise structural preconditions for a qualifying opposite break depend on D1/D2 and must be encoded explicitly in the approved state machine.

**Rationale:** Separates "observable but not directional" from "not enough evidence."

**Alternatives:** Reset to NEUTRAL after every break; require a sequence of two breaks for reversal; use a protected-swing reversal model.

**Consequence:** The proposed persistence rule is intentionally simple. It must not be interpreted as a complete ICT protected-high/low definition.

### D4 — Same-Timeframe Conflict

**Recommended:**
1. Process completed HTF candles in chronological order.
2. If one candle closes beyond both the latest eligible SwingHigh and SwingLow, mark that evaluation CONFLICTED unless authoritative ordered tick data establishes the sequence and the approved contract explicitly permits tick-resolved ordering.
3. Do not use OHLC high/low ordering to infer which side broke first.
4. If two separate closed candles produce opposite breaks, the later available qualifying event controls the state, subject to source integrity and D2 consumption.
5. If timestamps or source ordering cannot establish a deterministic sequence, return CONFLICTED.

**Rationale:** Avoids manufacturing intrabar sequence from OHLC data.

**Alternatives:** Always prioritize one direction; use candle body direction; resolve by tick replay only.

**Consequence:** Some outside-range HTF candles will produce no directional bias. This is a deliberate conservative outcome.

### D5 — Freshness

**Recommended:** Define freshness in completed bars on the evaluated timeframe, not wall-clock age alone. Store both the number of completed bars since the controlling structural evidence and elapsed UTC duration for diagnostics. A threshold must be calibrated separately for H1 and H4 and versioned.

**Initial numeric threshold:** DEFERRED. Do not insert a guessed value into production code. Research should compare several candidate thresholds and quantify the resulting UNKNOWN/STALE rates and Model C opportunity impact.

**Rationale:** Bar-count freshness adapts to timeframe and avoids confusing market closures with missing data. Elapsed time remains useful for monitoring.

**Alternatives:** Fixed UTC duration; session-based expiry; no staleness.

**Consequence:** Until thresholds are approved, STALE cannot be generated by an arbitrary timeout. It may only be represented in design fixtures or by an explicitly approved policy version.

### D6 — Invalidation and Source Corrections

**Recommended:** Treat a verified historical source correction as a new provenance event. Identify all dependent swings, breaks, bias snapshots and qualifications. Append invalidation/supersession records and recompute only forward from the corrected point-in-time dataset version. Never mutate the original event or rewrite the original decision record.

A correction received at time T must not make the corrected value appear available before T in a live point-in-time replay.

**Rationale:** Preserves both what the system knew then and what the corrected dataset says now.

**Alternatives:** Rewrite historical records; ignore corrections after a fixed delay; invalidate only direct dependents.

**Consequence:** Requires dependency lineage and dataset versioning. Full downstream propagation must be tested before production use.

### D7 — H1/H4 Aggregation

**Recommended baseline:** H1 is the mandatory primary bias input for Model C. H4 is retained as secondary context and monitoring evidence but does not override, replace, or silently veto H1 in the initial Model C qualification contract.

If H1 is unavailable, Model C cannot pass its HTF gate; H4 is not a fallback. H1/H4 disagreement is recorded as cross-timeframe context and may be studied in research reports, but does not alter the baseline decision until a separate approved policy exists.

**Rationale:** This follows the established timeframe hierarchy and avoids adding an unvalidated multi-timeframe voting rule.

**Alternatives:** Require H1/H4 alignment; H4 veto; weighted/score-based aggregation.

**Consequence:** The initial C1/C2 gate remains simple and auditable. H4 confluence can be evaluated later through controlled ablation without changing baseline semantics.

### D8 — MSS Identity and Double Counting

**Recommended:** MSS must have its own event identity and explicit predicate, source swing reference, break candle reference and availability time. A single underlying structural break may be linked to both a bias-update role and an MSS role only if the event records explicitly declare the shared source event.

The same source break must not be counted as two independent confirmations in confluence scoring, evidence counts or statistical analysis. C2's MSS requirement is a categorical gate, not an extra independent vote.

**Rationale:** Preserves semantic distinction without fabricating independence from identical market evidence.

**Alternatives:** Require a separate later break for MSS; treat every bias break automatically as MSS; merge both concepts into one event type.

**Consequence:** Model C2 can potentially use the same qualifying break if it meets both approved predicates, but lineage must disclose the shared source. Whether this is desired remains subject to strategy-owner approval.

### D9 — Structural Initialization

**Recommended:** A timeframe begins in UNKNOWN until it has sufficient valid history to establish the required confirmed swing context and evaluate a qualifying structural break under the approved D1-D4 rules.

After initialization:
- A controlling qualifying break may establish BULLISH or BEARISH.
- Adequately observable structure with no controlling directional conclusion may establish NEUTRAL.
- Insufficient, corrupt, or unavailable evidence remains UNKNOWN.

Do not seed direction from the first visible candle, an unconfirmed pivot, a CISD event, or H4 when H1 is the requested primary timeframe.

**Rationale:** Prevents arbitrary directional initialization and cleanly separates data sufficiency from market neutrality.

**Alternatives:** Initialize from first pair of swings; infer direction from last two highs/lows; seed from latest CISD.

**Consequence:** The warm-up period may be longer, but early bias output remains explainable and reproducible.

## 4. Required Approval Record

For each D1-D9, the final decision record must contain:
- Decision ID and exact approved wording.
- Selected option and rejected alternatives.
- Rationale and known limitations.
- Effective contract/version.
- Approver identity/role and approval timestamp.
- Required schema, invariant, reference-model and test changes.
- Migration/replay impact, if any.

A commit by the document author is not an approval record.

## 5. Recommended Implementation Sequence

1. Resolve Swing Confirmation D1-D4 first because HTF bias depends on confirmed swing identity and availability.
2. Review and approve HTF D1-D4 and D9 (selection, lifecycle, transition, conflict, initialization).
3. Approve D7 and D8 before Model C qualification implementation.
4. Research D5 freshness thresholds; keep the numeric policy disabled until evidence and approval exist.
5. Approve D6 correction propagation before claiming historical replay correctness.
6. Extend JSON Schema and semantic invariants only after the approved contract shape is stable.
7. Implement reference-model functions and deterministic tests.
8. Obtain local Windows execution evidence; do not infer test success from authored tests.

## 6. Status

All nine entries are recommendations only:
- Proposal document: CREATED when committed.
- Independent review: NOT_COMPLETED.
- Strategy-owner approval: NOT_APPROVED.
- Schema changes: NOT_STARTED.
- Reference-model implementation: NOT_STARTED.
- Test execution: NOT_EXECUTED.
