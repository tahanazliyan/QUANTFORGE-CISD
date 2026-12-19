# RP-07 Phase 5B-4 — Cross-Record Semantic Resolver Contract

- Decision Record ID: QF-CISD-RP07-PHASE-5B4-RESOLVER-CONTRACT-001
- Version: 0.1.0
- Status: IMPLEMENTATION AUTHORED — LOCAL VALIDATION PENDING
- Branch: assistant/direct-development
- Date: 2026-11-22
- Depends on: Phase 5B-3 integrated schema/hash validation; Phase 5B-4B Source Event Bundle contract; Phase 5B-4C Model Evidence Lineage contract.

## 1. Purpose and authority boundary

The Cross-Record Semantic Resolver resolves immutable references and validates consistency across registry artifacts, dataset manifests, source revision indexes, coverage ledgers, source observations, source admission assessments, synchronization assessments, Validation Contexts, domain events and ModelQualifications.

It is a deterministic prerequisite gate. It does not replace RP-01 through RP-06 domain specialists, independently prove every trading invariant, authorize a model, grant trading permission or approve execution.

The resolver is read-only. It never repairs, mutates, selects a fallback reference, infers missing timestamps, or rewrites source records.

## 2. Input bundle v1.0.0

The input is one JSON object with:
- bundle_id, bundle_version and generated_at;
- registry_artifacts;
- dataset_manifests;
- source_revision_indexes;
- coverage_ledgers;
- source_observations;
- source_capability_profiles;
- source_admission_assessments;
- source_synchronization_assessments;
- validation_context_requests;
- validation_contexts;
- domain_events;
- model_qualifications;
- cisd_events, sweep_events, displacement_evidence, fvg_events and htf_bias_snapshots;
- contract_artifacts.

All collections are mandatory arrays, including empty arrays. Unknown top-level members are rejected. Only bundle_version 1.0.0 is supported. A malformed collection is normalized to an empty in-memory array after recording a bundle error so validation fails closed without crashing.

## 3. Deterministic execution stages

1. Envelope, collection and schema validation.
2. Immutable record hash verification and event identity verification.
3. Phase 4E semantic and dependency validation of domain events.
4. Exact immutable-key indexing; conflicting identities are excluded from resolution.
5. Registry, Dataset Manifest, Revision Index and Coverage Ledger resolution.
6. Source Observation, Source Admission, Source Synchronization, availability and finality checks.
7. Validation Context request, scope, registry/policy/contract component and source-bundle resolution.
8. ProtectedLevel exact Swing alias, pending UNKNOWN snapshot and MSS candidate/accepted lineage checks.
9. BOS directional continuity, protection update epoch and one-time ConsumptionRecorded checks.
10. Model A/B/C1/C2 qualification evidence gates.
11. Deterministic report assembly and status calculation.

A reference resolves only by its exact typed identifier, immutable version where applicable, and exact content hash where the reference contract requires one. The resolver never substitutes an implicit latest artifact.

## 4. Source Event Bundle and Contract Artifact

Phase 5B-4B defines SOURCE_EVENT_BUNDLE v1.0.0 as a JCS/SHA-256 projection over the exact domain-event and strategy-evidence arrays. Array order is canonicalized; exact duplicate records are idempotent; conflicting immutable identities are findings. generated_at and unrelated registry/context records are outside this projection.

ContractArtifact stores exact UTF-8 content and its raw SHA-256. MARKDOWN, TEXT and strict JSON are supported. Duplicate JSON object members are rejected. Contract references resolve by exact contract_id, contract_version and raw content hash.

## 5. Validation Context readiness

A Context Request is immutable and must be consumed by exactly one sealed Validation Context. The executing resolver version must match the request/context version.

A READY Context requires:
- exact Manifest identity, lineage, replay mode, cutoff and requested scopes;
- exact registry set and all required policy references, including policies referenced by source admissions;
- exact source revision index and coverage ledger references;
- exact selected-revision admission and synchronization evidence sets;
- a valid source-event bundle hash where a bundle is requested;
- exact required ContractArtifact references;
- a non-empty component-resolution set, with every pinned Manifest, Registry, Policy, Index, Ledger, Admission, Synchronization, RP-06 and Contract reference represented by a RESOLVED component;
- all expected slots and non-trading intervals accounted for, with no unresolved coverage.

