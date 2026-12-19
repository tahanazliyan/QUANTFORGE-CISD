# RP-07 Phase 5A-2 — Registry and Dataset Completeness Contract Audit

- Decision Record ID: `QF-CISD-RP07-PHASE-5A2-REGISTRY-DATASET-AUDIT-001`
- Version: 0.1.0
- Status: ARCHITECTURE BASELINE PROPOSED / EVIDENCE GAPS RECORDED / IMPLEMENTATION NOT STARTED
- Branch: `assistant/direct-development`
- Date: 2026-11-22
- Dependencies: RP-01 through RP-06 canonical decision records; RP-07 Phases 1–5A; Phase 4B–4F contracts

## 1. Purpose

This audit defines the minimum immutable evidence infrastructure required before implementing RP-01 through RP-06 specialist semantic validators.

The Phase 5A traceability matrix exposed a recurring limitation: identifiers such as `calendar_id`, `specification_version`, `policy_id`, and `dataset_lineage_id` identify external facts but do not, by themselves, prove that those facts can be resolved, were applicable at the relevant market time, or describe a complete and synchronized source dataset.

This document establishes a source-neutral contract for:

1. Calendar Registry;
2. Instrument Specification Registry;
3. Policy Registry;
4. Dataset Manifest and Source Coverage;
5. Source Admission and Synchronization Evidence; and
6. Deterministic Validation Context.

It does not select a market-data vendor, broker calendar, timezone library implementation, or external registry service. Those choices require a separate evidence-based source assessment.

## 2. Normative boundaries

The following rules remain authoritative and MUST NOT be changed by this audit:

- RP-01 requires historical tick-size correctness, valid closed candles, versioned calendar continuity, exact decimal/tick arithmetic, source lineage, and immutable revisions.
- RP-01 availability bases remain exactly `OBSERVED_RECEIPT`, `SIMULATED_BAR_CLOSE`, and `UNKNOWN`. These meanings are not interchangeable.
- RP-02, RP-04, and RP-05 selector policies remain independent. This document does not define selector thresholds, tie-breaks, fallbacks, or candidate ranking beyond their existing canonical contracts.
- RP-06 requires immutable as-known and corrected-dataset lineages, no backdating, exact dependency propagation, and fail-closed behavior when source history is incomplete or unavailable.
- Phase 4E validates recorded cross-record consistency; Phase 4F validates canonical event identity. Neither independently proves market-data completeness or RP-01..RP-06 domain truth.
- A schema reference is not proof that the referenced registry artifact exists or resolves.

If any required artifact or evidence cannot be resolved at the evaluation cutoff, the affected validation result MUST be `BLOCKED` or ineligible under the applicable canonical rule. It MUST NOT silently substitute a current value, local machine setting, inferred calendar, or default policy.

## 3. Architecture decision: immutable evidence registries

The baseline architecture is an immutable, content-addressed evidence layer. Registry records are append-only, versioned, and resolved by exact identifiers and hashes. Corrections create new versions or artifacts; they never rewrite the historical artifact that an earlier event or replay used.

The registries are logically separate even if a later implementation stores them in one database or repository.

### 3.1 Calendar Registry

A Calendar Registry artifact MUST resolve at least:

- stable `calendar_id` and immutable `calendar_version`;
- canonical timezone identifier;
- timezone-rule database/provider name and exact version used to resolve UTC offsets and DST transitions;
- session schedule and session-label definitions, including explicit UTC/local-time interpretation;
- holiday and exceptional-closure rules, with provenance and effective dates;
- expected market/bar schedule for the applicable instrument or instrument class and timeframe;
- applicability scope, including venue/feed/instrument/session where relevant;
- effective-from and effective-to bounds, with unambiguous boundary semantics;
- canonical serialized content hash;
- source/provenance references and publication/recorded timestamps.

The registry must distinguish:
1. a scheduled trading interval;
2. a scheduled closure (weekend, holiday, or session break);
3. an exceptional unscheduled closure, if authoritative evidence exists; and
4. an expected bar for which source data is missing.

A scheduled closure is not a missing candle. A missing expected bar is not an empty market and cannot be silently treated as a valid closure.

Calendar versions must be immutable. A later correction to a holiday/session rule creates a new version and a new corrected evaluation lineage where historical results are recomputed. It must not alter an earlier as-known evaluation.

**Open source decision:** The canonical timezone/DST rule source and market-specific session/holiday source have not yet been selected. A timezone database alone does not define broker-specific trading sessions or holidays. The registry contract therefore separates timezone-rule provenance from market-calendar provenance.

### 3.2 Instrument Specification Registry

An Instrument Specification artifact MUST resolve at least:

