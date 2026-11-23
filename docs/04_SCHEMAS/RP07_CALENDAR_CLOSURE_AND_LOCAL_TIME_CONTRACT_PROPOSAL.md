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


## 13. Step 2.2 — Evidence identity and exact interval binding

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. This section defines semantic requirements and boundaries, not a target schema, resolver API, cryptographic profile or approved identifier grammar.

### 13.1 Finding: three identities must not be collapsed

A closure verification must distinguish three related but different identity layers:

1. **Evidence-object identity:** which immutable evidence object is being referenced, including its target family/type, stable identity, version/revision where applicable, schema/format version, content integrity identity and lineage.
2. **Closure-claim identity:** which exact Calendar and closure event the evidence purports to establish, including Calendar version/hash, closure/event identity and type, effective interval, timezone context, applicability scope and issuer claim.
3. **Consumer interval binding:** which exact Coverage Ledger record is relying on the claim, including Ledger identity/version/hash, interval ID, UTC bounds, disposition and the Ledger's coverage scope.

The current schema exposes only opaque `Identifier` values in the three closure paths. It does not define an evidence target family, immutable evidence identity tuple, hash projection, claim envelope or resolver semantics. No target family or identity grammar is selected here.

### 13.2 Proposed evidence-object identity requirements

A future immutable evidence reference/target contract must resolve to exactly one evidence object. Its semantic identity must be capable of distinguishing, as applicable:

- target/evidence family and object type;
- stable evidence ID in a declared namespace;
- immutable version or revision identity (or an explicit rule for intrinsically immutable, unversioned objects);
- evidence schema/media/format version;
- content-integrity digest and the exact independently versioned hash/canonicalization recipe;
- issuer/source identity and evidence lineage;
- immutable retrieval/storage identity where needed to reproduce the exact bytes, without treating a mutable URL or path as identity.

These are required semantic dimensions, not an approved tuple or JSON field list. The final contract must decide which dimensions form the primary key, which are verification attributes, and how content-addressed objects and external notices are represented.

Resolution MUST yield exactly one object and exact bytes/content. Zero targets, multiple targets, a mutable locator, same identity with different content, unsupported family/version or hash mismatch cannot satisfy the claim. An identifier alias, latest-version lookup, URI redirect or family fallback must not repair a failed resolution.

A duplicate reference to the same immutable object is not independent corroborating evidence. The same immutable identity with different content is an identity-integrity conflict and must be quarantined/blocked under a future approved disposition policy.

### 13.3 Proposed closure-claim subject binding

For an exceptional-closure claim, the evidence subject should bind to the closure event itself, not merely to a Calendar name or a free-text reason. At minimum, the semantic subject must identify:

1. exact Calendar artifact reference: `artifact_type=CALENDAR`, `artifact_id`, `artifact_version`, and `content_hash`;
2. Calendar schema version and the exact applicable Calendar scope as resolved from the immutable artifact;
3. stable closure/event identity within that exact Calendar version, plus event/claim type and any event revision identity needed to distinguish amendments;
4. exact effective interval, with original local endpoint representation retained and its deterministic UTC interpretation once the later local-time contract is frozen;
5. interval boundary convention;
6. exact timezone identity and pinned timezone-rule artifact/release/hash plus resolver identity/version used for local-to-UTC derivation;
7. applicability dimensions: market, venue, source/feed where relevant, canonical instrument or instrument class, timeframe and any Calendar family scope that affects the claim;
8. issuer identity, authority role/delegation and the exact claim the issuer is authorized to make;
9. publication/issuance time, effective time, observed receipt/acquisition time, availability/knowledge time and evaluation cutoff as distinct temporal facts;
10. evidence object identity, integrity result and lineage.

The current Calendar reference structures already carry Calendar type, ID, version and content hash; the complete Calendar artifact carries schema version, scope, effective interval, body and provenance. The future closure assessment must verify the reference against the resolved artifact, not infer omitted values from an ID or display symbol.

The current `CalendarClosure` stores `closure_id`, opaque local endpoints, reason code and required provenance reference. Until local endpoint grammar, timezone/DST resolution and UTC projection are frozen, an exact interval claim cannot be fully established from those opaque endpoint strings alone. Step 2.2 records this dependency but does not pre-empt Steps 2.6–2.9.

### 13.4 Scheduled and exceptional claim identities remain separate