A declared READY status is never trusted. The resolver recomputes readiness. Incomplete coverage is INCOMPLETE; unresolved prerequisites are BLOCKED; integrity contradictions are INVALID. Each Context status is computed from findings in that Context's exact dependency closure; unrelated record findings remain in the global report but cannot poison an independent Context. Unscoped bundle-wide schema/hash/identity prerequisites remain relevant to every Context.

## 6. Protected Structure and event lineage

- ProtectedLevelId is the exact string alias of the referenced SwingId.
- BULLISH protection resolves to SwingLow; BEARISH protection resolves to SwingHigh.
- Active protection must match the exact instrument, timeframe, dataset lineage, availability cutoff and protection epoch. Protected Swing pivot and confirmation times must both be at or before the evaluation cutoff.
- UNKNOWN pending snapshots cannot expose active ProtectedLevel identity or epochs.
- MSS must reference the exact pre-transition snapshot, active protected Swing, protection epoch, StructuralBreak event and break-candle revision.
- MSS_ROLE_ACCEPTED must resolve its exact MSS candidate and exact REVERSAL transition snapshot; the accepted snapshot must link to the exact pre-snapshot and controlling break. The StructuralBreak candle must close strictly after the Protected Swing confirmation and no later than the MSS cutoff.
- BOS preserves direction and directional_state_epoch_id. Its pre-snapshot controlling StructuralBreak must resolve exactly; the continuation Swing pivot must be strictly after that controlling break close, and the BOS break candle must close strictly after the continuation Swing confirmation. A protection update must use a Swing pivot strictly after the continuation pivot and confirmed strictly before the BOS break close, replace the exact active Swing identity and advance protection_epoch_id; no-update/ambiguous outcomes cannot silently change either.
- Every emitted STRUCTURAL_BREAK requires exactly one STRUCTURAL_BREAK_REFERENCE consumption of its exact source Swing; every BOS_ROLE requires exactly one CONTINUATION_BOS consumption of its exact continuation Swing; every MSS_CANDIDATE requires exactly one PROTECTED_LEVEL_REVERSAL consumption of its exact pre-snapshot active ProtectedLevel. MSS_ROLE_ACCEPTED resolves its exact candidate and reversal snapshot but does not own protected-level consumption. Consumer family, object identity, lineage, event time and applicable epoch must agree. Duplicate keys include dataset lineage; raw break-reference consumption has no state epoch, BOS uses directional_state_epoch_id, and protected-level reversal uses protection_epoch_id.

Domain-event policy references use the compact primary PolicyReference (exact policy_id + policy_version). The resolver resolves the immutable Policy Registry artifact and enforces purpose-specific families: STRUCTURAL_BREAK_REFERENCE → BREAK_REFERENCE_SELECTOR, CONTINUATION_BOS → CONTINUATION_SELECTOR, PROTECTED_LEVEL_REVERSAL → PROTECTED_LEVEL_SELECTOR. MSS candidate and BOS role policies are separately required to belong to PROTECTED_LEVEL_SELECTOR and CONTINUATION_SELECTOR, respectively. A ConsumptionRecorded fact cannot become available before its exact consumer. For raw StructuralBreak references, event_time is the market candle close and late observed availability is allowed without backdating; BOS and MSS-candidate consumption facts must be available by their exact evaluation cutoff.

The resolver checks referential and temporal consistency; RP-04/RP-05 specialists remain responsible for proving anchor selection, continuation eligibility, strengthening and the full normative geometry.

## 7. ModelQualification gates

For decision QUALIFIED:
- exact Manifest, Validation Context and MODEL_QUALIFICATION Policy must resolve;
- the immutable Context Request must pin exactly one SOURCE_EVENT_BUNDLE v1.0.0 reference; its exact ID/version/hash must resolve before a QUALIFIED decision can be verified;
- the independently recomputed Context must be READY;
- lineage, replay mode and evaluation cutoff must match;
- every required strategy evidence record must have matching dataset_lineage_id, canonical instrument_id, in-scope timeframe and availability no later than both evaluation_time and cutoff;
- all evidence must agree on instrument and descriptive symbol where present;
- Model A requires CISD only;
- Model B requires Sweep + CISD, with sweep direction mapped to the qualification direction;
- C1 requires Model B evidence plus qualified Displacement, ACTIVE FVG and aligned eligible H1 confirmed-market-structure Bias;
- C2 requires all C1 evidence plus the exact EventEnvelope.event_id of MSS_ROLE_ACCEPTED; its pre/post transition snapshots must be H1 and the H1 Bias must project the exact accepted_transition_snapshot_id;
- optional MSS supplied to C1 must pass the same exact accepted-role linkage. A mismatched optional reference cannot be ignored.

