# RP-07 Phase 5B-4E — Context Finding Scope and Status Isolation

- Decision Record ID: QF-CISD-RP07-PHASE-5B4E-CONTEXT-FINDING-SCOPE-001
- Version: 0.1.0
- Status: ADDITIVE RESOLVER CONFORMANCE DECISION / IMPLEMENTATION AUTHORED / LOCAL VALIDATION PENDING
- Branch: assistant/direct-development
- Date: 2026-11-22
- Authority: Phase 5A-2D Validation Context Resolver Contract; Phase 5B-4A Cross-Record Resolver Design
- Dependencies: Phase 5B-4B source bundle and contract artifact resolution; Phase 5B-4C model evidence lineage; Phase 5B-4D consumption lifecycle

## 1. Problem

A bundle may contain more than one sealed Validation Context. The prior implementation recomputed every context's status using all ERROR and BLOCKER findings accumulated across the entire bundle.

That made an unrelated invalid record or an unrelated context capable of changing a valid context from READY to INVALID/BLOCKED. It also made context status depend on records outside that context's declared dependency closure.

The overall bundle report is intentionally global; an unrelated integrity error may still make the overall report FAILED. A context's own resolver status, however, must be based on its own dependencies.

## 2. Normative status scope

For each Validation Context, the resolver computes a dependency identifier set from:

- the exact Context and its immutable Context Request;
- the exact Dataset Manifest;
- the Context's registry, policy, revision-index, coverage-ledger, admission, synchronization, RP-06 and contract references;
- the exact Replay Manifest reference, where present;
- the complete source-event bundle(s) explicitly referenced by that request, including all six arrays in the SOURCE_EVENT_BUNDLE v1.0.0 projection.

The resolver recursively collects recognized typed record-reference IDs from those immutable inputs, including payload-level transition snapshot IDs, ProtectedLevel/Swing aliases, break and consumer event IDs, consumed-object IDs, candle revision IDs, strategy evidence IDs and array-valued event references. Labels such as component_id and scope attributes such as instrument_id or dataset_lineage_id are not treated as record identities. A finding is relevant to the Context if at least one of the following holds:

1. It was emitted while validating this exact Context.
2. Its record_id belongs to the Context's dependency identifier set.
3. It is an unscoped bundle-wide prerequisite failure (BUNDLE, SCHEMA, HASH, IDENTITY, INDEX or Phase 4E prerequisite integrity).

Findings on unrelated records are excluded from that Context's status calculation. They remain in the global report and continue to affect overall_status. The resolver must execute ProtectedLevel, MSS, BOS and Consumption cross-record checks before finalizing Context status; findings from those event-plane stages are included whenever their records belong to the Context's exact source-event dependency closure.

## 3. Status derivation

The Context status is derived only from relevant findings and its own scope/component outcomes:

- VALIDATION_CONTEXT_INVALID: at least one relevant integrity ERROR exists.
- VALIDATION_CONTEXT_BLOCKED: at least one relevant BLOCKER exists, or a non-resolvable required component prevents evaluation.
- VALIDATION_CONTEXT_INCOMPLETE: all dependencies are structurally resolvable, but one or more required scope/coverage outcomes are explicitly incomplete.
- VALIDATION_CONTEXT_READY: all exact dependencies resolve and no relevant ERROR, BLOCKER or incomplete-scope condition remains.

A missing Context Request or Dataset Manifest produces an explicit VALIDATION_CONTEXT_BLOCKED result entry; the resolver must not silently omit that Context from context_results.

## 4. Global versus per-context outcome

These are intentionally separate dimensions:

- context_results[n].resolver_status is dependency-scoped.
- overall_status is bundle-scoped and still fails when any bundle finding has ERROR or BLOCKER severity.
- A valid Context may therefore remain READY while the overall bundle is FAILED because another, unrelated record is invalid.
- A ModelQualification may use only a Context whose own resolver status is READY. A global failure still prevents the submitted bundle from being accepted as a clean integrated result.

This avoids cross-context contamination without weakening fail-closed bundle integrity.

## 5. Deterministic tests

The Phase 5B-4 suite includes both directions of the scoping rule:

1. An unrelated ERROR finding must not poison a valid READY Context.
2. An ERROR finding on the exact referenced Dataset Manifest must make that Context INVALID.

The suite currently contains 63 discoverable unit tests. The local PowerShell runner enforces the exact expected count, in addition to checking the unittest exit code and success marker.

## 6. Acceptance boundary

This is a resolver status-scoping contract and implementation decision. Its tests are authored but not yet executed on the user's Windows environment.

It does not change the global report's fail-closed behavior, approve incomplete data, relax registry/hash/lineage rules, or establish complete RP-01..RP-06 specialist conformance. Phase 5B-4 remains NOT LOCALLY VALIDATED until the integrated Windows runner passes and its report is reviewed.