- A scheduled closure claim is the exact scheduled-closure entry inside one immutable Calendar artifact and is supported through that entry's own `provenance_ref`.
- An exceptional closure claim is an event/notice with an exact subject, issuer claim and effective interval. The Calendar-level `exceptional_closure_evidence_refs[]` is currently only a collection of opaque identifiers; it does not provide a per-event mapping by itself.
- A Ledger exceptional-closure claim is a consumer's assertion that one exact non-trading interval is explained by that exceptional event and evidence reference.

A shared evidence object may be referenced by multiple paths only if a later frozen contract explicitly authorizes the distinct claim subjects and defines exact cross-link semantics. Similar identifiers, matching reason codes or overlapping dates do not make scheduled and exceptional claims equivalent.

### 13.5 Exact interval binding and scope matching

The future verifier must compare the evidence claim against the Calendar closure subject and the Ledger interval using exact typed values, not display strings or approximate timestamps.

Required comparison dimensions:
- closure/event identity and event type;
- local start/end as authored by the Calendar/evidence, timezone and pinned timezone-data context;
- deterministically resolved UTC start/end and boundary convention;
- Ledger `interval_id`, `interval_start`, `interval_end` and `disposition`;
- source feed, instrument, timeframe, venue/market and Calendar artifact applicability;
- Calendar effective interval and Registry scope;
- evidence effective interval and its point-in-time eligibility.

**Candidate default:** exact equality of the resolved evidence interval and Ledger interval is the safest first rule. A broader evidence interval may support multiple Ledger partitions only if a later contract explicitly defines containment, deterministic partitioning, no-overlap/double-counting rules and complete coverage of each exact Ledger interval. Partial overlap, inferred truncation, rounding or interval widening must not count as proof.

No final equality/containment policy is frozen here. DST folds/gaps, endpoint inclusivity, precision and conversion determinism remain dependent on later local-time steps.

Scope matching must be explicit. A notice for one venue/feed/instrument/timeframe cannot be generalized to another because the display symbol or Calendar name looks similar. Missing scope dimensions must be treated as unknown, not as wildcards, unless a future authority-approved contract defines a bounded wildcard.

### 13.6 Consumer binding must not create circular hashes

The evidence object's signed/hashed subject should identify the closure event and exact Calendar artifact, but it should **not** embed the hash of a Coverage Ledger that itself contains the evidence reference.

The Ledger-to-evidence relationship is a consumer-side binding evaluated by the verifier and recorded in the immutable assessment/audit trace:
- exact Ledger ID/version/schema/hash;
- exact coverage-scope identity;
- exact interval ID, UTC bounds and disposition;
- exact evidence object identity/hash;
- exact Calendar reference and closure claim identity;
- verifier/evaluator version and cutoff.

This avoids a circular dependency in which the Ledger hash includes the evidence reference while the evidence hash includes the Ledger hash. The current opaque Identifier pointers do not themselves define a cryptographic cycle, but a future typed-reference design that embeds mutually dependent content hashes could create one. Any future schema/hash projection must be acyclic and must publish dependency ordering and known-answer vectors.

The Calendar artifact may currently contain an opaque exceptional-evidence identifier while the evidence claim binds to the Calendar's immutable artifact hash. That relationship is only acyclic while the Calendar projection does not embed the evidence object's own content hash. If a future reference adds the evidence hash to the Calendar body, the contract must redesign the linkage rather than accept a hash cycle.

### 13.7 Point-in-time and lineage rules

- Effective time answers when the closure applies; publication/issuance time answers when it was declared; observed receipt and availability/knowledge time answer when the evidence was actually obtainable; evaluation cutoff answers what a consumer was permitted to know. These clocks are not interchangeable.
- A claim is eligible only if the required evidence and authority state were knowable by the exact evaluation cutoff under the approved temporal policy.
- Later-arriving evidence cannot retroactively satisfy an earlier AS-KNOWN evaluation. A retrospective assessment is a separate immutable assessment with its own cutoff and identity.
- Corrections, cancellations, replacements, withdrawals and revocations must preserve the original evidence object and create append-only lineage links. Exact lifecycle and precedence semantics are Step 2.3.
- A new evidence version must not silently replace the target of an existing reference. Historical Calendar/Ledger/evaluation records remain reproducible against their original identities and hashes.

### 13.8 Failure and ambiguity matrix