H4 remains descriptive and cannot replace or veto the H1 gate. A candidate, raw break, BOS role or unrelated MSS event cannot satisfy C2.

Legacy evidence records remain schema-readable but cannot support QUALIFIED if required lineage or canonical instrument fields are absent.

## 8. Status model

- CROSS_RECORD_VALIDATION_PASSED: no errors or blockers.
- CROSS_RECORD_VALIDATION_BLOCKED: one or more unresolved prerequisites/blockers and no integrity errors.
- CROSS_RECORD_VALIDATION_FAILED: one or more integrity/schema/semantic errors.

Per-context status is independently recomputed as VALIDATION_CONTEXT_READY, VALIDATION_CONTEXT_INCOMPLETE, VALIDATION_CONTEXT_BLOCKED or VALIDATION_CONTEXT_INVALID. Per-qualification status is VERIFIED, FAILED, BLOCKED, NOT_QUALIFIED or LEGACY_UNVERIFIED.

No status is an execution authorization.

## 9. Implementation and test assets

- tools/cisd-validation/cross_record_resolver.py
- tools/cisd-validation/build_cross_record_ready_smoke_bundle.py
- tools/cisd-validation/cross_record_blocked_smoke_bundle.json
- tools/cisd-validation/test_cross_record_resolver.py
- docs/04_SCHEMAS/RP07_PHASE_5B4D_CONSUMPTION_LIFECYCLE_AND_TEMPORAL_CONFORMANCE.md
- docs/04_SCHEMAS/RP07_PHASE_5B4E_CONTEXT_FINDING_SCOPE_AND_STATUS_ISOLATION.md
- docs/04_SCHEMAS/RP07_PHASE_5B4F_QUALIFICATION_TIME_AND_SCOPE_CONFORMANCE.md
- docs/04_SCHEMAS/RP07_PHASE_5B4G_CONTEXT_EVENT_CLOSURE_AND_BUNDLE_PINNING.md
- tools/local-validation/Run-Phase5B4ValidationWithClipboard.ps1
- tools/local-validation/Update-HermesControlCenter-Phase5B4.ps1

The positive smoke builder creates:
- a fully linked READY Validation Context;
- a Model A QUALIFIED evidence path;
- a Model B QUALIFIED evidence path.

The blocked smoke bundle verifies that an empty bundle cannot pass vacuously. The authored resolver suite contains 63 discoverable unit tests, including source-bundle/contract hashes, exact ProtectedLevel and MSS lineage, H1 projection, purpose-specific consumption lifecycle, replay-lineage isolation, delayed raw-break availability and source-Swing polarity, dependency-scoped Context status, source-event bundle dependency closure, qualification temporal ordering/requested-scope gates, C1/C2 evidence gates and adversarial fail-closed cases. The PowerShell runner requires the exact test count so undiscovered tests cannot be mistaken for a passing suite.

The Phase 5B4 runner first re-runs the complete Phase 5B3 prerequisite chain, then executes the cross-record unit suite, positive Context/Model A/Model B smoke bundles and the expected-blocked empty bundle. ProtectedLevel and BOS/Consumption event-plane findings are evaluated before Context status is finalized. Context dependency closure includes payload-level structural IDs and array-valued event references, not only EventEnvelope.event_id.

## 10. Explicit exclusions and next phase

This implementation does not yet prove full RP-01 Swing geometry, RP-02/03/04/05 selectors and transition authority, RP-06 correction/replay/freshness semantics beyond referenced evidence consistency, MQL5 adapter correctness, MetaEditor compilation, Strategy Tester results, broker execution, profitability or live-trading readiness.

After local validation, remaining work includes adversarial negative end-to-end bundles, full C1/C2 positive qualification fixtures, deeper RP-01..RP-06 specialist conformance and performance/complexity review. No specialist may promote an event until its own invariant traceability and proof requirements are implemented and independently tested.