- canonical `instrument_id` (display symbol is not identity);
- immutable `specification_version`;
- exact canonical-decimal `tick_size` required by RP-01;
- effective-from and effective-to market-time bounds;
- applicable venue/feed or instrument scope where specifications differ;
- canonical content hash;
- provenance/source reference and recorded/availability metadata.

The applicable specification is selected by the candle's market-time identity and the declared instrument/source scope, not by the machine's current terminal configuration.

For RP-01, `tick_size` is the minimum required specification field. Additional execution fields such as contract size, volume step, stop distance, or swap rules are outside this RP-01 registry baseline and must not be added merely because MT5 exposes them. They may be specified in a separate execution-instrument contract if and when execution engineering requires them.

Overlapping effective intervals for the same instrument and applicability scope are invalid unless an explicit, versioned precedence rule is separately approved. No implicit latest-version-wins behavior is allowed.

### 3.3 Policy Registry

A Policy Registry artifact MUST resolve:

- stable `policy_id`;
- immutable `policy_version`;
- explicit policy family/type;
- canonical policy body and content hash;
- applicable instrument/timeframe/domain scope;
- effective interval and authority/approval provenance;
- any exact dependencies on other policy artifacts.

Policy families remain distinct. In particular:
- break-reference selector;
- protected-level selector;
- continuation selector;
- structural transition policy;
- observability-floor policy;
- source admission policy;
- freshness policy;
- availability-assumption policy;
- consumer eligibility policy;
- source revision selection policy.

A policy reference that resolves only to an ID/version label without the exact policy body or content hash is insufficient for independent deterministic recomputation.

No numeric TTL, selector fallback, discretionary tie-break, or new strategy predicate is introduced by this registry contract.

### 3.4 Dataset Manifest and Source Coverage

A Dataset Manifest is an immutable statement of the exact source-data universe available to a declared evaluation or replay. A `dataset_lineage_id` alone is not a completeness proof.

Each manifest MUST identify:

- immutable manifest ID/version and canonical content hash;
- dataset/replay lineage ID and parent lineage where applicable;
- source/feed identity and source-adapter/version;
- canonical instrument identity and requested timeframe set;
- exact market-time coverage interval, with explicit inclusive/exclusive boundary semantics;
- exact evaluation/ingestion cutoff and availability basis rules;
- exact calendar artifact ID/version/hash;
- exact instrument-specification artifact IDs/versions/hashes applicable across the interval;
- exact source revision selection policy ID/version/hash;
- source candle revision identities included in the dataset, or an immutable content-addressed index from which that set can be reproduced;
- expected bar slots derived from the applicable calendar;
- coverage accounting for every expected slot;
- known missing ranges, quarantined conflicts, late arrivals, unresolved corrections, and synchronization status;
- source-history synchronization evidence and acquisition timestamps;
- correction set and parent-manifest relationship for corrected datasets;
- deterministic manifest hash and canonicalization recipe.

Every expected market bar slot in the declared scope MUST be accounted for as one of:
1. an admitted, resolvable source candle revision;
2. an authoritative scheduled closure/no-bar interval;
3. an explicitly evidenced exceptional closure; or
4. a missing, unavailable, quarantined, or unresolved slot.

Only the first three categories can be considered accounted coverage, and category 3 requires authoritative closure evidence. Any unresolved expected slot that can affect the invariant under evaluation prevents a completeness claim for that scope.

Completeness is always scoped. A manifest may be complete for one instrument, timeframe, source, and interval while incomplete for another. A validator must not infer global completeness from a local coverage result.

A corrected dataset receives a new lineage and manifest. The original as-known manifest remains immutable.

### 3.5 Source Admission and Synchronization Evidence

Source ingestion must distinguish raw acquisition observations from admitted canonical source revisions.

The admission record/evidence must establish, as supported by the source adapter:

- which source/feed and terminal/account/server context produced the observation;
- exact instrument/timeframe/bar identity;
- acquisition and observed-receipt timestamps, if genuinely available;
- whether the source explicitly identifies the bar as final/closed, or which approved source-specific rule establishes finality;
- source history synchronization/readiness state at acquisition;
- whether history was partial, unavailable, still downloading, revised, or conflicted;
- exact raw observation/content hash and adapter version;
- the admission decision and reason codes.

A candle's `bar_close_time` is a market-time boundary, not proof that the provider had delivered a final bar by that time. An `OBSERVED_RECEIPT` timestamp proves receipt only to the extent that the acquisition path actually observed and recorded it; it does not automatically prove provider finality.

If the source cannot provide adequate finality evidence, the admission policy must explicitly classify the limitation. The validator must fail closed for confirmed-event use rather than invent an `is_closed` value.

An unsynchronized, partial, unavailable, or conflicting history state is not an empty dataset. It blocks dependent qualification until acquisition/reconciliation establishes a complete, assessable scope. Reconnection alone is not proof of successful synchronization.

