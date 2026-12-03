# Swing Confirmation — Decision Proposals

- Proposal Set ID: QF-CISD-SWING-DECISIONS-001
- Version: 1.0.0
- Status: RESOLVED / SUPERSEDED BY RP-01 DECISION RECORD
- Parent contract: QF-CISD-SWING-001 v0.1.0
- Branch: assistant/direct-development

## 1. Purpose and Governance

This document converts the four blocking decisions in `SWING_CONFIRMATION_CONTRACT.md` into explicit candidate resolutions. It is intended to make the trade-offs reviewable and the eventual implementation deterministic.

These are recommendations only. A commit, self-review, or recommendation does not constitute strategy-owner approval. The parent contract remains PROPOSED / NOT_APPROVED until each decision is explicitly approved and recorded.

The recommendations prioritize:
- no lookahead and no synthetic market data;
- deterministic replay;
- preservation of all valid structural information;
- append-only audit history;
- correct distinction between market event time and system knowledge/availability time.

## 2. Decision Summary

| ID | Topic | Recommended baseline | Approval state |
|---|---|---|---|
| D1 | Equal-extreme tie handling | Strict rejection for the affected pivot type if any other candle in the seven-bar window shares that extreme | PROPOSED |
| D2 | Dual-pivot outside candle | Emit two distinct pivot records if the candle independently satisfies both strict predicates | PROPOSED |
| D3 | Data-gap recovery | Do not evaluate incomplete windows; after repair, reevaluate only complete original source windows and set availability to actual repair/data-arrival time | PROPOSED |
| D4 | Historical candle correction | Append source revision and dependent invalidation/supersession records; preserve original knowledge-time history and replay corrected dataset as a distinct version | PROPOSED |

## 3. D1 — Strict Tie Handling

### Recommended decision

For a candidate candle at index i, evaluate SwingHigh and SwingLow independently over the seven-candle window (i-3 through i+3).

- SwingHigh qualifies only if High[i] is strictly greater than the High of every other candle in the window.
- SwingLow qualifies only if Low[i] is strictly less than the Low of every other candle in the window.
- If any other candle has an equal High, reject the candidate as a SwingHigh.
- If any other candle has an equal Low, reject the candidate as a SwingLow.
- Equality is evaluated after normalization to the instrument's tick-size domain, not by unstable raw floating-point equality.

### Rationale

A plateau does not identify a unique pivot candle. Strict comparison avoids arbitrary first/last selection and keeps pivot identity stable under deterministic replay.

### Alternatives considered

1. First occurrence wins: introduces directional/time-order bias.
2. Last occurrence wins: similarly arbitrary and may shift pivot identity.
3. Collapse a plateau into one composite pivot: requires a new multi-candle pivot identity, price and pivot-time convention.
4. Allow ties and emit multiple pivots: creates duplicate liquidity/structure levels and complicates break selection.

### Consequences and limitations

- Flat-topped or flat-bottomed formations may produce no pivot of the tied type.
- Swing density may be lower than non-strict algorithms.
- Equal High/Low clustering remains a separate feature and must not be conflated with swing confirmation.
- This rule does not decide whether near-equal prices within a tolerance count as equal; tick normalization gives exact instrument-price equality only. Any broader tolerance requires a separate approved parameter.

## 4. D2 — Dual-Pivot Outside Candle

### Recommended decision

Evaluate the two predicates independently. If one candle is simultaneously:
- the unique strict maximum High in the seven-candle window; and
- the unique strict minimum Low in the same window,

emit two distinct records:
- one `SWING_HIGH`;
- one `SWING_LOW`.

Both records reference the same pivot candle and source window but have distinct pivot types and distinct deterministic IDs. Their identity must include pivot type so the records cannot collide.

### Rationale

The candle contains two valid and independently testable extremes. Rejecting both would discard valid information. Emitting two records preserves the observed range without inventing an intrabar sequence.

### Alternatives considered

