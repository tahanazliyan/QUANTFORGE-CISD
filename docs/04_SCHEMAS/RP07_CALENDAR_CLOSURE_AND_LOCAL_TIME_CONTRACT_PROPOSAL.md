# RP-07 Calendar Closure & Local-Time Contract Proposal

- Document ID: QF-RP07-CALENDAR-CLOSURE-PROPOSAL-001
- Version: 0.5.0
- Status: PROPOSED / NON-NORMATIVE
- Active branch: `assistant/direct-development`
- Initial design checkpoint: Stage 2 / Step 2.1 — Existing Calendar closure path semantics
- Latest design checkpoint: Stage 2 / Step 2.6 — Timezone binding (PROPOSED / NON-NORMATIVE)
- Previous checkpoint: Step 2.5 — Local-time grammar (PROPOSED / NON-NORMATIVE)
- Prior checkpoint: Step 2.4 — Scope applicability (PROPOSED / NON-NORMATIVE)
- Prior checkpoint: Step 2.3 — Closure evidence lifecycle (PROPOSED / NON-NORMATIVE)
- Updated: 2026-11-30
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


## 15. Step 2.3 — Closure evidence lifecycle, correction, cancellation and revocation semantics

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. This section defines semantic boundaries and candidate acceptance constraints only. It does not define schema fields, lifecycle enums, identifiers, resolver behavior, hash recipes or normative authority policy.

### 15.1 Scope and invariants

The lifecycle applies across the three existing, non-interchangeable paths:
1. `CalendarClosure.provenance_ref` — scheduled-closure provenance inside an immutable Calendar artifact;
2. `CalendarArtifactBody.exceptional_closure_evidence_refs[]` — Calendar-level exceptional evidence membership;
3. `CoverageLedger.non_trading_intervals[].closure_evidence_ref` — consumer-side binding of an exceptional claim to one exact interval.

Keep four axes separate: **evidence-object lifecycle**, **closure-claim lifecycle**, **authority/trust status**, and **consumer assessment**. A change on one axis must not silently rewrite the others or mutate the Calendar, Ledger, evidence bytes or an earlier assessment.

### 15.2 Separate lifecycle planes

| Plane | Change | Candidate treatment |
|---|---|---|
| Calendar schedule | Session windows, scheduled closures or Calendar applicability change | New immutable Calendar artifact version; preserve prior artifact/hash |
| Evidence object | Original notice, issuer statement, signed payload or support record | Immutable original bytes; each correction/subsequent notice is a distinct object |
| Closure claim | Exceptional claim is issued, amended, cancelled or withdrawn | Explicit typed lineage to exact prior claim; no in-place mutation |
| Authority / trust | Issuer, delegated role, key or proof acceptability changes | Separate Authority Evidence assessment with its own effective/known-time policy |
| Consumer assessment | Ledger interval may/may not rely on claim at a cutoff | New immutable assessment and, where needed, new Ledger version; preserve prior results |

A scheduled-closure edit is a Calendar revision, not a mutation of a `CalendarClosure`. Exceptional-closure notices may have their own append-only lifecycle, but their relation to the Calendar evidence collection and exact Ledger interval must remain explicit.

### 15.3 Distinct action semantics — not an approved enum

These are conceptual action classes, not proposed JSON enum values or final status labels.

| Action | Meaning | Must not imply |
|---|---|---|
| Issue / Publish | Create the first immutable evidence object and closure claim | Publication time is not effective time, receipt time or proof of issuer authority |
| Correct / Amend | Publish a new immutable object correcting specified prior-claim content, with exact predecessor | Prior object is not overwritten; correction does not itself mean the prior claim was never effective |
| Cancel | State that a previously asserted closure claim no longer applies, with explicit effective meaning | Not proof that the market was open, that source data exists or that earlier as-known evaluation was wrong |
| Withdraw | Issuer withdraws its published assertion or its support for it | Not proof that the real-world closure did not occur |
| Revoke | Invalidate acceptability of an exact evidence object, credential, key or authority claim under a separately defined authority | Not the same as event cancellation or interval correction |
| Temporary hold / suspension | Temporarily prevent acceptance while a bounded verification/trust issue is unresolved, if later required | Not permanent revocation; resumption needs an explicit auditable transition |

The future contract must distinguish **prospective cancellation** (claim ceases to apply from a stated effective point/interval) from **retrospective correction/rescission** (issuer asserts that a previously stated claim was erroneous or did not apply for an earlier period). Both effective time and later knowledge time must be preserved. Neither generates synthetic candles or proves market activity.

### 15.4 Append-only lineage and precedence

Candidate invariants:
1. Every correction, amendment, cancellation, withdrawal or revocation is a new immutable record. The original object and all earlier assessments remain available.
2. Each lifecycle relation identifies the exact predecessor object/claim, not a mutable URI, display name, bare event label or "latest" alias. Target family and identity grammar remain deferred.
3. Lineage must be acyclic. Self-reference, cycles, unresolved predecessors, wrong-family targets or immutable-identity mismatches are conflicts at the affected claim boundary.
4. Two successor notices from one predecessor create a fork. Preserve both and report conflict; do not select by newest timestamp, highest arbitrary version string or last arrival.
5. Multiple issuers/independent claims need explicit authority/scope and conflict policy. No global issuer ranking, trust priority or evidence-cardinality rule is selected here; see AUTH-OPEN-09.
6. Source revision/sequence metadata is source-specific ordering only; it is not exact lineage, authenticated issuer identity or point-in-time proof.

**iCalendar comparison:** RFC 5545 defines `STATUS:CANCELLED` as a calendar-component status and `SEQUENCE` as a revision sequence incremented by the Organizer's calendar user agent for significant revisions. This is a useful separation of component status and revision ordering, not issuer authentication or QUANTFORGE evidence lineage. A bare sequence number is not proof of precedence.

### 15.5 Distinct temporal facts and point-in-time rules

