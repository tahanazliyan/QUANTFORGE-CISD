# RP-07 Phase 5B6 — RP-01 Source Evidence & Swing Implementation (Increment 1)

- Decision/Implementation ID: QF-CISD-RP07-PHASE-5B6-RP01-001
- Version: 0.1.0
- Status: IMPLEMENTATION AUTHORED / TARGET-WINDOWS VALIDATION PENDING
- Branch: assistant/direct-development
- Date: 2026-11-22
- Normative authority:
  - `docs/04_SCHEMAS/SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md`
  - `docs/04_SCHEMAS/SWING_CONFIRMATION_CONTRACT.md`
  - `docs/04_SCHEMAS/RP07_PHASE_5A2A_IMMUTABLE_REGISTRY_ARTIFACT_CONTRACTS.md`
  - `docs/04_SCHEMAS/RP07_PHASE_5A2B_DATASET_MANIFEST_AND_SOURCE_COVERAGE_CONTRACT.md`
  - `docs/04_SCHEMAS/RP07_PHASE_5A2C_SOURCE_ADMISSION_AND_FINALITY_CONTRACT.md`
  - `docs/04_SCHEMAS/RP07_PHASE_5A2D_VALIDATION_CONTEXT_RESOLVER_CONTRACT.md`

## 1. Purpose

Implement the first source-neutral RP-01 specialist increment without selecting a vendor, inventing provider finality, or treating the presence of a candle payload as proof of admission. The increment provides deterministic local logic for source-evidence preflight and the approved 3-left / pivot / 3-right Swing geometry.

This is an implementation increment, not RP-01 acceptance. The specialist remains incomplete until the outstanding policy, provenance, registry, calendar, synchronization, correction and target-environment gates pass.

## 2. Files

- `tools/cisd-validation/rp01_source_swing.py`
- `tools/cisd-validation/test_rp01_source_swing.py`
- `tools/local-validation/Run-Phase5B_RP01SourceSwingValidationWithClipboard.ps1`

The runner writes:
`%LOCALAPPDATA%\QUANTFORGE-CISD\validation\RP07-Phase5B-RP01\RP07_Phase5B_RP01_SourceSwing_Latest.txt`

## 3. Implemented behavior

### 3.1 Source admission evidence preflight

The preflight requires:
- exact observation-to-candle identity and matching feed/instrument/timeframe;
- syntactically valid raw payload SHA-256 reference;
- resolved source capability profile and SOURCE_ADMISSION policy;
- exact resolved Calendar and historical Instrument Specification;
- market-bar closure outcome CLOSED;
- finality class PROVIDER_EXPLICIT_FINALITY or APPROVED_ADAPTER_RULE, present in the capability profile, with FINALITY_ESTABLISHED;
- valid availability basis;
- OBSERVED_RECEIPT bound to actual observation receipt and clock provenance;
- SIMULATED_BAR_CLOSE bound to a resolved AVAILABILITY_ASSUMPTION policy;
- UNKNOWN availability rejected for point-in-time use;
- explicit synchronization requirement, and READY_FOR_SCOPE when required;
- availability no later than evaluation cutoff;
- a caller-supplied exact policy decision of ALLOW.

Any missing or contradictory required fact fails closed. The function does not create a positive admission decision from elapsed time, repeated OHLC, filesystem timestamps, or generic terminal synchronization flags.

### 3.2 Candle integrity and historical specifications

Each candle is checked for:
- required source revision identity and content-hash shape;
- exact source feed, canonical instrument and timeframe scope;
- exact per-revision immutable Calendar reference and expected bar open/close boundaries;
- exact per-revision Instrument Specification version and tick size;
- canonical decimal strings parsed with `Decimal`, never binary float;
- finite OHLC and the envelope `High >= max(Open, Close)`, `Low <= min(Open, Close)`, `High >= Low`;
- exact modulo alignment to the historical tick size;
- valid UTC bar boundaries and unique revision IDs.

Calendar and Instrument Specification are resolved per source revision. This intentionally avoids applying one current specification or calendar version to every historical candle in the seven-bar window.

### 3.3 Swing geometry

The evaluator requires exactly seven actual source revisions, sorted in strict market-time order:
- indexes 0–2: left confirmation bars;
- index 3: candidate pivot;
- indexes 4–6: right confirmation bars.

