# RP-07 Phase 5A-2d — Validation Context Resolver Contract

- Decision Record ID: \`QF-CISD-RP07-PHASE-5A2D-CONTEXT-RESOLVER-001\`
- Version: 0.1.0
- Status: CONTRACT BASELINE PROPOSED / IMPLEMENTATION NOT STARTED
- Branch: \`assistant/direct-development\`
- Date: 2026-11-22
- Dependencies: RP-01 through RP-06; Phase 4B/4D/4E/4F; Phase 5A-2a immutable registries; Phase 5A-2b Dataset Manifest; Phase 5A-2c Source Admission

## 1. Purpose

The Validation Context Resolver constructs the exact immutable, read-only evidence context consumed by RP-01 through RP-06 specialist validators.

Its purpose is to prevent each specialist from independently and inconsistently resolving calendars, instrument specifications, policies, source revisions, dataset scope, admission evidence, availability, replay lineage and evaluation cutoff.

The resolver is a deterministic prerequisite layer. It does not determine market structure, select swings, select break references, establish direction, classify BOS/MSS, qualify C1/C2, or authorize trading.

A specialist must receive a complete, explicit context or a deterministic blocked result. It must never silently fill missing context from a live terminal, current registry version, host timezone, default policy, mutable database row or external network lookup.

## 2. Architectural placement

The integrated RP-07 pipeline is:

1. Strict JSON parsing.
2. Draft 2020-12 schema validation.
3. Phase 4F event identity verification.
4. Phase 4E generic cross-record validation.
5. Immutable record/event indexes.
6. **Validation Context Resolver (this contract).**
7. RP-06 admission preflight using the resolved context.
8. RP-01 Source and Swing validation.
9. RP-02 break-reference and structural-break validation.
10. RP-03 structural direction/transition validation.
11. RP-04 protected structure validation.
12. RP-05 continuation/BOS/MSS/consumption validation.
13. RP-06 lifecycle/correction/replay closure.
14. Integrated deterministic report.

The resolver is shared infrastructure, not an alternative RP-06 authority. RP-06 still owns point-in-time eligibility, admission preflight and correction/replay closure semantics. The resolver supplies exact facts and resolution outcomes needed to perform those checks.

A blocked resolver result cannot be upgraded by a downstream specialist. A downstream specialist may report additional independent findings but cannot invent or substitute the missing context.

## 3. Inputs and immutable request

Each resolution request MUST identify:

- unique \`context_request_id\`;
- declared dataset lineage ID;
- exact Dataset Manifest ID/version/content hash;
- exact Replay Manifest event reference when replay is involved;
- replay mode: \`AS_KNOWN_AT_TIME\` or \`CORRECTED_DATASET\`;
- exact evaluation cutoff;
- exact instrument/timeframe/source-feed scope(s);
- requested specialist/consumer profile and required invariant families;
- exact policy references required by the specialist;
- exact contract/schema versions;
- source event bundle/index root hashes;
- requested market-time interval and boundary semantics;
- validation run identity and resolver implementation version.

The request is immutable. Changing scope, cutoff, lineage, replay mode, policy, required evidence or resolver version creates a new request and context identity.

The resolver MUST NOT infer a missing cutoff from current time, a missing lineage from the largest dataset, or a missing scope from the events present in the bundle.

## 4. Resolved context components

A successful context contains immutable references and verified resolution facts for the following components.

### 4.1 Dataset and replay lineage

- Exact Dataset Manifest and content hash.
- Exact dataset lineage ID and lineage mode.
- Exact parent manifest/lineage for corrected datasets.
- Exact Replay Manifest and its input/output lineage relationship, if applicable.
- Exact cutoff and availability interpretation.
- Proof that the event bundle and all referenced source revisions belong to the declared lineage and scope.
- Explicit distinction between as-known and corrected datasets.

A lineage ID without a resolvable manifest/index/coverage ledger is insufficient.

### 4.2 Calendar resolution

For each requested scope and relevant market-time segment:

- exact Calendar artifact ID/version/content hash;
- artifact schema/hash recipe and provenance verification;
- effective interval and applicability-scope match;
- timezone identifier, pinned tzdb artifact/release/hash and resolver version;
- schedule/session/holiday/exception evidence;
- expected-slot generator version;
- resolved UTC/bar-boundary mapping for the requested interval.

Overlapping applicable calendar artifacts, gaps in effective coverage, unknown DST behavior or missing historical server-time mapping produce a blocked result. No current machine timezone or latest calendar fallback is permitted.

### 4.3 Instrument Specification resolution

For every candle revision or relevant market-time segment:

- canonical instrument ID;
- exact historical specification ID/version/content hash;
- effective interval and source/venue applicability;
- exact canonical tick size;
- verified match with the denormalized Phase 4B source snapshot.

The resolver cannot substitute a current terminal symbol setting, display symbol, approximate tick size or a specification from another feed/venue.

### 4.4 Policy resolution

Every required policy is resolved by exact ID/version/hash and expected family.

At minimum, the request may require:
- Source Admission;
- Source Revision Selection;
- Availability Assumption;
- Freshness;
- Consumer Eligibility;
- Break Reference Selector;
- Protected Level Selector;
- Continuation Selector;
- Structural Transition;
- Observability Floor.

Only policies required by the declared specialist are included. Their family, scope, effective interval, body schema and dependency references must resolve exactly. A policy artifact that exists but lacks a machine-executable body for the required consumer is unresolved for that use.

No code default or similarly named policy may replace an unresolved artifact.

### 4.5 Source revision index and admission evidence

- Exact immutable source revision index root/hash and resolved logical revision set.
- Exact source observation and source revision identity/content hashes.
- Exact Source Admission assessment(s), Source Capability Profile and Source Admission Policy.
- Exact finality/market-bar-closure outcomes.
- Exact availability basis and genuine receipt evidence or declared simulation policy.
- Exact synchronization assessment(s) and requested-range scope.
- Exact conflict/quarantine findings and source-revision selection outcome.

A source revision cannot enter the eligible context merely because it is referenced by a Swing event. Its admission and point-in-time prerequisites must be resolved independently.

### 4.6 Coverage and expected candidate universe

- Exact coverage ledger root/hash.
- Deterministically regenerated expected-slot sequence or verified root proving that sequence.
- One final disposition for every expected slot.
- Resolved scheduled/exceptional non-trading intervals.
- Scope-level accounting and source-data completeness outcomes.
- Exact candidate-universe boundary required by the specialist.

A specialist requiring a complete candidate universe must receive \`DATASET_SCOPE_COMPLETE\` for the exact scope it consumes. A narrower complete scope may be used only when the specialist's proof window and canonical selector semantics are wholly contained within it. The resolver cannot truncate a selector universe to hide missing history.

### 4.7 RP-06 eligibility and lifecycle facts

- exact lifecycle predecessor chains and cutoff state;
- exact freshness assessments and policy versions;
- exact consumer eligibility decisions and evidence sets;
- dependency DAG and relevant invalidation/reevaluation closure;
- availability/finality facts needed for point-in-time admission;
- exact replay mode and lineage restrictions.

The resolver indexes and resolves these facts; RP-06 specialist logic determines whether they satisfy the normative admission/closure rules.

## 5. Resolution algorithm

The resolver MUST execute deterministically in this order:

1. Validate the immutable request shape and supported schema/contract versions.
2. Resolve the exact Dataset Manifest key and verify its canonical hash.
3. Verify dataset lineage, replay mode, parent relationship and cutoff consistency.
4. Resolve the exact source revision index and coverage ledger roots; verify hashes and canonical logical ordering.
5. Resolve all Calendar artifacts by exact ID/version/hash, scope and effective interval.
6. Regenerate or verify expected slots using the pinned calendar resolver/generator.
7. Resolve historical Instrument Specification artifacts for each applicable revision/scope.
8. Resolve required Policy artifacts by exact ID/version/hash/family/scope/effective interval.
9. Resolve source observations, revisions, admission assessments, capability profiles and synchronization evidence.
10. Verify each referenced record's lineage, instrument, timeframe, source/feed, market-time scope and availability cutoff.
11. Resolve RP-06 lifecycle, freshness, eligibility, dependency, invalidation, reevaluation and replay records required by the request.
12. Construct the immutable context snapshot and deterministic resolution report.

No step may query a mutable live provider or alter the supplied evidence. External registry retrieval, if required, must complete before the immutable bundle is sealed; the resolver itself consumes only the sealed evidence set.

## 6. Resolution states

Each component and the overall request returns one of:

- \`RESOLVED\`: exactly one immutable, supported artifact/record matches all requested keys, scope, hash and effective-time constraints.
- \`NOT_FOUND\`: no matching record/artifact exists.
- \`AMBIGUOUS\`: more than one candidate matches and no approved deterministic rule resolves it.
- \`SCOPE_MISMATCH\`: identity exists but instrument/feed/timeframe/venue/consumer scope does not match.
- \`OUT_OF_EFFECTIVE_RANGE\`: artifact is not effective at the required market/evaluation time.
- \`HASH_MISMATCH\`: supplied or indexed content hash does not match canonical content.
- \`UNSUPPORTED_SCHEMA\`: artifact/record schema version is unsupported.
- \`UNSUPPORTED_HASH_RECIPE\`: canonical hash recipe is unsupported or unavailable.
- \`LINEAGE_MISMATCH\`: record belongs to another dataset/replay lineage.
- \`CUTOFF_VIOLATION\`: evidence was not available by the declared cutoff or has invalid temporal provenance.
- \`INCOMPLETE_SCOPE\`: scope is resolvable but required expected source data is missing/unavailable/quarantined.
- \`BLOCKED_DEPENDENCY\`: a prerequisite is missing, ambiguous, invalid or unresolved.

Only \`RESOLVED\` satisfies a required component. \`INCOMPLETE_SCOPE\` and \`BLOCKED_DEPENDENCY\` are not successful resolutions.

The overall context status is:

- \`VALIDATION_CONTEXT_READY\`: every required component resolved and all scope/cutoff/lineage conditions are satisfied.
- \`VALIDATION_CONTEXT_INCOMPLETE\`: evidence is structurally resolvable but one or more requested scopes are known incomplete.
- \`VALIDATION_CONTEXT_BLOCKED\`: a required artifact, policy, registry, admission fact, hash, lineage, cutoff or resolution is missing/ambiguous/unsupported.
- \`VALIDATION_CONTEXT_INVALID\`: supplied evidence contradicts immutable identity, scope, temporal, lineage or integrity rules.

A ready context is a prerequisite, not a specialist pass or trade authorization.

## 7. Immutable context identity and snapshot

The resolved context MUST have its own versioned canonical identity projection and SHA-256 digest. It is distinct from:

- Phase 4F Event Identity;
- Phase 5A-2a Registry Artifact content hash;
- Phase 5A-2b Dataset Manifest/index/ledger hashes;
- Phase 5A-2c source observation/admission hashes.

The context projection MUST include:
- context request ID and resolver version;
- exact dataset manifest ID/version/hash and lineage;
- replay mode and exact replay manifest reference/hash where applicable;
- evaluation cutoff and requested scope set;
- all resolved registry artifact keys/versions/hashes;
- all required policy keys/versions/hashes;
- source revision index and coverage ledger root hashes;
- exact source admission/synchronization evidence roots;
- exact RP-06 evidence roots required by the request;
- specialist/consumer profile and required invariant set.

The projection MUST exclude:
- local file paths and host-specific storage locations;
- event arrival or filesystem enumeration order;
- delivery retries and mutable diagnostics;
- process IDs, random temporary IDs and non-semantic timing;
- transport compression/chunk layout when the canonical logical roots are unchanged.

The exact projection must be frozen under a context hash recipe version and tested with known-answer vectors before implementation. Unsupported/unknown fields and duplicate JSON keys reject the context.

The context is a sealed snapshot. If any input artifact, policy, evidence set, cutoff or lineage changes, a new context identity is required.

## 8. Specialist interface

Each RP-01..RP-06 specialist receives:

- immutable evidence bundle;
- one \`VALIDATION_CONTEXT_READY\` snapshot;
- exact specialist scope and cutoff;
- exact resolved policy/contract references;
- prerequisite results;
- deterministic resolver report and context hash.

A specialist MUST NOT:
- perform its own "latest version" lookup;
- use a different calendar/specification/policy than the context;
- widen or shrink the declared scope without a new context request;
- query a live terminal/provider during validation;
- treat unresolved/unknown fields as defaults;
- mutate the context or persisted evidence;
- upgrade a blocked prerequisite to pass.

A specialist may report a domain outcome such as \`NO_ELIGIBLE_REFERENCE\`, \`UNKNOWN\`, \`NEUTRAL\`, \`CONFLICTED\`, \`PENDING\` or \`INELIGIBLE\` when the context is ready. These are distinct from resolver execution status.

## 9. Deterministic findings

Required finding families include:

- \`CONTEXT_REQUEST_INVALID\`
- \`DATASET_MANIFEST_NOT_FOUND\`
- \`DATASET_MANIFEST_HASH_MISMATCH\`
- \`DATASET_LINEAGE_MISMATCH\`
- \`REPLAY_MODE_MISMATCH\`
- \`REPLAY_MANIFEST_MISMATCH\`
- \`COVERAGE_LEDGER_UNRESOLVED\`
- \`EXPECTED_SLOT_GENERATION_MISMATCH\`
- \`DATASET_SCOPE_INCOMPLETE\`
- \`CALENDAR_REFERENCE_UNRESOLVED\`
- \`CALENDAR_SCOPE_MISMATCH\`
- \`CALENDAR_EFFECTIVE_RANGE_MISMATCH\`
- \`TIMEZONE_RULES_UNRESOLVED\`
- \`INSTRUMENT_SPECIFICATION_UNRESOLVED\`
- \`INSTRUMENT_SPECIFICATION_MISMATCH\`
- \`POLICY_REFERENCE_UNRESOLVED\`
- \`POLICY_FAMILY_MISMATCH\`
- \`POLICY_SCOPE_MISMATCH\`
- \`SOURCE_REVISION_INDEX_UNRESOLVED\`
- \`SOURCE_ADMISSION_UNRESOLVED\`
- \`SOURCE_SYNCHRONIZATION_UNRESOLVED\`
- \`SOURCE_EVIDENCE_AFTER_CUTOFF\`
- \`CROSS_LINEAGE_REFERENCE\`
- \`CROSS_SCOPE_REFERENCE\`
- \`RP06_ELIGIBILITY_EVIDENCE_UNRESOLVED\`
- \`CONTEXT_HASH_MISMATCH\`
- \`UNSUPPORTED_CONTEXT_HASH_RECIPE\`

Findings are ordered by fixed family priority, exact scope key, artifact/record family and stable code. No event array or storage ordering may affect report order.

## 10. Required tests before implementation

- Exact manifest ID/version/hash resolves; missing and ambiguous keys block.
- Same manifest key with conflicting hash invalidates context.
- As-known and corrected replay lineage mismatch is rejected.
- Replay cutoff differs from context cutoff and is rejected unless contractually identical.
- Calendar exact scope/effective interval boundaries and overlapping versions.
- DST/tzdb version mismatch and missing historical broker timezone mapping.
- Historical instrument tick-size change across a multi-segment scope.
- Policy family mismatch and policy effective interval mismatch.
- Missing or unsupported policy body blocks consumer.
- Dataset manifest valid but scope incomplete yields INCOMPLETE, not READY.
- Complete local sub-scope cannot satisfy a wider selector universe.
- Revision index or coverage-ledger chunk missing/hash mismatch blocks.
- Source revision references without ADMITTED assessment cannot qualify.
- OBSERVED_RECEIPT missing receipt provenance fails point-in-time resolution.
- SIMULATED_BAR_CLOSE requires exact availability policy.
- UNKNOWN availability has no inferred timestamp and blocks eligible context.
- Synchronization evidence for a different feed/instrument/timeframe/range is rejected.
- Lifecycle/freshness/eligibility evidence from another lineage is rejected.
- Later correction does not mutate earlier context snapshot/hash.
- Host timezone, file order, event arrival order and chunk transport layout do not alter context hash.
- Identical request/evidence/resolver version yields byte-identical context and report.

## 11. Implementation sequence and gates

1. Freeze the component boundaries and exact resolver states.
2. Define closed request/context schemas and typed references.
3. Define the context hash projection and known-answer vectors.
4. Implement exact registry, manifest, index, ledger and source admission resolution.
5. Implement scope/time/cutoff/lineage cross-checks.
6. Integrate RP-06 preflight facts without duplicating RP-06 decision authority.
7. Add immutable context bundle fixtures and deterministic finding ordering.
8. Integrate resolver prerequisite into the local validation runner.
9. Add specialist-facing read-only interface and block-on-prerequisite behavior.
10. Run Windows validation and capture actual evidence before marking implementation gates passed.

## 12. Explicit exclusions and deferred decisions

This contract does NOT:
- implement the specialist validators themselves;
- define new market-structure or strategy rules;
- define selector fallback, ranking, thresholds or policy defaults;
- choose a broker, feed, calendar, provider or storage backend;
- fetch mutable live registry/source data during validation;
- change Phase 4B/4D payload semantics;
- decide ProtectedLevel derived-versus-persisted identity;
- define C1/C2 qualification serialization;
- create MT5 extraction code;
- grant trade/risk/AutoTrading authorization;
- change \`main\`.

## 13. Initial disposition

- Shared immutable validation context boundary: DEFINED.
- Resolver input request and required components: DEFINED.
- Registry/manifest/index/ledger/admission resolution order: DEFINED.
- Exact resolution states and top-level outcomes: DEFINED.
- Specialist read-only interface: DEFINED.
- Context identity/hash recipe: REQUIREMENTS DEFINED / EXACT PROJECTION NOT IMPLEMENTED.
- Request/context JSON Schemas: NOT IMPLEMENTED.
- Resolver implementation and tests: NOT IMPLEMENTED.
- RP-06 preflight integration: NOT IMPLEMENTED.
- RP-01 specialist validator: NOT STARTED.
- Next: Phase 5A-2e evidence/traceability reconciliation and consolidated contract audit.
- \`main\`: UNCHANGED.
- Live trading authorization: NOT GRANTED.