| Condition | Proposed consequence at claim boundary |
|---|---|
| No evidence target / target unavailable | Cannot establish the required claim; block the affected interval/scope |
| More than one target for the same reference | Ambiguous identity; block and preserve candidates for audit |
| Same immutable identity, different bytes/hash | Identity-integrity conflict; quarantine/block |
| Correct evidence object, wrong Calendar version/hash | Subject mismatch; reject that claim |
| Correct Calendar, wrong closure/event ID or event type | Claim-subject mismatch; reject that claim |
| Exact event but interval mismatch or partial overlap | No exact proof; block unless a later explicit partition rule applies |
| Timezone/tzdb/resolver binding unavailable | Exact local-to-UTC interval remains unresolved; block deterministic interval proof |
| Feed/venue/instrument/timeframe scope mismatch | Reject for the affected scope |
| Evidence after cutoff or uncertain availability ordering | Temporally ineligible/indeterminate; no historical promotion |
| Same evidence counted twice as independent proof | Deduplicate by immutable identity; do not increase evidence cardinality |
| Ledger hash embedded in evidence subject causing cycle | Invalid contract dependency graph; reject the design before implementation |

These are proposed semantic outcomes, not approved reason-code strings or final disposition enums. AUTH-OPEN decisions and Stage 2.5 conflict policy remain applicable.

### 13.9 Audit and reproducibility payload

Every closure assessment should be reproducible from:
- immutable evidence target family/type, ID, version, schema/format, content hash, hash-recipe version and lineage;
- exact claim type and subject tuple;
- exact Calendar artifact type/ID/version/schema/content hash, scope and effective interval;
- closure/event ID and revision/type;
- original local interval, timezone/tzdb artifact identity, resolver version, resolved UTC interval and boundary rule;
- exact market/feed/venue/instrument/timeframe applicability;
- issuer/role/delegation verification outcomes;
- publication, effective, receipt, availability/knowledge and cutoff times with clock provenance/precision/uncertainty where relevant;
- exact Ledger ID/version/schema/content hash, coverage-scope identity, interval ID/bounds/disposition as consumer-side context;
- all raw reference paths/values, resolution candidates, mismatch findings, duplicate/cycle checks, lineage and final scoped disposition;
- evaluator and resolver versions.

Unperformed checks must be recorded as not evaluated/indeterminate, never as successful.

### 13.10 Stage 3 golden-vector families

Proposed vectors:
1. exact evidence object ID/version/hash resolves uniquely;
2. same identifier resolves to two objects;
3. same immutable identity with changed bytes/hash;
4. mutable URI redirect or alias substitution;
5. correct Calendar ID but wrong version or content hash;
6. correct Calendar reference but wrong closure ID/event revision/type;
7. evidence interval exactly matches resolved Ledger interval;
8. evidence interval broader than Ledger interval with no partition rule;
9. partial overlap, endpoint mismatch, precision/rounding mismatch;
10. correct interval but wrong timezone/tzdb artifact/resolver version;
11. correct event but wrong feed/venue/instrument/timeframe scope;
12. evidence available after cutoff versus retrospective cutoff;
13. duplicate reference to the same evidence object does not count twice;
14. multiple distinct evidence objects for one event remain distinct and are assessed under the later cardinality policy;
15. Ledger reference and evidence subject form no hash cycle;
16. Calendar artifact pointer/evidence hash projection remains acyclic;
17. correction/replacement preserves old object and lineage;
18. identical pinned inputs yield identical subject-binding result across runtime environments.

### 13.11 Explicit non-decisions and dependencies

- No evidence target family, ID grammar, namespace, version model, content-addressing scheme, hash recipe, canonicalization, signature algorithm or trust anchor is selected.
- No exact JSON property list, Schema field, resolver API, migration or generic resolver is approved.
- The exact Calendar and Ledger hash recipes remain family-specific; no recipe is reused by assumption.
- Whether Ledger binding requires exact interval equality or a controlled partition relation remains open for Step 2.5.
- Evidence cardinality, issuer authority, corrections/revocations and bitemporal precedence remain dependent on AUTH-OPEN-01..12 and Step 2.3/2.4.
- Local endpoint grammar, DST policy, boundary and deterministic UTC conversion remain later Stage 2 steps.
- No Schema, resolver, hash recipe, cryptographic implementation or executable code is changed by this design review.

## 14. Step 2.2 disposition

Step 2.2 is complete as an identity and subject-binding design review only. It establishes the separation between immutable evidence-object identity, closure-claim subject identity and consumer-side Ledger interval binding; it also records an acyclic hash-dependency requirement.

**Next:** Stage 2 / Step 2.3 — Closure evidence lifecycle, correction, cancellation and revocation semantics.