### 3.6 Deterministic Validation Context

Before any RP specialist validator runs, a read-only Validation Context Resolver must construct an immutable context from exact references.

It must resolve:
- dataset manifest and exact coverage scope;
- source/feed and source revision identities;
- calendar, timezone/DST, and instrument specification artifacts applicable to each candle;
- exact policy artifacts and versions;
- source admission/finality and synchronization evidence;
- event/replay lineage and evaluation cutoff;
- corrections and dependency/invalidation records effective by that cutoff;
- exact canonical decimal and tick-size representation.

The resolver must return explicit resolution states, such as `RESOLVED`, `MISSING`, `AMBIGUOUS`, `OUT_OF_EFFECTIVE_RANGE`, `HASH_MISMATCH`, and `INCOMPLETE_COVERAGE`. It must never silently choose one of multiple matching artifacts.

Specialist validators consume the resolved context; they do not independently query live MT5 state, local PC timezone, current broker settings, or mutable external endpoints during a historical replay.

## 4. Evidence sufficiency audit

| Area | Current evidence | Disposition | Required next action |
|---|---|---|---|
| Calendar Registry | Calendar ID/version reference exists; authoritative calendar artifact, timezone/DST provenance, session/holiday schedule and applicability are not established. | BLOCKED | Define registry artifact and source-selection assessment; keep calendar-dependent validation blocked. |
| Instrument Specification Registry | Specification version and tick size are represented in source payload; immutable historical registry, effective interval, applicability and content hash resolution are not established. | PARTIAL / BLOCKED FOR HISTORICAL RESOLUTION | Define exact immutable artifact and resolver; avoid redundant payload fields until external-vs-embedded resolution is decided. |
| Policy Registry | Policy ID/version references exist; canonical policy body, hash, scope and effective interval are not demonstrated. | PARTIAL | Define policy artifact and distinct policy families; preserve all canonical policy decisions. |
| Dataset Manifest | Dataset lineage ID exists; no complete expected-slot accounting, manifest hash, source coverage proof or synchronization evidence is established. | EVIDENCE GAP | Define manifest and coverage accounting before Swing/selector recomputation. |
| Source finality/admission | Bar open/close and conditional receipt metadata exist; provider finality and source synchronization proof are not established. | EVIDENCE GAP | Define source-adapter-specific admission evidence; do not add a generic `is_closed` flag as a substitute. |
| Selector candidate set | No dedicated candidate-set event exists. Complete dataset plus immutable policies may permit deterministic recomputation. | CONDITIONAL | Do not add candidate-set events yet; test reproducibility from a complete manifest and fail closed if completeness cannot be proven. |
| ProtectedLevel identity | Typed ID and references exist; canonical object resolution or deterministic derivation is not yet proven. | PARTIAL / UNRESOLVED | Specify identity derivation/resolution after registry and dataset context are defined. |
| C1/C2 qualification | Legacy ModelQualification exists, but it is not a typed DomainEventRecord with a fully closed evidence lineage. | PARTIAL | Define a separate qualification contract/adapter after H1 snapshot and MSS evidence resolution is settled; preserve legacy compatibility. |

## 5. Selector candidate-set decision

A dedicated selector candidate-set event is NOT introduced in this phase.

Default design: recompute the complete eligible candidate set deterministically from:
- a complete, immutable Dataset Manifest;
- all source revisions admitted for the declared scope;
- exact point-in-time cutoff and availability rules;
- resolved lifecycle, freshness, correction and invalidation state;
- the exact immutable selector policy artifact.

The recomputation must be permutation-invariant with respect to event delivery/storage order. It must use canonical market-time ordering and the exact RP selector semantics.

This decision is conditional: if the manifest cannot prove the complete candidate universe, the selector result is BLOCKED. A future candidate-set artifact may be proposed only if a concrete reproducibility or auditability gap remains after the manifest-based implementation is tested.

## 6. ProtectedLevel identity decision

No new `PROTECTED_LEVEL_SELECTED` event is added yet.

The next contract must determine whether a ProtectedLevel is:
1. a deterministic derived object whose identity is computed from the exact source Swing identity, level side/price, selector policy artifact, selection cutoff and applicable protection epoch; or
2. an independently persisted immutable domain record.

The choice must preserve RP-04/RP-05 epoch semantics and must make it possible to resolve an `active_protected_level_id` to one exact, reproducible object. Until that mapping is specified, ProtectedLevel-dependent semantic validation remains blocked.

## 7. C1/C2 qualification boundary

The existing legacy `ModelQualification` branch must remain compatible. It must not be silently reinterpreted as a fully lineage-closed RP-07 domain event.