Keep separate:
- **Effective time/interval:** when the closure claim is asserted to apply in market time;
- **Issued/published time:** when issuer created or released the notice;
- **Observed receipt:** when the system can evidence actual receipt;
- **Availability/knowledge time:** when exact notice could be known to the consumer under approved acquisition/trust policy;
- **Evaluation cutoff:** point-in-time boundary for an AS-KNOWN assessment;
- **Recorded time:** when local system persisted its record; not a substitute for source publication or receipt.

Candidate rules:
1. An assessment at cutoff `T` uses only lifecycle events whose required evidence and authority state were knowable by `T`.
2. A correction/cancellation discovered after `T` cannot silently alter an earlier AS-KNOWN result; retrospective assessment is a new immutable assessment with its own cutoff and identity.
3. A later notice asserting retroactive effective time preserves that effective time and the later publication/knowledge time. Never backdate receipt or availability.
4. Issuer/key revocation with possible historical compromise effects remains unresolved; AUTH-OPEN-08 must determine status source, freshness, effective/known time and historical key-compromise semantics.
5. Uncertain ordering, unavailable receipt evidence or unknown cutoff relation yields an indeterminate/blocked result for the affected claim, not wall-clock guesswork.

**Trusted timestamp comparison:** RFC 3161 time-stamps a data imprint under a TSA policy and can support proof that the imprint existed before a particular time. It does not by itself prove when QUANTFORGE received a notice, when closure was effective or whether an issuer was authorized for the market scope. No TSA is selected.

### 15.6 Coverage Ledger, replay and historical consequences

- Link every lifecycle event to the exact closure claim, affected Calendar artifact/version, scope and interval. Do not globally invalidate unrelated Calendar records or Ledger intervals.
- If claim eligibility changes, create a new immutable assessment. If coverage changes, create a new Ledger version with explicit lineage; never edit a prior Ledger/content hash in place.
- Re-evaluation/replay is limited to the exact affected claim and true dependency descendants. Sharing Calendar name, instrument symbol or issuer does not prove dependency.
- If exceptional-closure evidence becomes unusable, the interval does not automatically become verified open-market time or admitted data. Re-evaluate against applicable Calendar and source evidence; otherwise keep it unresolved/blocked under the existing coverage contract.
- Corrections to scheduled closures use a new immutable Calendar artifact version. Historical manifests and ledgers remain bound to their original versions.
- Source gaps, timeouts, missing candles, incomplete synchronization and unknown finality are never closure evidence.

### 15.7 Proposed Stage 3 golden-vector families

1. Initial notice with exact subject, scope and effective interval.
2. Correction creates new immutable object and preserves predecessor.
3. Correction points to wrong evidence object, Calendar version or closure identity.
4. Prospective cancellation versus retrospective correction at effective/knowledge-time boundaries.
5. Cancellation published after original cutoff; earlier AS-KNOWN result remains unchanged.
6. Withdrawal of issuer support is not interpreted as proof the market was open.
7. Revocation of evidence/key is distinct from cancellation of market closure.
8. Temporary hold/suspension is not silently promoted to permanent revocation.
9. Two successor notices fork from one predecessor; deterministic handling reports conflict rather than choosing by timestamp.
10. Cyclic, self-referential, orphaned or ambiguous lineage is rejected.
11. Duplicate delivery of one immutable lifecycle event does not create independent evidence.
12. Cross-issuer conflict is held for explicit authority/cardinality policy; no unapproved issuer priority is inferred.
13. A lifecycle event affects the exact dependent Ledger interval and true descendants only.
14. New Ledger/assessment preserves prior version and can be replayed using pinned inputs and cutoff.
15. Later revocation/key-compromise information is assessed under AUTH-OPEN-08, not a guessed retroactive policy.
16. Cancelled exceptional closure does not convert missing source data into scheduled closure or an admitted candle.

These are proposed vector families only. No tests were run and Stage 3 is not marked started.

### 15.8 External standards research and disposition