1. Reject both: simple but discards both valid extremes.
2. Prefer high or low based on candle direction/body: introduces an unsupported directional heuristic.
3. Infer which extreme occurred first from OHLC: invalid because OHLC does not encode intrabar order.
4. Use tick data to sequence extremes: can be a future enhanced evidence mode, but must not change the baseline bar-based pivot geometry silently.

### Consequences and limitations

- The two pivot records are not evidence that the High occurred before the Low or vice versa.
- Downstream structure logic must not infer break ordering or causal sequence from the shared candle.
- HTF structural conflict handling must treat same-candle dual extremes conservatively if they create an unresolved two-sided break.
- Both records retain the same source-window hash and pivot candle ID.

## 5. D3 — Data-Gap Recovery

### Recommended decision

A seven-bar window containing a missing, duplicated, out-of-order, unclosed, or calendar-discontinuous candle is ineligible. No confirmed pivot is emitted from that window.

After a data gap is repaired:
1. Reconstruct the exact expected source sequence using the versioned timeframe calendar.
2. Validate all seven actual source candles and their identities.
3. Reevaluate the original candidate only if the complete seven-bar window is now available and passes all input-integrity checks.
4. Set pivot availability_time to no earlier than the latest actual source-data availability time, including the repaired candle's arrival/repair time.
5. Do not backdate the pivot's availability to the third right-side candle close if the source data was not actually available then.
6. Do not insert synthetic candles or interpolate OHLC values to complete the window.
7. Preserve the earlier rejected/incomplete evaluation and append a new evaluation result; do not mutate prior audit records.

### Rationale

This supports recovery from transient feed/history gaps without allowing missing data to become fabricated market evidence. It also preserves what the system could actually know at each point in time.

### Alternatives considered

1. Permanently abandon every candidate touching a gap: safest but unnecessarily loses recoverable data.
2. Fill gaps with synthetic candles: prohibited because synthetic prices can manufacture or erase pivots.
3. Use the next available candle as a substitute: breaks timeframe geometry.
4. Reevaluate and backdate to nominal confirmation close: introduces lookahead into historical replay.

### Consequences and limitations

- A repaired historical dataset may produce a pivot later than its nominal market confirmation time.
- Live decisions made before the repair remain unchanged.
- A corrected/repaired dataset replay must be identifiable by dataset/source version.
- The timeframe calendar must define expected bar continuity, including sessions and market closures; a legitimate closure is not a data gap.

## 6. D4 — Historical Broker Candle Corrections

### Recommended decision

Treat every verified historical candle correction as a new source revision with explicit provenance. Do not overwrite the original candle snapshot or any event derived from it.

The correction workflow must:
1. Retain original candle ID/revision, original OHLC, original source hash, original availability time and source metadata.
2. Append a correction record identifying the superseded revision, corrected values, correction source, correction receipt/availability time and reason/provenance.
3. Identify every swing whose seven-candle source window includes the corrected candle.
4. Append invalidation/supersession records for affected swing evidence and all dependent structural events/snapshots that are no longer valid under the corrected dataset.
5. Recompute affected windows and downstream evidence using a distinct corrected dataset version.
6. Preserve original point-in-time replay: before the correction became available, the system must still reproduce the original decision using the originally available candle revision.
7. Never rewrite an already emitted ModelQualification or trade decision. If a new corrected-data research evaluation is required, create a new evaluation with a distinct dataset version and lineage.
8. If correction provenance is incomplete or untrusted, quarantine the correction and do not silently apply it.

### Rationale

This preserves both operational truth (what the system knew at the time) and corrected historical truth (what the source later reported). These are different replay questions and must remain distinguishable.

### Alternatives considered

1. Mutate historical candle rows in place: destroys point-in-time reproducibility.
2. Ignore all corrections: preserves original decisions but leaves corrected research data inaccurate.
3. Apply corrections retroactively to live-decision replay: creates lookahead and invalidates historical decision audit.
4. Invalidate only the directly affected swing: insufficient because downstream structure and qualifications may depend on it.

### Consequences and limitations

