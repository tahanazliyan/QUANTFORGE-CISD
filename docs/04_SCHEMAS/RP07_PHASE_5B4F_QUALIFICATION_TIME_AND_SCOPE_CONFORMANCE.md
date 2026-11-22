# RP-07 Phase 5B-4F — Qualification Time and Scope Conformance

- Decision Record ID: QF-CISD-RP07-PHASE-5B4F-QUALIFICATION-TIME-SCOPE-001
- Version: 0.1.0
- Status: ADDITIVE RESOLVER CONFORMANCE DECISION / IMPLEMENTATION AUTHORED / LOCAL VALIDATION PENDING
- Branch: assistant/direct-development
- Date: 2026-11-22
- Authority: Phase 5B-2 ModelQualification and C1/C2 Evidence Contract; Phase 5B-4C Model Evidence Lineage and H1 Projection
- Dependencies: Phase 5B-4A Cross-Record Resolver Design; Phase 5B-4B Context/manifest resolution; Phase 5B-4C model evidence lineage

## 1. Temporal dimensions are distinct

The resolver must not collapse these three timestamps into one boundary:

- evaluation_cutoff: the latest knowledge/availability time permitted for evidence inputs.
- evaluation_time: when the qualification computation is performed and completed.
- availability_time: when the completed ModelQualification decision becomes available to downstream consumers.

The cutoff constrains evidence. It is not a deadline by which the evaluation or its resulting decision must already be published.

## 2. Required ordering

For a qualified ModelQualification:

1. Every referenced evidence record must have a valid availability_time no later than evaluation_cutoff.
2. Every referenced evidence record must also be available no later than evaluation_time.
3. evaluation_time may be later than evaluation_cutoff.
4. The ModelQualification decision availability_time must be greater than or equal to evaluation_time.
5. Decision availability_time may therefore be later than evaluation_cutoff.
6. A decision availability_time earlier than evaluation_time is invalid.

This preserves point-in-time evidence admission while allowing realistic computation and publication latency.

## 3. Strategy evidence scope

The resolver binds each CISD, Sweep, Displacement and FVG record to the exact Validation Context requested scopes as well as the Dataset Manifest:

- Canonical instrument and timeframe must be covered by both the manifest and the requested context.
- Where a record does not identify a source feed directly, it must resolve to one unambiguous requested source/scope.
- CISD confirmation_time must lie inside the requested scope's half-open market-time interval.
- Both Sweep penetration_time and reclaim_time must lie inside the same requested scope interval.
- Displacement and FVG records must match the requested instrument/timeframe; their legacy evidence contracts do not expose an equivalent event market-time field.
- The LTF CISD, Sweep, Displacement and FVG evidence used by one qualification must share one compatible setup timeframe.
- H1 Bias and H1 MSS are separate structural roles and are not added to the LTF timeframe set.

If an evidence record maps to no requested scope, multiple requested scopes, or a different LTF timeframe, qualification fails closed.

## 4. H1 structural bias scope

C1/C2 qualification requires the H1 bias snapshot to:

- identify the same dataset lineage and canonical instrument;
- have timeframe H1;
- be covered by the exact Dataset Manifest;
- have an explicit, unambiguous H1 requested scope in the Validation Context;
- have as_of_time inside that requested H1 scope's half-open interval;
- have availability_time and as_of_time no later than both evaluation_cutoff and evaluation_time;
- resolve to the exact H1 StructuralTransitionSnapshot with matching direction and instrument.

H4 remains descriptive only and does not replace or veto the mandatory H1 gate.

For C2, the exact accepted H1 MSS event must also be available no later than both cutoff and evaluation_time, and its accepted transition snapshot must be the exact H1 projection used by the qualification.

## 5. Fail-closed diagnostics

The resolver distinguishes:
- invalid qualification timestamps;
- decision availability preceding evaluation completion;
- evidence unavailable by cutoff or evaluation;
- evidence outside manifest scope;
- evidence outside requested scope;
- evidence market time outside the requested interval;
- ambiguous requested source/scope;
- inconsistent LTF evidence timeframe;
- H1 bias missing from manifest or requested H1 scope;
- H1 bias as_of_time outside the requested interval.

A later decision availability is not itself a cutoff violation.

## 6. Deterministic tests and acceptance boundary

The Phase 5B-4 suite currently contains 63 discoverable unit tests. Added cases cover:
- evaluation and decision availability after cutoff while all evidence remains available by cutoff;
- rejection when decision availability precedes evaluation completion;
- mixed LTF evidence timeframes;
- evidence outside requested scope;
- CISD confirmation time outside the requested interval;
- H1 bias without a requested H1 scope;
- positive C1 qualification without optional MSS;
- positive C2 qualification with the exact accepted H1 MSS event and transition projection;
- rejection of empty/wrong-type optional C1 MSS and missing C2 MSS.

The tests are authored but have not yet been executed on the user's Windows environment. Phase 5B-4 remains NOT LOCALLY VALIDATED until the integrated Windows runner passes and its report is reviewed.

This decision does not approve any trading model, change RP-01..RP-06 semantics, infer missing market timestamps, or permit H1/H4 majority voting.
