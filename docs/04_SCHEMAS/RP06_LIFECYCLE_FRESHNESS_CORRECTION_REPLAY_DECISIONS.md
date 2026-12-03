# RP-06 — Lifecycle, Freshness, Correction & Replay Decisions

- Decision Record ID: QF-CISD-RP06-LIFECYCLE-FRESHNESS-REPLAY-001
- Version: 1.0.0
- Package: RP-06 — Lifecycle, Freshness, Correction & Replay
- Status: DECIDED / SPECIFICATION INTEGRATION COMPLETE / IMPLEMENTATION PENDING
- Decision authority: Delegated technical and strategy-semantic authority under QF-CISD-GOV-TECH-AUTHORITY-001
- Prerequisites: RP-01 through RP-05
- Branch: assistant/direct-development
- Date: 2026-11-21

## 1. Executive decision

RP-06 establishes a single, append-only lifecycle and point-in-time eligibility model for market-structure evidence and its downstream consumers.

The baseline is:
1. Record lifecycle, freshness, and consumer eligibility are three distinct dimensions. They MUST NOT be collapsed into one status enum.
2. `STALE` does not mean historically false. `INVALIDATED` requires a verified causal invalidation. `SUPERSEDED` means replaced for a defined projection or lineage, not erased.
3. No universal numeric TTL is approved. Freshness is evaluated under a versioned policy scoped to source, symbol/instrument, timeframe, evidence class and consumer. Missing/unapproved thresholds produce UNKNOWN freshness and fail-closed eligibility.
4. Corrections are append-only and propagate only through explicit, actual dependency edges. Unaffected descendants remain valid.
5. As-known replay and corrected-dataset replay are distinct immutable lineages with separate manifests and identities.
6. Late data cannot retroactively alter a prior decision or make evidence available before its observed availability.
7. Consumer eligibility is an explicit decision record, not inferred from directional state or a chart/dashboard label.
8. Source outages and incomplete history synchronization suspend new dependent qualifications until reconciliation succeeds.
9. Repeated processing, correction propagation and replay are deterministic and idempotent.

RP-06 does not approve numerical freshness thresholds, alter strategy entry/risk rules, authorize live trading, or implement the reference model.

## 2. Evidence reviewed

- RP-01 immutable candle revisions, observed/simulated/unknown availability, correction provenance and no-backdating rules.
- RP-03 separation of directional authority from lifecycle/freshness and point-in-time HTF projection.
- RP-04 exact protected-level identity, initialization and protection completeness.
- RP-05 immutable BOS/MSS roles, purpose/epoch-scoped consumption and shared-source deduplication.
- Microsoft Azure Architecture Center, Event Sourcing pattern: immutable event history, compensating events and idempotent consumers.
- Apache Kafka design documentation: stable log ordering/offset semantics; used as a design reference, not as a claim that QUANTFORGE uses Kafka.
- MQL5 Reference: CopyRates may return partial data or -1 while history is downloaded/built; subsequent requests may return more data. MQL5 timeseries synchronization is asynchronous and must be handled through event-driven retries, not busy waiting.

## 3. Normative vocabulary and dimensions

### 3.1 Record lifecycle

Lifecycle describes the historical validity/replacement state of one immutable record:
- `CANDIDATE`
- `CONFIRMED`
- `REJECTED`
- `SUPERSEDED`
- `INVALIDATED`

`CONSUMED` is not a replacement for the source record's lifecycle state. Consumption is a separate append-only purpose/epoch-scoped fact governed by RP-02/RP-05. A confirmed Swing can remain historically CONFIRMED while one or more purpose-specific consumption records exist.

`EXPIRED` is not a universal record lifecycle state. A time/window cutoff is a consumer eligibility outcome under an explicit policy; the historical evidence record remains intact. An object-specific future policy may define an expiry event, but it cannot imply that the historical observation was false.

### 3.2 Freshness assessment

Freshness is a time-relative assessment made at a declared evaluation cutoff:
- `FRESH`: all required freshness inputs are known and pass the applicable approved policy.
- `STALE`: the evidence or dependency set exceeds an approved freshness condition or source-health condition.
- `UNKNOWN`: required timestamps, source-health facts, policy, or threshold are missing, ambiguous, or unapproved.
- `NOT_APPLICABLE`: the consumer explicitly declares that freshness is not a predicate for this evidence class; this must be permitted by its contract.

Freshness is not a mutation of the source record. The same immutable evidence may be FRESH at one cutoff and STALE at a later cutoff, under the same policy version.

### 3.3 Consumer eligibility

A consumer evaluation is separate and explicit:
- `ELIGIBLE`
- `INELIGIBLE`
- `PENDING`

It records consumer/model identity, exact evidence/snapshot IDs, evaluation cutoff, freshness assessments, policy versions, and stable reason codes. No consumer may infer ELIGIBLE merely because a directional snapshot says BULLISH or BEARISH.