- Requires revision-aware candle identity and dependency lineage.
- Requires deterministic downstream invalidation/recomputation.
- Requires separate replay modes or dataset selectors for as-known-at-the-time versus latest-corrected-history.
- The exact broker/source trust policy and correction retention period remain separate operational governance decisions.

## 7. Required Test and Evidence Matrix

After the four decisions are approved, add deterministic tests for:

### D1
- Unique strict high and low.
- Equal High in each of the six surrounding positions rejects only the SwingHigh candidate.
- Equal Low in each of the six surrounding positions rejects only the SwingLow candidate.
- Tick-normalized equality is deterministic.
- Near-equal but distinct tick values are not treated as equal unless a separate tolerance policy is approved.

### D2
- Outside candle satisfying both strict predicates emits exactly two records.
- Both records share pivot candle and source-window identity.
- Pivot IDs differ by pivot type.
- Downstream consumers cannot infer intrabar order from the two records.
- A candle satisfying only one predicate emits only that pivot type.

### D3
- Missing each possible position in the seven-bar window prevents confirmation.
- Legitimate session closure is not misclassified as a missing bar under the calendar.
- Repair with complete valid data permits a new evaluation.
- Availability is no earlier than repaired source availability.
- No synthetic candle is accepted.
- Prior rejected evaluation remains immutable.
- Repeated replay of the same repaired dataset yields the same pivot identity.

### D4
- Corrected High invalidates dependent SwingHigh evidence.
- Corrected Low invalidates dependent SwingLow evidence.
- A correction outside a pivot's seven-bar window does not invalidate that pivot.
- Dependent structural events and snapshots are identified through lineage.
- Original as-known replay reproduces the original event.
- Corrected dataset replay produces a distinct versioned result.
- Correction availability cannot be backdated.
- Untrusted or incomplete correction provenance is quarantined.
- Prior ModelQualification and trade-decision records remain immutable.

## 8. Required Approval Record

For each D1-D4, record:
- Decision ID and exact approved wording.
- Selected option and rejected alternatives.
- Rationale and limitations.
- Effective contract version.
- Approver role and approval timestamp.
- Required schema/invariant/reference-model/test changes.
- Replay and migration impact.

No decision is approved merely because it appears in this proposal.

## 9. Recommended Implementation Order

1. Approve D1 and D2; they define the pivot predicate and output cardinality.
2. Approve D3; it defines when incomplete historical windows may be reconsidered.
3. Approve D4; it defines revision-aware history and downstream invalidation.
4. Update the parent Swing contract and schema only after approval.
5. Implement the pure reference-model pivot detector.
6. Add boundary, gap-recovery, correction-lineage and no-lookahead tests.
7. Obtain local Windows execution evidence before marking tests PASS.
8. Only after Swing behavior is stable, implement HTF structural bias dependent on confirmed swings.

## 10. Status

- Proposal document: CREATED when committed.
- Independent review: NOT_COMPLETED.
- Strategy-owner approval: NOT_APPROVED.
- Parent contract update: NOT_STARTED.
- Schema changes: NOT_STARTED.
- Reference-model implementation: NOT_STARTED.
- Test execution: NOT_EXECUTED.


## 11. Resolution Notice — RP-01

This proposal set is retained as historical decision rationale. Its recommendation-only and strategy-owner-approval wording is superseded by:

- `docs/04_SCHEMAS/SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md`
- `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md` v0.2.0

Resolution:
- D1 strict unique extrema with tick-valid canonical decimal comparison: DECIDED.
- D2 independent dual-pivot emission with distinct identities and no inferred intrabar order: DECIDED.
- D3 calendar-aware gap rejection and append-only reevaluation after verified repair: DECIDED.
- D4 immutable source revisions, correction lineage, dependency-closure invalidation and separate as-known/corrected replay: DECIDED.
- D5 observed/simulated/unknown availability basis and temporal provenance: DECIDED in RP-01.

The selected decisions are normative technical baselines under the delegated authority policy. They are not yet schema-implemented, reference-model-implemented, locally tested, independently reviewed or empirically validated.
