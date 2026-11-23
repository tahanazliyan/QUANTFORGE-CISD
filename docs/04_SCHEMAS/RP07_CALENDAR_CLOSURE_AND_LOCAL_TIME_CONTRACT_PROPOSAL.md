# RP-07 Calendar Closure & Local-Time Contract Proposal

- Document ID: QF-RP07-CALENDAR-CLOSURE-PROPOSAL-001
- Version: 0.1.0
- Status: PROPOSED / NON-NORMATIVE
- Active branch: `assistant/direct-development`
- Initial design checkpoint: Stage 2 / Step 2.1 — Existing Calendar closure path semantics
- Scope: design and source-contract analysis only; no schema or implementation authority

## 1. Purpose and governing constraints

This proposal formalizes the relationships among the existing Calendar scheduled-closure provenance pointer, Calendar-level exceptional-evidence collection and Coverage Ledger interval-specific exceptional-evidence pointer. It is deliberately separate from the Authority Evidence proposal: the latter governs issuer identity, trust, role, delegation, integrity and point-in-time authority claims; this document governs how a closure claim is represented, scoped, linked and consumed.

The proposal does not select an evidence target family, typed-reference grammar, hash recipe, canonicalization, signature suite, trust anchor, resolver or normative disposition. All candidate behavior remains non-normative until the later contract-freeze gate.

Permanent invariants:
- The three current paths are not interchangeable.
- A reference string alone does not prove authority, integrity, interval, timezone, Calendar/feed applicability or point-in-time availability.
- Scheduled closure and evidenced exceptional closure are different claims.
- An unresolved non-trading interval is not a verified closure.
- Missing source data is never a closure.
- Calendar publisher authority, exceptional-event issuer authority, source/feed authority and timezone-data publisher authority are distinct.

## 2. Existing contract inventory

### 2.1 Scheduled closure entry

Schema path: `CalendarArtifactBody.scheduled_closures[]` → `CalendarClosure`.

Existing fields:
- `closure_id`: required opaque `Identifier`;
- `local_start`, `local_end`: required opaque `Identifier` values;
- `reason_code`: required opaque `Identifier`;
- `provenance_ref`: required opaque `Identifier`.

Structural meaning: a provenance pointer is attached to each scheduled closure record within a specific Calendar artifact. The current schema does not define the target family, immutable target identity, hash, authority, local-time grammar or exact UTC projection.

Claim granularity: one scheduled closure entry, not the Calendar artifact as a whole and not a Coverage Ledger exceptional interval.

### 2.2 Calendar-level exceptional evidence collection

Schema path: `CalendarArtifactBody.exceptional_closure_evidence_refs[]`.

Existing structure: optional array of opaque `Identifier` values at the Calendar-body level.

Structural meaning: the Calendar artifact may enumerate exceptional-closure evidence references. The schema does not encode a closure ID, interval, event type, target family, target version/hash or per-entry scope in this array.

Claim granularity: a Calendar-level collection/association. Membership alone does not identify or prove an exact Coverage Ledger interval.

### 2.3 Coverage Ledger interval evidence

Schema path: `CoverageLedger.non_trading_intervals[]` → `NonTradingInterval`.

Existing fields include:
- `interval_id`;
- canonical UTC `interval_start` and `interval_end`;
- `disposition`;
- optional `closure_evidence_ref`;
- optional `reason_code`.

Existing conditional rules:
- `closure_evidence_ref` is required for `EVIDENCED_EXCEPTIONAL_CLOSURE`;
- it is prohibited for `SCHEDULED_CLOSURE`;
- `UNRESOLVED_NON_TRADING_INTERVAL` is a distinct disposition and must not be treated as closure proof.

Claim granularity: one exact non-trading interval record, with UTC bounds and a declared disposition. The identifier alone does not prove that the referenced evidence covers those exact bounds or the applicable scope.

## 3. Contract ownership and producer/consumer responsibilities

### 3.1 Phase 5A-2a — Calendar Registry Artifact

The Calendar artifact defines Calendar identity/version, family, market/venue/feed applicability, instrument or instrument-class applicability, supported timeframe/bar schedule, effective interval, market-schedule provenance, timezone and DST requirements, and scheduled/exceptional schedule semantics.

Calendar producer responsibilities:
- publish an immutable, versioned Calendar artifact;
- maintain per-entry scheduled-closure provenance;
- publish exceptional-evidence references as Calendar-level associations when applicable;
- preserve corrections as new versions/notices rather than silently rewriting historical artifacts;
- distinguish the market-schedule publisher from timezone-data publishers.