It requires:
- unique revision IDs;
- one source feed, instrument, timeframe, source lineage and dataset lineage;
- an exact expected open/close slot for each revision from the resolved Calendar artifacts;
- an exact ADMITTED decision for every source revision;
- a supported, point-in-time availability basis for every revision;
- no availability or evaluation completion after the cutoff.

SwingHigh and SwingLow are recomputed independently:
- SwingHigh only when the candidate High is strictly greater than all other six High values.
- SwingLow only when the candidate Low is strictly less than all other six Low values.
- A tie rejects only the corresponding pivot type.
- One outside candle may produce two distinct Swing candidates sharing the same source window.
- No intrabar ordering is inferred from OHLC.

Swing availability is the maximum of all seven source availability times, the third-right candle close and the actual evaluation completion time. No backdating is allowed.

## 4. Test inventory

The initial suite contains 26 authored tests:
1. unique strict high and low;
2. high plateau rejects only SwingHigh;
3. low plateau rejects only SwingLow;
4. non-extreme pivot produces no Swing;
5. exact seven-candle cardinality;
6. duplicate source revision rejection;
7. out-of-order market-time rejection;
8. missing expected Calendar open slot;
9. Calendar close-sequence mismatch;
10. mixed source lineage rejection;
11. mixed dataset lineage rejection;
12. mixed instrument rejection;
13. mixed timeframe rejection;
14. invalid OHLC envelope rejection;
15. tick-size misalignment rejection;
16. unresolved Calendar blocking;
17. unresolved historical specification blocking;
18. late evaluation/cutoff blocking;
19. no backdating of simulated availability;
20. dual-pivot identity and shared source window;
21. UNKNOWN availability fail-closed;
22. observation identity/scope mismatch;
23. missing SOURCE_ADMISSION policy decision blocking;
24. capability-profile feed/timeframe scope mismatch blocking;
25. SIMULATED_BAR_CLOSE availability mismatch blocking;
26. observed-receipt time versus event-availability ordering.

These are authored test cases only. Target-Windows execution is pending.

## 5. Explicit limitations

This increment does NOT yet implement:
- SOURCE_ADMISSION policy-body schema/interpreter; the exact policy decision must be supplied by an upstream trusted resolver;
- recomputation/verification of raw payload bytes against raw_payload_hash;
- JCS content-hash verification of SourceObservation, SourceCapabilityProfile, SourceAdmissionAssessment and SourceSynchronizationAssessment records;
- cryptographic verification of Registry artifacts or the full Validation Context;
- provider-specific finality grammar and approved source capability profile;
- full synchronization requested-range reconciliation and expected-slot generation;
- IANA timezone database pinning, DST resolver, holiday/session calendar generator;
- local monotonic revision allocator implementation and competing-revision selection policy;
- append-only correction processing and dependency-closure invalidation;
- actual MT5 or other provider acquisition adapter.

The current `evaluate_source_admission` function is therefore an evidence preflight and must not be represented as a complete source admission validator. The Swing evaluator consumes per-revision ADMITTED decisions and already-resolved immutable evidence supplied by its caller; it does not independently establish those upstream facts.

## 6. Evidence-gap disposition

GAP-01 through GAP-12 remain OPEN. This increment does not resolve:
- provider finality and source capability evidence;
- authoritative feed calendar/timezone history;
- historical tick-size/specification authority;
- complete source coverage and candidate universe;
- policy artifact bodies;
- selection outcome completeness;
- protected-level object resolution;
- pending protection evaluation;
- qualification serialization details;
- complete replay dataset pinning;
- observed receipt clock provenance;
- source synchronization and health coverage.

No source feed, broker, vendor or provider has been selected. No source arbitration or failover policy is invented.

## 7. Next implementation increment

Before claiming RP-01 conformance:
1. define and validate the exact SOURCE_ADMISSION policy-body grammar against the already-decided RP-01 rules;
2. implement JCS/hash verification and typed linking for observations, capability profiles, admission assessments and synchronization assessments;
3. bind all seven revisions to immutable registry artifacts and an independently verified Validation Context;
4. implement deterministic expected-slot/calendar continuity resolution with pinned timezone data;
5. verify source-specific finality and receipt provenance from actual provider/adapter documentation and captured observations;
6. implement revision conflict, correction and affected-window reevaluation tests;
7. add complete positive, negative, boundary, late-arrival, repair and correction fixtures;
8. execute the integrated RP-01 validation on Windows and review the full saved report.

Only after those gates can RP-01 be considered for specialist acceptance. This increment does not authorize RP-02 execution, EA compilation, Strategy Tester, AutoTrading or live trading.