## 4. RP06-D1 — Lifecycle, freshness and eligibility separation

**DECIDED.**

The three dimensions in Section 3 are independent and typed. Directional states remain RP-03's `UNKNOWN`, `NEUTRAL`, `BULLISH`, `BEARISH`, `CONFLICTED`; lifecycle/freshness/eligibility labels must never be inserted into that enum.

Examples:
- A historically CONFIRMED Swing may be FRESH and ELIGIBLE for one consumer, but STALE and INELIGIBLE for another.
- A SUPERSEDED snapshot can remain a valid historical input for replay at its original cutoff.
- An INVALIDATED record is not eligible under the corrected lineage, but its as-known historical record is retained.
- UNKNOWN freshness cannot be silently treated as FRESH.

Rejected: one overloaded status enum; treating STALE as INVALIDATED; treating SUPERSEDED as deletion; treating consumption as lifecycle replacement.

## 5. RP06-D2 — Freshness policy and thresholds

**DECIDED.**

Freshness MUST be computed by a versioned `freshness_policy` scoped at minimum by:
- source/feed identity and source-health semantics;
- canonical instrument and applicable market/session calendar;
- timeframe;
- evidence/record class;
- consumer/model and intended use;
- evaluation cutoff and required dependency set.

A policy may evaluate source silence/heartbeat, expected update cadence, maximum evidence age, dependency freshness and synchronization status. The exact applicable fields depend on the source and consumer contract.

No global TTL or arbitrary fixed bar-count is approved. No numeric threshold is asserted without documented source characteristics and empirical/operational validation. Until an approved policy supplies all required thresholds:
- freshness = `UNKNOWN`;
- consumer eligibility = `INELIGIBLE` or `PENDING` according to whether required inputs may still arrive;
- no new trade qualification may proceed on the assumption that the data are fresh.

A later freshness assessment does not rewrite earlier assessments. A change to freshness policy creates a new policy version and new assessments.

Rejected: one fixed age threshold across all instruments/timeframes; deriving freshness from pivot age alone; using a current terminal connection flag as proof that every historical dependency is synchronized.

## 6. RP06-D3 — Correction provenance and dependency-scoped invalidation

**DECIDED.**

A correction is a new immutable source revision plus a correction/invalidation cause record. It never overwrites the original candle or any previously emitted event.

Dependency graph edges MUST be explicit, directed and acyclic. The minimum semantic chain is:

`CandleRevision -> Swing -> StructuralBreakEvent -> BOS/MSS role -> StructuralTransitionSnapshot -> HTFBiasSnapshot -> ConsumerQualification`

Actual dependencies may skip or branch; the chain above is illustrative, not a requirement that every event depend on every preceding type.

On a trusted correction:
1. Identify the exact old and new source revision IDs, hashes, provider/source provenance, reason and actual received/availability time.
2. Find direct dependents by exact dependency edges, not by broad time-range heuristics.
3. Compute the transitive descendant closure deterministically.
4. Append invalidation/re-evaluation lifecycle events for descendants whose predicate inputs actually changed.
5. Preserve original event payloads and original as-known decisions.
6. Recompute affected outputs only in a distinct corrected dataset/replay lineage.
7. Leave unaffected descendants unchanged and eligible subject to their own freshness policy.
8. If lineage is missing, cyclic, ambiguous or incomplete, quarantine the affected projection boundary and fail closed for new consumers; do not invalidate the entire stream without evidence and do not assume missing descendants are unaffected.

A correction does not automatically invalidate a record merely because it is later in time. It must be an actual descendant of the changed input or fail a documented integrity invariant because of that input.

For RP-05 consumption, correction does not delete consumption history. A corrected replay derives a new consumption ledger in its own lineage. The as-known consumption remains immutable.

Rejected: mutate-in-place correction; invalidate every event after the corrected candle; invalidate all same-timeframe records without dependency proof; reuse old consumption state across corrected replay.

## 7. RP06-D4 — Supersession and invalidation semantics

**DECIDED.**

`SUPERSEDED`:
- requires an explicit successor or replacement relation, when a successor exists;
- records the reason, scope, policy/dataset lineage and effective availability;
- means the older record is no longer the current selected projection for that scope;
- does not imply the older record was false or unusable at its historical cutoff.

`INVALIDATED`:
- requires a verified correction or approved integrity cause;
- references the exact cause event and affected dependency path;
- applies to corrected/current lineage from the correction's actual availability onward;
- does not erase or retroactively rewrite the original as-known record.

A later opposing break, BOS, MSS, new Swing, or new HTF snapshot is not by itself a correction and MUST NOT invalidate its predecessor. Normal successor state updates may supersede a current projection while preserving the old snapshot as historically valid.