### 3.2 Phase 5A-2b — Dataset Manifest and Coverage Ledger

The Coverage Ledger accounts for expected slots, non-trading intervals, source-data status and coverage outcomes for an exact scope.

Ledger producer responsibilities:
- bind every non-trading interval to exact UTC bounds and disposition;
- require the interval-specific evidence pointer for evidenced exceptional closure;
- prohibit exceptional evidence on a scheduled-closure disposition;
- preserve unresolved intervals as unresolved;
- never use missing/unavailable source data to manufacture closure coverage.

Consumer responsibilities:
- resolve the exact Calendar artifact and Ledger scope;
- compare effective Calendar applicability with the Ledger's market/feed/instrument/timeframe scope;
- evaluate closure evidence separately from source finality, synchronization and data completeness;
- preserve interval-local findings and avoid global failure propagation.

### 3.3 Phase 5A-2c — Source Admission and Finality

Market-bar closure, provider finality, acquisition receipt/availability and history readiness are separate facts. A zero-bar response, partial retrieval, adapter success or synchronization flag cannot independently prove a scheduled or exceptional closure. Source/feed authority is not Calendar publisher authority.

## 4. Three distinct claim subjects

| Path | Subject | Authority distinction |
|---|---|---|
| Scheduled closure `provenance_ref` | Exact closure entry inside exact Calendar artifact version/hash | Calendar schedule publisher/issuer for the declared schedule entry |
| Calendar exceptional evidence list | Exact Calendar artifact's exceptional-evidence collection and its referenced exceptional event(s) | Issuer authority for the declared exceptional event; Calendar publisher's act of listing is a separate claim |
| Ledger `closure_evidence_ref` | Exact exceptional interval, exact UTC bounds, disposition and applicable scope | Evidence issuer must be authorized for the exact exceptional-closure claim and interval |

The same physical evidence record may eventually be referenced from more than one path only if a frozen contract explicitly defines its subject, scope and cross-link semantics. Equal strings or equal IDs do not imply equal claim subjects.

## 5. Proposed exact-linkage requirements

A future exceptional-closure evidence claim should be capable of binding, at minimum, to:

1. Calendar artifact family, ID, version, schema version and content hash;
2. closure/event ID and event type;
3. exact effective interval and boundary convention;
4. timezone identity and the pinned timezone-rule context used to derive the interval;
5. market, venue, feed, instrument/instrument-class and timeframe applicability as required by the declared Calendar/Ledger scope;
6. evidence issuer identity, authority role, delegation and verification result;
7. evidence immutable identity, integrity/hash and lineage;
8. publication, issuance, effective, receipt, acquisition, availability and knowledge times as applicable;
9. evaluation cutoff and the exact point-in-time view;
10. the exact Coverage Ledger identity/version/hash and interval identity when the claim is used to explain a Ledger interval.

The final field grammar, mandatory/optional dimensions and projection boundaries remain OPEN. This list is a semantic requirement inventory, not a schema proposal.

## 6. Cross-path reconciliation cases

### 6.1 Calendar list entry without a Ledger interval binding

Candidate interpretation: an unbound Calendar-level exceptional-evidence association. It may be retained for audit and future reconciliation, but it cannot explain a specific Ledger interval or contribute exceptional-closure coverage by itself.

### 6.2 Ledger exceptional interval reference absent from Calendar list

Candidate interpretation: an unindexed/cross-artifact linkage discrepancy. Do not infer that list membership is optional or mandatory until the reconciliation contract is frozen. The exact affected interval remains unresolved/blocked pending reconciliation; do not silently accept the pointer or invent a list entry.

### 6.3 Matching reference but mismatched subject or scope

A matching opaque identifier is insufficient if Calendar version, closure ID/type, interval, timezone, feed/venue/instrument scope, issuer authority or cutoff does not match. The affected claim fails closed.

### 6.4 Calendar/Ledger conflict

Examples:
- Calendar says the interval is scheduled/tradable while Ledger says exceptional closure;
- Ledger labels an interval `SCHEDULED_CLOSURE` but carries exceptional evidence;
- Calendar closure interval and Ledger UTC interval differ;
- one artifact is corrected/cancelled while the other still points to the superseded notice.