| Source | Published concept reviewed | QUANTFORGE disposition |
|---|---|---|
| [RFC 5545 — iCalendar](https://www.rfc-editor.org/rfc/rfc5545.html) | Component `STATUS`, including `CANCELLED`; `SEQUENCE` increments for significant revisions by the Organizer | Reference pattern only; no direct status or sequence adoption |
| [W3C Verifiable Credentials Data Model v2.0](https://www.w3.org/TR/vc-data-model/) | Extensible `credentialStatus`; precise status semantics are defined by the status type | Supports type-specific status semantics; not a market-calendar contract |
| [W3C Bitstring Status List v1.0](https://www.w3.org/TR/vc-bitstring-status-list/) | Defines non-reversible revocation separately from reversible suspension; multiple status entries can exist and may conflict | Comparison only; no status-list mechanism or issuer model adopted |
| [RFC 3161 — Time-Stamp Protocol](https://www.rfc-editor.org/rfc/rfc3161.html) | Trusted timestamp token for a data imprint under a TSA policy | Potential future evidence type only; does not replace receipt, availability, effective-time or authority proof |

The two cited W3C documents are Recommendations dated 15 May 2025. RFC 5545 is a 2009 Proposed Standard with listed updates; RFC 3161 is a 2001 Standards Track RFC. These references inform the design but do not override existing RP-07 contracts or owner authority.

### 15.9 Explicit non-decisions and dependencies

- No lifecycle status enum, action code, JSON field, target family, identifier grammar, revision tuple, resolver API or migration is approved.
- No global "latest wins", issuer precedence, cardinality rule or conflict-arbitration policy is selected.
- Revocation source, freshness, authority, effective/known-time policy and historical key-compromise effects remain blocked by AUTH-OPEN-08.
- Multiple independent claims, shared Provenance consumer conflicts and evidence cardinality remain blocked by AUTH-OPEN-09.
- Required/optional proof and legacy accept/quarantine/block behavior remain subject to AUTH-OPEN-10.
- Stable reason-code namespace, severity and precedence remain subject to AUTH-OPEN-11.
- Immutable verification-assessment identity and trust-profile snapshot remain subject to AUTH-OPEN-12.
- Exact scope applicability is the next Stage 2 design task (Step 2.4); local-time grammar, timezone/DST and deterministic UTC derivation remain later Stage 2 tasks.
- No Schema, Resolver, hash recipe, canonicalization, signature suite, migration code, validator, runtime or trading code was changed.

### 15.10 Step 2.3 disposition

Step 2.3 is complete as a design review only. It separates evidence-object revision, closure-claim cancellation/withdrawal and authority revocation; defines append-only lineage and point-in-time constraints; and records coverage/replay consequences and adversarial test families.

**Next:** Stage 2 / Step 2.4 — Scope applicability. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED with AUTH-OPEN-01..12 OPEN. Contract Freeze, Schema/Resolver implementation and validation remain NOT AUTHORIZED.


## 16. Step 2.4 — Calendar scope applicability and exact matching

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. This section defines candidate scope semantics and review criteria. It does not amend JSON Schema, define new fields or identifiers, select a provider, approve an external identifier scheme, or authorize Resolver implementation.

### 16.1 Existing contract surfaces

The current schema and companion contracts expose these separate surfaces:

| Surface | Existing representation | Meaning / limitation |
|---|---|---|
| Registry artifact envelope | `RegistryArtifactBase.scope`, `effective_from`, optional `effective_to` | Immutable artifact applicability and market-time effectiveness; hash includes scope/effective interval |
| RegistryScope | Optional `source_feed_id`, `source_feed_ids[]`, `venue`, `venue_ids[]`, `instrument_ids[]`, `instrument_classes[]`, `timeframes[]`, and `domain` | Opaque identifiers; schema requires at least one property but does not define all combination/matching semantics |
| Calendar body | `calendar_family=MARKET_SESSION`, required `CalendarTimezone`, session windows, `timeframe_schedules[]`, scheduled closures and exceptional-evidence references | Calendar's actual schedule and time-interpretation context |
| Dataset CoverageScope | Exactly one `source_feed_id`, `instrument_id`, `timeframe`, market-time start/end, `[start,end)`, Calendar reference(s), Instrument Specification reference(s), generator version and Ledger reference | Exact requested source-data partition; not a broad selector |
| Instrument Specification | Immutable instrument ID/version and exact tick specification in the current body | Supports exact instrument/specification resolution; no general class-membership resolver is established by this structure |

**Observed schema gap:** `RegistryScope` has no explicit `market_id` property. It has an opaque `domain` identifier, but no approved contract defines `domain` as a market, market segment, asset class or trading session. Do not reinterpret it as a market identity. If a consumer requires a distinct market dimension that cannot be established through an approved mapping, the affected applicability result remains UNRESOLVED / BLOCKED; do not add an assumed field in this design step.

### 16.2 Separate scope, effectiveness and knowledge

A Calendar selection must pass three independent tests:

1. **Applicability scope:** does the exact immutable Calendar artifact cover the requested feed, venue/market, instrument or approved instrument class, and timeframe?
2. **Effective interval:** was that Calendar version effective for the complete market-time interval being evaluated?
3. **Knowledge / availability:** was the exact artifact and required provenance available by the consumer's evaluation cutoff?

Passing one test cannot substitute for another. In particular, an artifact published after an AS-KNOWN cutoff cannot be used merely because its `effective_from` claims an earlier market-time date. A correct Calendar timezone also does not prove that the Calendar is applicable to the requested feed or instrument.

### 16.3 Candidate exact-match model

The consumer starts from one exact `CoverageScope`; it does not ask for "any calendar for this symbol". Candidate resolution order:

1. Resolve each supplied Calendar reference by exact family/type, artifact ID, version and content hash. No display name, mutable alias, latest-version lookup or inferred version fallback.
2. Resolve the declared scope of that immutable artifact. Preserve the distinction between source feed, venue/market, canonical instrument/class, timeframe and timezone context.
3. Compare every dimension required by the consumer against an explicit, resolvable Calendar applicability declaration. A missing required dimension is **UNDECLARED / UNKNOWN**, not a wildcard.
4. Verify that the Calendar body actually contains the requested `CalendarBarSchedule` / timeframe schedule. If `RegistryScope.timeframes[]` is present, the requested timeframe must also be in that explicit restriction.
5. Verify the artifact's effective interval over the entire requested market-time segment, then independently verify point-in-time availability/authority at the evaluation cutoff.
6. Accept only one unambiguous exact match per required time segment. Zero candidates, multiple candidates or a contradictory candidate set blocks the affected scope.

This is a candidate semantic algorithm only. Final matching rules and reason-code vocabulary remain subject to contract review and Stage 3 vectors.

### 16.4 Dimension-specific treatment

**A. Source feed**

- Compare the requested `CoverageScope.source_feed_id` with the exact source-feed identity declared for the Calendar.
- `source_feed_id` and `source_feed_ids[]` are distinct schema forms. If both are populated, their union/intersection semantics are not defined by the schema; do not silently combine them. An inconsistent or ambiguous combination is blocked until a contract defines it.
- A source feed is not a venue, market, broker account or display symbol. One venue can have multiple feeds with different schedules; one feed may report multiple venues. These identities must not be conflated.
- A Calendar that does not establish a required feed relationship cannot be generalized to that feed.

**B. Venue and market**

- `venue` and `venue_ids[]` are opaque identifier forms in the current schema. Match only through a canonical, source-supported identity mapping; display names, broker labels and symbol suffixes are not proof.
- `venue` and `venue_ids[]` must not be silently treated as a union or intersection when both are populated. Conflicting or ambiguous declarations block the affected match.
- No separate `market_id` exists in the current `RegistryScope`. The opaque `domain` field is not a substitute unless a future owner-approved contract defines its vocabulary and semantics.
- Where the consumer needs both a market and a venue distinction, preserve them as separate semantic claims. A venue identifier alone must not be assumed to prove the broader market domain.

**C. Instrument and instrument class**

- Prefer exact canonical `instrument_id` matching; never infer identity from `display_symbol`, a broker alias, chart label or similar-looking ticker.
- `instrument_classes[]` can only establish applicability when membership of the exact canonical instrument in the declared class is supported by an immutable, versioned and effective-dated classification/mapping record available at the relevant cutoff.
- The current schema does not define a general instrument-class membership resolver. A class label alone cannot prove that a particular symbol belongs to that class.
- If both `instrument_ids[]` and `instrument_classes[]` are populated, their intended union/intersection semantics are not defined. Do not infer either; treat the combination as ambiguous until explicitly contracted.
- Instrument identity and Instrument Specification applicability remain distinct: resolving the same instrument ID does not by itself prove the exact historical specification version.

**D. Timeframe**

- The requested `CoverageScope.timeframe` is exactly one timeframe.
- It must match an explicit Calendar body `timeframe_schedules[]` entry. If the RegistryScope also declares `timeframes[]`, the requested value must be included there as well.
- A missing RegistryScope timeframe list does not create an unrestricted timeframe wildcard; the Calendar body's actual schedule remains a required limit.
- Multiple requested timeframes remain separate exact CoverageScope records, consistent with the Dataset Manifest contract. Do not compress them into one broad timeframe label.

**E. Timezone and time interpretation**

- The Calendar's `CalendarTimezone` is an interpretation context, not a preference to be matched against the PC, broker UI or operator's local timezone.
- Preserve the exact IANA timezone, pinned tzdb release/artifact hash, resolver ID/version, ambiguous-time rule and nonexistent-time rule carried by the Calendar.
- The applicable Calendar chooses the market-time basis; the host operating-system timezone must never select or override it.
- Step 2.4 checks that the applicable Calendar supplies one exact timezone context. The detailed tzdb binding, DST fold/gap behavior and deterministic local-to-UTC projection remain Steps 2.5–2.9.

### 16.5 Effective intervals and Calendar version selection

- The Registry artifact envelope requires `effective_from`; `effective_to` is optional. The existing Registry Artifact contract states that an absent upper bound means **no declared end**, not infinite truth.
- A requested finite coverage interval must not be treated as covered merely because it intersects an artifact's effective interval. The whole segment must be covered under the future family-specific interval rule.
- When a requested interval crosses a Calendar version boundary, partition it into non-overlapping time segments and resolve the exact applicable immutable artifact for each segment. No single Calendar version is assumed to govern the entire period.
- A gap between effective versions blocks the uncovered segment. Overlapping effective intervals for the same exact applicability scope are a conflict unless a separately approved family-specific precedence contract permits them.
- No implicit latest-version-wins, nearest-date, current-version or local-machine fallback is allowed.
- The exact semantics for an absent `effective_to` when a consumer requests future market time remain an explicit open decision. Do not convert an omitted value to an unbounded interval in code or tests by assumption.
- Effective market-time validity and point-in-time availability remain separate: a Calendar can claim historical effectiveness yet still be unknown or unavailable at an earlier evaluation cutoff.

### 16.6 Conservative failure and scope isolation

Candidate outcomes (not approved reason-code enums):

- **UNDECLARED:** a required applicability dimension is absent.
- **UNRESOLVED:** an identifier or class membership cannot be resolved uniquely.
- **MISMATCH:** an explicit feed, venue/market, instrument or timeframe conflicts with the request.
- **AMBIGUOUS:** two scope forms or multiple artifacts produce more than one plausible match.
- **EFFECTIVE_GAP / EFFECTIVE_OVERLAP:** the required market-time interval is not covered uniquely.
- **NOT_KNOWN_AT_CUTOFF:** required artifact/provenance was not available by the evaluation cutoff.

A failure is local to the exact affected scope/segment and its true dependency descendants. It must not globally invalidate unrelated feeds, instruments, timeframes or Calendar versions. It also must not be converted into a scheduled closure, a valid empty market or source-data completeness.

### 16.7 External identifier research — comparison only

| Source | Current published scope | Potential relevance | QUANTFORGE disposition |
|---|---|---|---|
| [ISO 10383:2012 — Market Identifier Codes](https://www.iso.org/standard/61067.html) and [current MIC publication service](https://www.iso20022.org/market-identifier-codes) | Identifies exchanges, trading platforms, regulated/non-regulated markets and trade-reporting facilities. As checked 2026-11-30, the MIC list published 09 Nov 2026 became effective 23 Nov 2026; next publication is scheduled for 14 Dec 2026. | Possible canonical venue/market-place identifier where the source/venue has a valid MIC and the correct operating/segment relationship is known. | Not adopted. MIC is not a source-feed ID, broker account ID or universal identifier for every OTC/CFD schedule. Any future use must pin the exact MIC dataset/release and its effective period. |
| [ISO 10962:2021 — CFI](https://www.iso.org/standard/81140.html) | International classification structure for financial instruments; ISO lists Edition 5 as current and confirmed on 14 Oct 2026. | Possible external classification vocabulary relevant to a future instrument-class membership record. | Not adopted. A CFI class code is not a unique instrument ID and does not prove that a broker symbol belongs to a class at a particular time. Effective-dated membership evidence remains required. |

The research does not authorize an identifier migration or schema change. Current QUANTFORGE identifiers remain typed, family-specific opaque `Identifier` values until an explicit mapping/identity contract is approved.

### 16.8 Proposed Stage 3 vectors

- Exact Calendar/feed/venue/instrument/timeframe match.
- Same display symbol but different canonical instrument IDs.
- Same instrument on two feeds with different Calendar applicability.
- Wrong or missing source-feed identity.
- Venue mismatch; valid MIC versus non-MIC broker/feed identifier.
- Instrument exact-ID match; class-only match with valid effective-dated membership; missing or expired membership; ambiguous exact-ID plus class declaration.
- Requested timeframe present in Calendar body but outside explicit RegistryScope timeframe restriction, and vice versa.
- Opaque `domain` is not accepted as a substitute for an unrepresented market dimension.
- Single and plural source-feed/venue representations agree, conflict or are simultaneously populated without a defined combination rule.
- Requested range wholly within one Calendar version; range crossing a version boundary; effective gap; overlapping versions.
- Missing `effective_to` with bounded historical request and future-dated request.
- Calendar effective before market time but published/available after the evaluation cutoff.
- Same inputs resolved on different host timezones produce the same selected Calendar identity; host timezone is not an applicability dimension.
- Multiple matching Calendar artifacts, no matching artifact and contradictory scope records all produce deterministic blocked/ambiguous results.

No tests were run in Step 2.4; these are candidate vector families for Stage 3 only.

### 16.9 Non-decisions and dependencies

- No `market_id`, MIC field, CFI field, class-membership schema or RegistryScope property is added or approved.
- No semantics are frozen for `domain`, single/plural scope-field combinations, instrument-ID/class union/intersection or absent `effective_to`.
- No venue, market-data provider, broker, feed, instrument-class authority or Calendar publisher is selected.
- No identifier normalization, alias resolution, case folding, fuzzy matching or wildcard policy is approved.
- Timezone/tzdb binding and local-time/DST/UTC derivation remain Steps 2.5–2.9.
- Point-in-time authority/availability continues to depend on the separate Authority Evidence and RP-06 contracts; AUTH-OPEN-08..12 are not closed by this step.
- No Schema, Resolver, hash recipe, canonicalization, migration code, validator, runtime or trading code was changed.

### 16.10 Step 2.4 disposition

Step 2.4 is complete as a design review only. It defines a candidate exact-scope matching model, separates feed/venue/market/instrument/class/timeframe/timezone and distinguishes applicability, effective interval and knowledge time. It records unresolved identity/schema gaps instead of inferring wildcards or broadening a Calendar's authority.

**Next:** Stage 2 / Step 2.5 — Local-time grammar. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED with AUTH-OPEN-01..12 OPEN. Contract Freeze, Schema/Resolver implementation and validation remain NOT AUTHORIZED.


## 17. Step 2.5 — Local-time grammar, precision and representation

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. This section defines candidate value categories and canonical lexical forms. It does not amend JSON Schema, create new fields, select a timezone resolver, decide DST behavior, derive UTC instants or authorize implementation.

### 17.1 Three temporal value categories must remain distinct

| Category | Existing surface | Semantic meaning | Is it an instant? |
|---|---|---|---|
| Recurring local wall time | `CalendarSessionWindow.weekday` + `local_open` / `local_close` | A weekly market-session rule expressed in the Calendar's civil timezone | No |
| Date-aware local civil date-time | `CalendarClosure.local_start` / `local_end` | A one-off scheduled-closure endpoint, interpreted in the exact parent Calendar's timezone context | Not until timezone resolution |
| Canonical UTC timestamp | `CanonicalUtcTimestamp`, Registry effective bounds and Coverage Ledger interval bounds | A resolved point on the UTC timeline | Yes |

Do not treat these as interchangeable representations. A weekly `HH:mm` is not a timestamp; a local civil date-time without offset is not yet a UTC instant; a UTC timestamp must not be reinterpreted as a local wall-time rule.

### 17.2 Recurring session-window grammar

The current `CalendarSessionWindow` schema already uses:

- `weekday`: one of `MON` through `SUN`;
- `local_open` and `local_close`: `HH:mm`;
- `boundary_convention`: `[open,close)`.

Candidate lexical contract:

- Exact representation: `HH:mm`, using ASCII digits and a colon.
- Hour range: `00`–`23`; minute range: `00`–`59`.
- Precision: exactly one minute; seconds and fractional seconds are not represented.
- `24:00`, 12-hour clock values, locale-specific numerals, whitespace, date components, UTC designators and numeric offsets are rejected.
- The weekday is evaluated in the Calendar's own civil-time context; it is not the UTC weekday or the host computer's weekday.
- `00:00` is a valid local wall time. It does not, by itself, declare a full-day session or a next-day endpoint.

The existing schema's pattern establishes the basic `HH:mm` lexical shape. Semantic pairing of open/close, overnight interpretation, equal endpoints and full-day sessions remains Step 2.8; this section does not infer a day rollover when `local_close` is less than or equal to `local_open`.

### 17.3 One-off closure endpoint grammar

The current `CalendarClosure.local_start` and `local_end` properties are structurally typed as opaque `Identifier` strings. The schema therefore does not currently enforce a date-time grammar.

**Candidate canonical local civil date-time representation:**

`YYYY-MM-DDTHH:mm:ss`

Candidate lexical and semantic constraints:

- Four-digit Gregorian year, from `0001` through `9999`.
- Two-digit month and day; the date must exist in the Gregorian calendar, including leap-year validation.
- Uppercase `T` separates date and time.
- Two-digit 24-hour clock hour (`00`–`23`), minute (`00`–`59`) and second (`00`–`59`).
- Precision: whole seconds; fractional seconds are not part of this initial candidate grammar.
- No trailing `Z`, numeric UTC offset, bracketed timezone annotation, locale-specific representation, whitespace or alternate date ordering.
- Leap-second value `ss=60` is not accepted by this candidate grammar until a dedicated leap-second policy and resolver behavior are reviewed.
- A date-only holiday, time-only closure endpoint or free-text date is not a valid value for these date-aware endpoint positions.

The two endpoints are parsed independently under the same grammar. This step does not decide start-before-end, interval boundary, overnight behavior, full-day closure or timezone/DST resolution; those remain later Stage 2 work.

### 17.4 Precision preservation and source fidelity

- The recurring session-window representation remains minute-precision because that is the precision of the existing `local_open` / `local_close` schema fields.
- The candidate one-off closure representation is whole-second precision. This is a proposed normalized grammar, not permission to invent precision absent from source evidence.
- A minute-precision source endpoint may be represented with `:00` seconds only where the source's meaning explicitly defines the boundary at that exact minute boundary. Do not pad, round or truncate an uncertain time merely to satisfy the candidate grammar.
- Source evidence with sub-second precision or a leap-second assertion must retain its original immutable bytes and remain unresolved for this contract until a versioned precision extension is reviewed.
- If the source's precision or endpoint meaning cannot be established, the endpoint is `UNRESOLVED / BLOCKED` at the affected closure claim. Structural presence of a string is not proof of temporal precision.

### 17.5 Calendar-bound local-time semantics

Local values are not floating times. Their interpretation is bound to the exact immutable Calendar artifact that contains them, including its Calendar reference (family/type, artifact ID, version and content hash) and its `CalendarTimezone` context.

The CalendarTimezone structure already carries:
- IANA timezone identifier;
- tzdb release and timezone-data artifact hash;
- resolver ID and version;
- ambiguous-local-time and nonexistent-local-time rule identifiers.

For Step 2.5, these values establish the intended parent context only. Their identity, availability, compatibility and pin-validation rules are Step 2.6. A local endpoint copied out of its exact Calendar artifact without that context is insufficient to identify an instant.

The machine's Windows timezone, current UTC offset, broker terminal display timezone, chart timezone and operator locale must not be used to interpret or repair a local value.

### 17.6 Local values versus RFC 3339 / UTC values

RFC 3339 defines an Internet timestamp profile using a complete date, time and UTC designator or numeric offset. The current QUANTFORGE `CanonicalUtcTimestamp` likewise requires a `Z` suffix. These are instant representations, not the proposed local civil endpoint grammar.

Accordingly:
- do not serialize a Calendar local endpoint as RFC 3339 by appending the host's current offset;
- do not append `Z` to a local civil date-time;
- do not copy a source-provided offset into the local endpoint string;
- retain source-reported offsets, when present, as source evidence/attributes rather than silently making them the Calendar timezone rule;
- after the later timezone/DST/UTC steps, resolved instants remain canonical UTC timestamps with `Z`.

**RFC 9557 disposition:** RFC 9557 extends RFC 3339 timestamps with additional timezone information, but its scope does not cover future local-time values whose represented instant can change when timezone rules change. It is therefore not adopted as the serialization for recurring or future Calendar wall-time rules.

### 17.7 iCalendar comparison and non-adoption

RFC 5545 distinguishes floating local DATE-TIME values, UTC DATE-TIME values and local DATE-TIME values with a `TZID` reference. A local DATE-TIME without timezone association is floating and may represent different actual instants for different recipients. QUANTFORGE instead proposes that a local Calendar value inherit its timezone only from the exact immutable parent Calendar artifact.

RFC 5545 also defines particular behavior for repeated and nonexistent local times. Those RFC-specific defaults are **not adopted** here. QUANTFORGE's fold/gap policy remains Step 2.7 and must be determined through its own Calendar and Authority contract, not inferred from an external standard's default.

The RFC references are design comparisons only; no iCalendar serialization, recurrence engine or IXDTF timestamp format is selected.

### 17.8 Proposed validation and Stage 3 vector families

1. Valid weekly `HH:mm` with each allowed weekday and the exact Calendar timezone context.
2. Invalid recurring time: `24:00`, `7:30`, `07.30`, whitespace, localized digits, offset or `Z`.
3. Date-aware closure endpoints with valid calendar dates, leap day and year boundaries.
4. Invalid dates: impossible month/day, non-leap February 29, year zero, malformed separators or lowercase/alternate delimiter if the candidate is kept canonical.
5. Invalid closure time: hour 24, minute 60, second 60, fractional seconds, offset, `Z`, bracketed timezone or missing seconds.
6. Same local civil value under two different Calendar timezone identities must not be treated as the same instant without resolution.
7. Same exact Calendar reference and local value must not change based on host timezone or current operating-system offset.
8. Local values detached from their exact Calendar artifact are unresolved, not floating.
9. DST repeated and nonexistent wall times are parsed as civil values but remain unresolved until Step 2.7 defines behavior.
10. Session close earlier than or equal to open is not silently interpreted as overnight or full-day; defer to Step 2.8.
11. All-day/date-only and source sub-second closure claims remain blocked until an explicit representation/precision contract exists.
12. Source minute precision may map to a second boundary only where source semantics establish that exact boundary; no rounding or truncation.
13. Canonical UTC timestamps remain `Z`-suffixed and are not accepted as local endpoint values.
14. Identical pinned Calendar/local inputs produce the same lexical parse result across machines; timezone-to-UTC determinism is tested only after the later resolver steps.

These are proposed vector families. No test was run and no Stage 3 work is marked started by this design review.

### 17.9 Explicit non-decisions and dependencies

- No JSON Schema property/type/pattern is changed or approved by Step 2.5.
- No new `LocalTime`, `LocalDateTime`, `ZonedDateTime` or custom schema definition is added.
- No date-time value is converted to UTC in this step.
- Timezone/tzdb identity and artifact pin validation remain Step 2.6.
- DST ambiguous-fold and nonexistent-gap policy remains Step 2.7; RFC 5545 defaults are not adopted.
- Start-before-end, overnight sessions, equal endpoints, full-day closures and local/UTC interval boundary semantics remain Step 2.8.
- Deterministic local-to-UTC derivation remains Step 2.9.
- Point-in-time availability, source precision provenance, correction and revocation remain subject to Step 2.10 and AUTH-OPEN-01..12 as applicable.
- No Schema, Resolver, hash recipe, canonicalization, migration, validator, runtime, backtest or trading code was changed.

### 17.10 Step 2.5 disposition

Step 2.5 is complete as a design review only. It distinguishes recurring minute-precision session wall times, date-aware whole-second closure endpoints and canonical UTC instants; binds local values to the exact parent Calendar context; and records precision and representation limits without changing the Schema.

**Next:** Stage 2 / Step 2.6 — Timezone binding. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED with AUTH-OPEN-01..12 OPEN. Contract Freeze, Schema/Resolver implementation and validation remain NOT AUTHORIZED.


## 18. Step 2.6 — Exact Calendar timezone, tzdb artifact and resolver binding

**Status:** COMPLETE AS DESIGN REVIEW ONLY; PROPOSED / NON-NORMATIVE. This section defines the identity and pinning requirements for timezone interpretation. It does not choose a runtime, provider, tzdb release for a production Calendar, resolver package, schema extension or DST behavior.

### 18.1 Existing contract surface

The current `CalendarTimezone` schema already requires:

| Field | Current type | Intended binding |
|---|---|---|
| `iana_timezone` | `Identifier` | Exact timezone key in the pinned IANA database release |
| `tzdb_release` | `Identifier` | Exact upstream tzdb release label |
| `tzdb_artifact_hash` | `Sha256` | Digest of the exact immutable timezone-data artifact used by the resolver |
| `resolver_id` | `Identifier` | Stable identity of the timezone-resolution implementation/contract |
| `resolver_version` | `Identifier` | Exact immutable resolver version |
| `ambiguous_local_time_rule` | `TimeRule` | Exact rule identity/version for repeated local times; behavior remains Step 2.7 |
| `nonexistent_local_time_rule` | `TimeRule` | Exact rule identity/version for skipped local times; behavior remains Step 2.7 |

This confirms that the schema has the required logical slots, but does not by itself prove that an artifact is present, authentic, loaded by the runtime, or used by the declared resolver. Structural presence is not a successful pin check.

### 18.2 Candidate identity chain

A reproducible Calendar time interpretation should bind the following chain:

1. **Calendar artifact:** exact Calendar family/type, artifact ID, version, schema version and content hash.
2. **Timezone key:** exact `iana_timezone` string as stored in that Calendar.
3. **Upstream tzdb release:** exact `tzdb_release` identifier and its release metadata.
4. **Consumed data artifact:** exact immutable timezone-data bundle or file set actually loaded by the resolver, identified by `tzdb_artifact_hash`.
5. **Resolver contract:** exact `resolver_id` and `resolver_version`, with immutable semantics.
6. **Time-rule identities:** exact `rule_id`, `rule_version` and declared `behavior` references carried by the CalendarTimezone; their fold/gap meaning is evaluated in Step 2.7.

The fields form one consistency unit. A valid timezone name with a different data release, a correct data hash under a different resolver, or a resolver using different rule semantics is not the same Calendar time interpretation.

### 18.3 IANA timezone-key validation

Candidate requirements:

- The exact stored key must exist in the exact pinned tzdb release as a defined **Zone** or **Link** entry.
- Preserve the original stored key. If it is a Link/alias, resolve that alias using the mapping contained in the pinned release and record the resolved target in the later resolution evidence. Do not silently rewrite the Calendar's key to a newer preferred spelling.
- A Link target must resolve to exactly one Zone within the same pinned artifact. Missing, cyclic or inconsistent alias resolution is a blocking identity error.
- A display abbreviation, broker label, POSIX `TZ` expression or manually supplied numeric offset is not a replacement for a database key. A name such as an `Etc/...` key is accepted only if it exists as a valid key in the exact pinned release; its semantics come from that file, not from a guessed sign/offset.
- Do not infer the zone from country, venue name, broker server, instrument symbol, PC locale or operator location.
- The timezone database describes civil-time rules, not the market's sessions, holiday policy, feed behavior or publisher authority. Those remain separate Calendar-body and provenance claims.

IANA defines each database timezone name as either a Zone or a Link to a Zone. Alias/link behavior is therefore versioned data, not a timeless string substitution. The pinned release must govern that lookup.

### 18.4 tzdb release and artifact-hash semantics

The candidate meaning of the two fields is deliberately different:

- `tzdb_release` names the upstream IANA data release, such as a release tag.
- `tzdb_artifact_hash` identifies the exact immutable timezone-data artifact that the resolver actually consumes.

A release label alone is insufficient. A download URL, filename, package version, file size or operating-system package name is also insufficient without an exact digest.

Candidate artifact rules:

1. The resolver must load timezone data from the exact artifact identified by the declared SHA-256 digest; no undeclared system database or newer installed package may override it.
2. If the resolver consumes the upstream data archive directly, hash the exact immutable archive bytes. If the release is compiled, repackaged or transformed into a runtime TZif bundle, hash the exact resulting bundle consumed by the resolver and preserve the derivation link to the upstream release.
3. If the runtime consumes a directory tree rather than one archive, its packaging/manifest and digest procedure must be deterministic and versioned. The hash recipe must cover the exact path set and file bytes, not timestamps, filesystem ordering or incidental host metadata.
4. The upstream release identity, source URL/acquisition record, original source bytes and any published signature/checksum evidence should be retained as provenance. The SHA-256 digest proves byte identity against a known digest; it does not, by itself, prove who published the artifact.
5. The version marker inside the data release (where present) must agree with the declared `tzdb_release`. Mismatch, missing marker or unknown packaging transformation blocks the pin.
6. A repackaged artifact must not claim the upstream release's hash unless the hashed bytes are actually the upstream artifact. Source-release provenance and consumed-runtime-artifact identity remain separate.

The current schema provides one `tzdb_artifact_hash` but does not define the artifact packaging/manifest recipe or how a derived TZif bundle is linked to its upstream IANA source release. Those details remain a contract gap; no new hash field or package schema is invented here.

### 18.5 Resolver and runtime binding

- `resolver_id` and `resolver_version` must identify an immutable, documented resolution contract. Mutable labels such as `latest`, branch names or package ranges are not acceptable.
- The resolver must be configured to load the pinned timezone artifact explicitly. It must not silently use the Windows host database, a Linux system package, an environment-dependent search path or whichever `tzdata` package happens to be installed.
- A missing or unreadable pinned artifact, mismatched digest, unsupported release or resolver incompatibility yields `UNRESOLVED / BLOCKED`; do not fall back to another source.
- The same Calendar/timezone/data/resolver tuple must produce the same timezone-rule lookup independent of host operating-system timezone and installed unrelated tzdb versions.
- The current schema binds resolver ID/version but does not provide a resolver executable/package digest, runtime build identity or full environment manifest. For reproducible execution, the later Resolution Assessment / Run Manifest must capture the exact resolver build digest and relevant runtime identity. This is a documented evidence gap, not an implied schema field in Step 2.6.
- The `ambiguous_local_time_rule` and `nonexistent_local_time_rule` references must remain exact and versioned; their substantive fold/gap behavior is Step 2.7 and must not be inferred from the resolver's default behavior.

**Windows/Python implementation note — reference only:** Python's `zoneinfo` uses system timezone data when available and falls back to the first-party `tzdata` package if it cannot find system data. Its search path can be configured, and the documentation notes that Windows commonly lacks a standard IANA database path. This illustrates why QUANTFORGE must explicitly supply and verify the pinned data artifact; it does not select Python `zoneinfo` or the `tzdata` package as the final implementation.

### 18.6 Immutable update and replay policy

- A Calendar artifact remains bound to its exact IANA key, release, data-artifact hash, resolver ID/version and TimeRule identities.
- Updating the tzdb does not mutate an existing Calendar artifact, registry entry, Dataset Manifest, Coverage Ledger or prior assessment.
- Adoption of a newer tzdb release requires a new immutable Calendar artifact version (and its own effective interval, provenance, scope and content hash). Historical records continue to resolve using their originally pinned artifact.
- If the exact old data artifact or resolver is unavailable, the historical assessment is not silently recomputed with current data. It is `UNREPRODUCIBLE / BLOCKED` until the pinned inputs are restored or the limitation is explicitly dispositioned.
- A timezone-data release may correct historical rules as well as future political changes. A corrected release is a new interpretation baseline, not a retroactive rewrite of an earlier AS-KNOWN result.
- The IANA tzdb is not a complete authority for every pre-1970 civil-time fact everywhere; use outside its stated historical coverage requires additional source evidence or a bounded limitation.

### 18.7 Research snapshot and non-adoption

As checked on 2026-11-30, the IANA release page identifies **2026f**, released **2026-10-27**, as the latest release. It offers separate distributions for complete data/code/extras, data-only and code-only packages. The release notes state that Cuba would remain at UTC−04 through 2027-11-07 rather than fall back on 2026-11-01. This is a concrete example of why a Calendar must pin data: a political rule update can alter the instant derived from the same future local wall time.

| Source | Published concept reviewed | QUANTFORGE disposition |
|---|---|---|
| [IANA Time Zone Database — Release 2026f](https://www.iana.org/time-zones/releases/2026f) | Release tag/date, separate data-only and code-only distributions, and current political-rule updates | Research snapshot only. 2026f is not selected as a universal QUANTFORGE Calendar version. |
| [IANA tz database theory and pragmatics](https://data.iana.org/time-zones/theory.html) | Zone/Link identifiers, changing rules, naming and historical-data limitations | Exact key membership/alias mapping must be checked in the pinned release; no system abbreviation or guessed offset is adopted. |
| [Python `zoneinfo` documentation](https://docs.python.org/3/library/zoneinfo.html) | System-data-first lookup and fallback to first-party `tzdata`; configurable TZPATH; Windows data-path caveat | Implementation risk reference only; no Python resolver/runtime selection is made. |

IANA timezone data defines civil-time rules; it does not authenticate a market schedule publisher or prove which market session applies. The Calendar artifact's own publisher/provenance and scope remain independent.

### 18.8 Proposed failure cases and Stage 3 vectors

1. Valid IANA Zone key exists in the exact pinned release and resolves uniquely.
2. Valid Link/alias resolves to a specific Zone under the pinned release; preserve both submitted key and resolved target in evidence.
3. Alias exists in a newer release but not in the Calendar's pinned release.
4. Abbreviation, display label, POSIX expression or manually supplied numeric offset is not a key in the pinned artifact.
5. `tzdb_release` and the artifact's embedded version marker disagree.
6. The declared SHA-256 differs from the exact bytes loaded; block without fallback.
7. Same release label with two distinct data-artifact digests is treated as two distinct artifacts, not interchangeable.
8. Data-only source archive versus transformed/compiled runtime bundle: verify derivation and hash the artifact actually consumed.
9. IANA data is unavailable on Windows; resolver fails closed instead of selecting the newest installed system/`tzdata` source.
10. A host has a newer system tzdb than the Calendar's pin; the pinned Calendar still uses its declared data artifact.
11. Resolver ID/version is unknown, mutable or incompatible with the artifact.
12. Two runtime builds claim the same resolver ID/version but have different executable digests; execution evidence detects the mismatch.
13. Missing pinned artifact prevents historical replay; current tzdb must not silently substitute.
14. New tzdb release creates a new Calendar artifact/version while historical manifests/ledgers remain bound to the old one.
15. Rule IDs/versions for ambiguous and nonexistent local time are resolved exactly; their behaviors are exercised only in Step 2.7.
16. Pre-1970 timestamps outside the database's reliable scope are reported as limited/unresolved unless separate evidence supports the use.

These are proposed vector families. No test was run and Stage 3 is not marked started by this design review.

### 18.9 Explicit non-decisions and dependencies

- No IANA release is selected as the mandatory version for all Calendars; the 2026f snapshot is research evidence only.
- No final timezone-data package, archive format, TZif build, resolver library, runtime or Python/Windows configuration is selected.
- No new schema property for resolver build hash, alias target or artifact packaging manifest is added.
- No timezone rule behavior for ambiguous or nonexistent local times is chosen; Step 2.7 remains authoritative for fold/gap semantics.
- Local-time interval boundaries, overnight/full-day semantics and deterministic UTC conversion remain Steps 2.8–2.9.
- Authentication of tzdb source artifacts and publisher/authority policy remain subject to provenance and AUTH-OPEN-01..12. SHA-256 integrity alone is not authenticity.
- No Schema, Resolver, hash recipe, canonicalization, migration, validator, runtime, backtest or trading code was changed.

### 18.10 Step 2.6 disposition

Step 2.6 is complete as a design review only. It defines the binding between an exact IANA key, upstream release, consumed timezone-data artifact digest, resolver identity/version and versioned TimeRule references; prohibits host-data fallback; and records the existing resolver-build-evidence gap.

**Next:** Stage 2 / Step 2.7 — DST fold/gap semantics. Stage 2 remains IN_PROGRESS; Stage 1 remains REVIEWED / EXIT BLOCKED with AUTH-OPEN-01..12 OPEN. Contract Freeze, Schema/Resolver implementation and validation remain NOT AUTHORIZED.