## 8. RP06-D5 — Replay modes and manifests

**DECIDED.**

At minimum, replay modes are:
- `AS_KNOWN_AT_TIME`: reproduce what the system could know at each historical decision cutoff, using only source revisions whose actual/declared availability is no later than that cutoff.
- `CORRECTED_DATASET`: evaluate a separately versioned dataset containing explicitly selected corrected revisions, with correction availability and dataset identity recorded.

Each replay run MUST have an immutable manifest containing:
- replay ID and mode;
- canonical symbol/timeframe scope;
- provider/feed and source revision IDs;
- dataset manifest and content hash;
- availability basis (`OBSERVED_RECEIPT`, `SIMULATED_BAR_CLOSE`, or `UNKNOWN`);
- per-evaluation cutoff semantics;
- calendar/timezone version;
- contract, schema and policy versions;
- deterministic ordering/tie policy;
- code/reference-model version;
- parent replay ID for corrected/derived runs, where applicable.

A bulk historical download with unknown historical receipt times cannot be relabelled AS_KNOWN_AT_TIME. SIMULATED_BAR_CLOSE remains an explicit research assumption, not observed receipt proof. UNKNOWN availability cannot qualify point-in-time decisions.

Identical manifests, versions and deterministic inputs MUST produce the same ordered semantic outputs and stable identities. A corrected replay never overwrites the original replay.

## 9. RP06-D6 — Late data and historical decision immutability

**DECIDED.**

Late-arriving data may affect only evaluations whose actual availability cutoff is at or after its availability. It may create a new snapshot, qualification, correction or replay output; it cannot alter a prior decision record.

A late event whose market event time precedes an earlier decision cutoff but whose availability time follows that cutoff is excluded from that earlier decision.

The system MUST preserve:
- original as-known snapshot/qualification;
- late evidence receipt and availability times;
- any subsequent reevaluation identity;
- links between old and new outputs and the reason for divergence.

A later correction can mark the old derived record INVALIDATED in the corrected lineage, but cannot change what the original system knew or the decision it actually recorded. Operational handling of an already-open position is outside RP-06 and requires a separate risk/position-management policy.

## 10. RP06-D7 — Consumer eligibility for Models A, B, C1 and C2

**DECIDED.**

Universal gates for every model:
- all consumed evidence must be immutable, identity-resolvable and from compatible symbol/timeframe/source/replay lineage;
- every dependency must have been available by the qualification cutoff;
- required source integrity and calendar checks must pass;
- no required dependency may be INVALIDATED in the active dataset lineage;
- no required dependency may have UNKNOWN/STALE freshness when its consumer policy requires freshness;
- no unresolved dependency/ordering conflict may be bypassed;
- qualification must retain exact evidence IDs, policy versions, cutoff and reason codes.

Model-specific application:
- Model A and Model B do not acquire a new H1/H4 directional gate from RP-06. Their existing strategy predicates remain authoritative. They still require their own source/evidence freshness and eligibility policies.
- Model C1 requires an ELIGIBLE H1 structural-bias projection from the exact canonical H1 StructuralTransitionSnapshot under RP-03. H4 remains secondary context and cannot substitute for H1.
- Model C2 has all C1 requirements plus an ELIGIBLE accepted, direction-matched H1 MSS role linked to the exact accepted H1 transition/snapshot used by its bias gate.
- A pending MSS candidate cannot qualify C2.
- A stale/unknown/invalidated required H1 dependency blocks C1 and C2. A stale/unknown/invalidated required MSS dependency blocks C2 but does not, by itself, impose a new MSS requirement on C1.
- H4 freshness affects only whether H4 context may be displayed/used under an explicitly declared context policy; H4 cannot veto or replace H1 by default.

RP-06 does not invent numeric age limits for CISD, Sweep, Displacement, FVG, MSS or HTF bias. Each consumer's threshold remains DEFERRED until supported by evidence and validated policy. In the interim, a required but unassessable freshness condition fails closed.

## 11. RP06-D8 — Source outage, synchronization and recovery

**DECIDED.**

A source outage, incomplete history response, unsynchronized series, data gap or unverified provider correction moves the affected source scope into a non-eligible operational condition. It does not create synthetic market evidence and does not mean the market was inactive.

For MT5 adapters:
- `CopyRates` return count must be checked against the requested count and expected calendar sequence;
- `-1`, partial count, not-ready history, or unsynchronized series is DATA_UNAVAILABLE/PENDING, not an empty series;
- no busy-wait loop may block event processing while history downloads;
- retry is event-driven and bounded by the host's normal scheduling;
- a successful later request must still pass revision, continuity, closed-bar and availability admission rules.