A later qualification contract must bind, at minimum, the exact setup/model identity, direction, cutoff, H1 StructuralTransitionSnapshot, required Model B/displacement/FVG evidence, and—only for C2—the exact accepted, direction-matched H1 MSS candidate/role and accepted transition snapshot. C1 keeps MSS optional. H4 remains secondary descriptive context and has no default veto.

The later contract must use typed, resolvable references and preserve the exact RP-03/RP-05 rules. This phase does not add a qualification event to the 16-event domain union.

## 8. MetaTrader 5 as a future source adapter

MetaTrader 5 may be used as a practical historical and forward-data acquisition adapter. It is not itself the canonical registry or proof of data completeness.

A future MT5 adapter may use:
- MQL5 `CopyRates` / `CopyTime` and series synchronization/readiness checks;
- Python MetaTrader 5 package history retrieval where supported by the installed terminal;
- a versioned export script that records symbol, timeframe, requested range, retrieved range, acquisition time, terminal/build and adapter version;
- canonical decimal conversion and immutable content hashes after extraction.

Adapter requirements:
- explicitly identify the source server/feed and broker-specific symbol mapping;
- record requested and actually returned ranges and bar counts;
- distinguish forming/current bars from closed bars using an approved source-specific finality rule;
- detect unavailable, partial, unsynchronized, and revised history;
- never interpret an empty return, `-1`, or not-ready state as proof that no market bars existed;
- preserve original extracted bytes/values and append new observations rather than overwrite prior exports;
- generate a Dataset Manifest with expected-slot coverage accounting;
- avoid fabricating provider receipt timestamps or provider revision IDs that MT5 did not expose.

If MT5 exposes no provider receipt time or immutable provider revision ID for a historical bar, the adapter must record that limitation and use only the approved local observation identity/availability basis. Historical retrieval time is not the same as historical provider receipt time. A historical backfill must not be backdated into `OBSERVED_RECEIPT` at the bar's close time.

The extraction adapter is a future data-ingestion work package, not a prerequisite to finish the source-neutral registry contracts. No MT5 extraction code is introduced by this document.

## 9. Implementation sequence and gates

The following order is mandatory:

1. **5A-2a — Registry artifact contracts:** finalize Calendar, Instrument Specification and Policy Registry schemas/artifact formats, including immutable IDs, hashes, scope and effective-time resolution.
2. **5A-2b — Dataset Manifest contract:** define expected-slot generation, coverage accounting, gaps, source synchronization, revision selection and corrected-lineage behavior.
3. **5A-2c — Source Admission contract:** define source-specific finality, receipt provenance and readiness evidence without assuming all providers expose the same facts.
4. **5A-2d — Validation Context Resolver:** define deterministic resolution, ambiguity handling and fail-closed states.
5. **5A-2e — Evidence reconciliation:** update Phase 5A invariant matrix with exact resolved paths and status changes; fix duplicate invariant IDs and JSON Pointer presentation defects without altering semantics.
6. **5B — RP-01 Source Admission and Swing validator:** only after the preceding evidence contracts can produce a complete, reproducible context for the target source.

MT5 extraction tooling can be developed later as one adapter against the finalized contracts.

Each subphase requires a decision record, schema/contract tests, positive/negative/boundary fixtures, local validation evidence, and a safe local checkout sync immediately after its GitHub commit.

## 10. Explicit exclusions

This audit does not:
- choose a market-data vendor, broker, exchange calendar, timezone library, or holiday provider;
- invent session boundaries or DST behavior;
- invent a provider-finality signal where none exists;
- add `is_closed` as an ungrounded universal field;
- add selector candidate-set events;
- add ProtectedLevel or C1/C2 event types before their identity/evidence contracts are proven;
- alter RP-01 through RP-06 canonical rules;
- implement the specialist validators, MT5 extractor, EA, or trading execution;
- authorize Arena agents, automatic promotion, live trading, or capital allocation.

## 11. Initial disposition

- Calendar Registry: BLOCKED — source selection and artifact contract pending.
- Instrument Specification Registry: PARTIAL — exact immutable historical resolution pending.
- Policy Registry: PARTIAL — canonical policy artifact resolution pending.
- Dataset Manifest / Source Coverage: EVIDENCE GAP — contract pending.
- Source Admission / Candle Finality: EVIDENCE GAP — adapter-specific proof pending.
- Selector candidate-set persistence: DEFERRED — deterministic recomputation is the default.
- ProtectedLevel identity: UNRESOLVED — derived-vs-persisted contract pending.
- C1/C2 qualification event: DEFERRED — preserve legacy branch; define later.
- RP-01 specialist validator: NOT STARTED.
- RP-07 Phase 4E/4F: retain their separately evidenced local PASS status.
- `main`: UNCHANGED.
- Live trading authorization: NOT GRANTED.