Candidate handling: preserve both source records, emit a conflict finding, block only the dependent interval/scope and require a new point-in-time reconciliation. Do not rewrite either source record to make the pair appear consistent.

### 6.5 Missing, unavailable, ambiguous or contradictory evidence

These conditions are distinct and must not collapse into a single Boolean:
- absent reference;
- referenced target unavailable;
- ambiguous target identity;
- integrity mismatch;
- signature/authentication unavailable or invalid;
- issuer unauthorized or scope mismatch;
- evidence after cutoff;
- interval/timezone mismatch;
- contradictory or revoked notice.

Candidate findings/dispositions and precedence remain for later steps and Stage 3 review.

## 7. No double counting and no closure by data gap

One evidence record must not be counted multiple times as independent proof. Reuse across multiple Ledger intervals is valid only if the evidence's immutable scope explicitly covers all intervals and a future contract defines exact partitioning, overlap and attribution rules.

The following are not closure evidence:
- missing candles or empty retrieval;
- source outage, timeout or partial response;
- unsynchronized history;
- unknown provider finality;
- unavailable Calendar or timezone data;
- a generic reason code without an exact evidence subject.

Coverage completeness must not be manufactured by relabeling a source-data gap as scheduled or exceptional closure.

## 8. Lifecycle and point-in-time lineage

Scheduled closures are part of a versioned Calendar artifact. Calendar corrections, effective-range changes and cancellations create new immutable Calendar versions or governed notices. The previous version remains available for historical evaluation.

Exceptional notices, amendments, withdrawals and revocations are append-only evidence events. A new notice or later evidence creates a new assessment; it must not backdate publication/availability or rewrite the result that was knowable at an earlier cutoff.

The exact lifecycle state machine, correction precedence and revocation semantics are deferred to a later Stage 2 step and the Authority Evidence trust decisions.

## 9. Audit trace requirements

An assessment using closure evidence should retain:
- exact Calendar artifact and Coverage Ledger identities, versions and hashes;
- exact reference path and raw reference value for each of the three paths;
- closure/event ID and type;
- exact local and UTC interval representations once the local-time contract is frozen;
- timezone ID, tzdb release/artifact identity and resolver version;
- market/venue/feed/instrument/timeframe scope;
- evidence target identity/hash and lineage;
- issuer/authority verification axes and result;
- publication/effective/receipt/availability/known times and cutoff;
- conflict, duplicate, overlap and cross-link findings;
- evaluator/resolver version, deterministic reason codes and consumer disposition.

No audit record may claim a verification axis was successful if it was not evaluated or its evidence was unavailable.

## 10. Stage 3 golden-vector proposal families

- positive scheduled closure with exact Calendar version and per-entry provenance;
- positive exceptional closure with exact Calendar/list/Ledger interval linkage;
- Calendar-list-only orphan;
- Ledger-only exceptional pointer absent from Calendar list;
- same pointer but wrong Calendar version/hash;
- wrong closure ID, event type, interval or boundary;
- wrong timezone, venue, market, feed, instrument or timeframe;
- evidence unavailable, ambiguous, late, revoked or issued by unauthorized authority;
- Calendar/Ledger schedule conflict;
- duplicate reference, reused evidence and overlapping interval attribution;
- forbidden evidence pointer on scheduled disposition;
- unresolved interval with no closure proof;
- missing bars, timeout, zero response and incomplete synchronization that must remain data gaps;
- corrected/cancelled notice evaluated before and after its availability time;
- deterministic replay under identical pinned Calendar, Ledger, evidence and timezone inputs.

## 11. Dependencies and non-decisions

- AUTH-OPEN-01..AUTH-OPEN-12 remain open; this proposal does not resolve trust anchors, issuer binding, role vocabulary, identity grammar, hash/signature recipes, timestamp authority, revocation or audit assessment identity.
- Local date/time grammar, timezone binding, DST ambiguous/nonexistent endpoints, interval boundary, start-before-end and deterministic local-to-UTC derivation are later Stage 2 topics.
- No schema, resolver, hash recipe, cryptographic suite, migration or executable code is changed or approved here.
- The Stage 2 work-package checklist remains the canonical execution tracker.

## 12. Step 2.1 disposition

Step 2.1 is complete as source/schema/contract inventory and proposed semantic design only. The three reference paths remain distinct and non-interchangeable. The proposal is not normative and is not implementation-ready.

**Next:** Stage 2 / Step 2.2 — Evidence identity and exact interval binding.