Recovery sequence:
1. detect and record outage/gap/synchronization failure;
2. suspend new qualifications that depend on the affected scope;
3. reacquire and reconcile source history/revisions against the calendar and known lineage;
4. quarantine conflicting or untrusted revisions;
5. append new evidence/repair records with actual receipt/availability;
6. recompute only eligible affected descendants in a new evaluation lineage;
7. restore consumer eligibility only after required dependencies are complete, synchronized and freshness-assessable.

Previously recorded decisions remain unchanged. A source reconnect alone is not proof that all required history is repaired.

## 12. RP06-D9 — Determinism, idempotency and dependency graph integrity

**DECIDED.**

- Dependency edges are immutable facts or versioned relationship records; no silent rewiring.
- The graph MUST be acyclic. Cycle detection failure quarantines the affected evaluation.
- Each derived event identity is deterministic from canonical source IDs/revisions, exact dependency set, semantic role, cutoff, replay lineage, contract and policy versions.
- Duplicate delivery/retry of the same correction or source event is idempotent.
- Reprocessing a correction cannot duplicate invalidation, consumption, MSS/BOS role or replay outputs.
- Event ordering uses RP-03/RP-05 market-sequence rules, while availability remains an independent eligibility cutoff.
- No processing order, database insertion order, wall-clock retry time or generated random identifier may change semantic outcomes.
- If maximal ordering/identity remains ambiguous, fail closed with a stable reason code.

## 13. Required reason-code families

The following semantic families are mandatory; final enum spelling and schema placement are deferred to RP-07:
- `FRESHNESS_UNKNOWN`
- `FRESHNESS_POLICY_MISSING`
- `FRESHNESS_THRESHOLD_UNAPPROVED`
- `EVIDENCE_STALE`
- `DEPENDENCY_INVALIDATED`
- `DEPENDENCY_SUPERSEDED_FOR_SCOPE`
- `SOURCE_UNAVAILABLE`
- `HISTORY_PARTIAL`
- `HISTORY_UNSYNCHRONIZED`
- `SOURCE_REVISION_CONFLICT`
- `CORRECTION_UNTRUSTED`
- `DEPENDENCY_LINEAGE_INCOMPLETE`
- `DEPENDENCY_CYCLE_DETECTED`
- `EVIDENCE_NOT_AVAILABLE_AT_CUTOFF`
- `REPLAY_MANIFEST_MISMATCH`
- `CONSUMER_POLICY_NOT_APPROVED`

Reason codes are explanatory machine-readable facts; they do not replace the typed lifecycle/freshness/eligibility dimensions.

## 14. Required deterministic test families

- lifecycle/freshness/eligibility cross-product and forbidden state conflation;
- STALE does not imply INVALIDATED;
- SUPERSEDED preserves historical usability at earlier cutoff;
- invalidation requires an exact cause and dependency edge;
- correction invalidates direct and transitive descendants only;
- unaffected sibling branches remain unchanged;
- incomplete lineage/cycle quarantines affected projection;
- duplicate correction and retry are idempotent;
- late availability cannot qualify an earlier cutoff;
- AS_KNOWN_AT_TIME excludes late/corrected revisions unavailable at cutoff;
- CORRECTED_DATASET has distinct replay and consumption lineage;
- identical manifest replay is deterministic;
- freshness threshold absent/unapproved -> UNKNOWN and fail-closed;
- Model A/B do not inherit H1/H4 gate;
- C1 requires eligible H1; H4 cannot substitute;
- C2 additionally requires exact accepted H1 MSS;
- stale/unknown H1 blocks C1/C2; stale/unknown MSS blocks C2;
- MT5 CopyRates partial/-1/not-ready/synchronization failure does not become empty market;
- reconnect alone does not restore eligibility;
- repaired data receives actual availability and never backdates.

## 15. Explicitly deferred

- Numeric freshness thresholds for each source/instrument/timeframe/consumer.
- Provider-specific correction trust ranking and authoritative conflict arbitration.
- Retention duration, archival and compaction policy.
- Final event envelope fields, enum serialization and JSON Schema.
- Exact persistence technology and graph storage implementation.
- Numeric source heartbeat/latency service-level objectives.
- Empirical validation of any freshness threshold or strategy performance effect.

These are not blockers to the semantic baseline; they are blockers to production eligibility wherever the missing policy is required.

## 16. Acceptance and status

- RP-06 decisions D1-D9: DECIDED.
- Decision record: SPECIFIED.
- Lifecycle contract integration: SPECIFIED.
- Structural Transition/Break/HTF contract integration: SPECIFIED.
- Reference-model implementation: NOT_IMPLEMENTED.
- RP-06 deterministic tests: NOT_CREATED.
- JSON Schema/invariant changes: DEFERRED TO RP-07.
- Local Windows execution: NOT_EXECUTED.
- Independent review: NOT_COMPLETED.
- Empirical freshness validation: NOT_PERFORMED.
- Live authorization: NOT_GRANTED.

