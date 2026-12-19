# RP-07 Phase 5B-4A — Cross-Record Semantic Resolver Design

- Decision Record ID: QF-CISD-RP07-PHASE-5B4A-CROSS-RECORD-RESOLVER-001
- Version: 0.1.0
- Status: DESIGN FROZEN FOR IMPLEMENTATION
- Branch: assistant/direct-development
- Date: 2026-11-22
- Baseline: Phase 5B-3 integrated Windows validation passed at commit 8eef393393a0e3f1d434ec6226fb092a70270b6a

## 1. Purpose and authority boundary

Phase 5B-4 implements a deterministic, read-only semantic resolver across the immutable evidence families introduced in Phase 5B-3. It verifies that individually schema-valid and correctly hashed records actually refer to one another, describe the same dataset, scope, lineage and cutoff, and satisfy the already-frozen cross-contract decisions.

The resolver is an evidence-integrity and context-consistency gate. It is not a market-structure specialist, strategy optimizer, policy approver, trade authorizer or EA execution component.

It MUST NOT:
- mutate, repair, normalize, replace or silently enrich input records;
- create a new sealed Validation Context or claim that a supplied context was independently issued by a trusted authority;
- infer missing source receipt, provider finality, market closure, calendar slots or historical availability;
- infer RP-01 swing geometry or RP-02..RP-05 structural selections from incomplete evidence;
- convert PENDING, UNKNOWN, INCOMPLETE or BLOCKED into a negative market conclusion;
- change RP-01..RP-06 rules, the 16-member DomainEventRecord union, Phase 4F event identity or any Phase 5B-3 hash recipe;
- grant ModelQualification, risk approval, order permission or live-trading permission.

The output is a deterministic report. A RESOLVED context means only that the submitted context and referenced evidence are internally consistent and satisfy the declared resolver gates. It does not mean a specialist passed.

## 2. Closed input bundle

The first implementation consumes one strict UTF-8 JSON transport bundle. It is not a new persisted market record or hash authority.

Canonical top-level members:
- bundle_id
- bundle_version (initially 1.0.0)
- generated_at (canonical UTC timestamp; informational only)
- registry_artifacts
- dataset_manifests
- source_revision_indexes
- coverage_ledgers
- source_observations
- source_capability_profiles
- source_admission_assessments
- source_synchronization_assessments
- validation_context_requests
- validation_contexts
- domain_events
- model_qualifications

Every collection is an array of complete records. Empty arrays are permitted only when the request does not require that family. Unknown top-level members, duplicate JSON object members, non-finite numbers, invalid Unicode, non-object records and malformed arrays fail bundle admission. No path, filename, mutable database key or implicit latest lookup is a record reference.

Existing Draft 2020-12 contracts are reused:
- Registry, Dataset, Source Evidence, Context Request and Context records use RP07_EVIDENCE_ARTIFACTS.schema.json.
- Domain events use CISD_EVENT_CONTRACTS.schema.json and the existing Phase 4F identity implementation.
- ModelQualification uses the existing primary-schema root definition and the Phase 5B-3 evidence hash recipe for new versioned records. Legacy records remain readable but are not context-verified.

## 3. Exact indexes and immutable identity

The resolver builds closed typed indexes. The lookup key is always (record_family, stable_record_id); registry artifacts additionally use exact (artifact_type, artifact_id, artifact_version). It never resolves by ID alone across families.

Required indexes:
- registry artifact key;
- policy key (policy_id, policy_version, policy_family);
- source evidence key (record_type, record_id);
- dataset manifest ID/version;
- source revision index ID/version;
- coverage ledger ID/version;
- Validation Context Request ID;
- Validation Context ID;
- DomainEvent event_id and typed payload identity;
- ModelQualification qualification_id.

Identity collision rules:
1. A repeated key with byte-equivalent parsed content and the same declared content hash is an idempotent duplicate and is indexed once.
2. A repeated key with different content or a different hash is IMMUTABLE_KEY_CONFLICT.
3. Multiple non-identical candidates for a reference are AMBIGUOUS. Never choose first, last, newest or lexicographically preferred.
4. A missing target is NOT_FOUND.
5. Unsupported schema/hash recipe is UNSUPPORTED_SCHEMA or UNSUPPORTED_HASH_RECIPE.
6. A declared digest that does not recompute exactly is HASH_MISMATCH.

Identity and hash checks are exact and case-sensitive. Do not coerce identifiers, versions, timestamps, decimal strings or hash casing.

## 4. Schema, identity and hash gates

Before resolving references, independently verify supported content hashes using the existing evidence_hash_contract.py implementation and its frozen version-1.0.0 recipes. The supported family mapping is the exact 11-entry registry in that module. No parallel hash projection or ad hoc canonical JSON encoder is permitted.

For DomainEvent records, reuse the existing Phase 4F identity implementation and event schema gate. Do not substitute the evidence content-hash recipe for event identity.

For new ModelQualification records, verify the MODEL_QUALIFICATION recipe. Legacy records without the versioned Phase 5B-3 fields are classified LEGACY_UNVERIFIED; do not assign invented hashes or upgrade them.

A hash-valid record can still be semantically invalid. A hash mismatch blocks all downstream references to that record.

## 5. Ordered resolution pipeline

Every stage emits stable finding codes and exact JSON Pointer-like paths. Findings are sorted by (stage, code, path, record_type, record_id) before serialization.

### Stage 0 — Bundle and schema admission
- Strict parse and closed bundle-envelope validation.
- Schema validation of every supplied record.
- Existing event identity validation.
- Record-family and identifier type checks.
- Build indexes only after individual records pass structural admission.

A structural failure blocks dependent semantic stages; it does not crash the entire report or fabricate missing records.

### Stage 1 — Content identity and typed references
- Recompute all supported evidence hashes.
- Verify every reference's exact family, ID, version, hash recipe and content hash.
- Resolve registry and policy references to one immutable artifact.
- Verify PolicyArtifactReference.policy_family matches the resolved artifact body.
- Verify RegistryArtifactReference artifact type, ID, version and hash.
- Verify typed Source Evidence references cannot resolve to another family.
- Detect cycles in content-addressed dependencies. Any cycle is an integrity finding.

### Stage 2 — Registry scope and effective interval
- Verify each referenced artifact is effective at the exact evidence evaluation time/cutoff required by its consumer.
- Apply UTC half-open effective intervals [effective_from, effective_to).
- Verify source/feed, instrument and venue/provider applicability where represented.
- Verify instrument tick-size and calendar references are exact and consistently reused by dataset scopes and source admissions.
- Missing authoritative artifacts remain unresolved; never select an alternative registry entry.

### Stage 3 — Dataset Manifest, Revision Index and Coverage Ledger

For each Dataset Manifest:
- Resolve its exact Source Revision Index and every declared Coverage Ledger.
- Verify manifest/index/ledger lineage and source-feed identity.
- Verify each manifest coverage scope has exactly one matching ledger by exact scope identity, excluding the ledger reference itself from the ledger identity projection.
- Verify ledger scope identity, generator version and exact UTC [start,end) interval match.
- Recompute all ledger counts from expected_slots and non_trading_intervals; compare every count with both ledger and manifest assertions.
- Verify each ADMITTED_REVISION expected slot maps to exactly one selected index entry with matching candle revision ID, feed, instrument, timeframe, bar-open and bar-close times.
- Verify each selected index entry maps to exactly one expected slot; reject duplicate slot identities, duplicate selected revision identities, orphan selected entries and slot/revision mismatches.
- Verify selected index entries use exact calendar and instrument-specification references applicable to the scope.
- Verify index entry count equals entries length and canonical ordering constraints.
- Verify no selected entry is available after the manifest evaluation cutoff.
- A scope is complete only when accounting is internally consistent, source_data_status is COMPLETE, every expected slot has an admitted revision or correctly evidenced non-trading disposition, and unresolved/missing/unavailable/quarantined counts do not contradict completeness.
- A complete ledger is not proof that the external calendar itself was authoritative; calendar artifact and slot-generator provenance remain explicit dependencies.

Phase 5B-4 does not regenerate market slots from a calendar. It validates the supplied immutable expected-slot ledger and declared generator identity. Independent calendar/slot-generator conformance is a later gate.

### Stage 4 — Source Observation, Admission and Synchronization
- Resolve every admission's observation references, source revision reference, capability profile, calendar, instrument specification, admission policy and synchronization assessment.
- Verify source/feed/adapter/instrument/timeframe/bar-key consistency across observation, admission, capability profile, index entry and synchronization record.
- Resolve the admission synchronization pointer to exactly one Source Synchronization Assessment and verify the target content hash.
- Verify synchronization source-revision snapshot points to the exact index required by the dataset; requested range must contain the relevant scope and readiness must be READY_FOR_SCOPE where required.
- Recompute receipt linkage: OBSERVED_RECEIPT requires an exact observation with observed receipt time and compatible clock provenance. Never substitute file mtime, process time or recorded_at.
- SIMULATED_BAR_CLOSE requires the exact hash-bearing AVAILABILITY_ASSUMPTION policy. It remains a research assumption, never observed-receipt proof.
- UNKNOWN cannot produce an ADMITTED source revision or point-in-time eligible evidence.
- ADMITTED requires CLOSED market bar, FINALITY_ESTABLISHED and non-UNKNOWN availability basis; recheck UNPROVEN/CONFLICTED restrictions.
- Verify availability_time and evidence availability do not exceed the declared cutoff. A later assessment timestamp is not earlier source availability.
- Every selected index entry requiring admission must have one exact ADMITTED assessment. PENDING, REJECTED or QUARANTINED assessments cannot back a selected revision.

### Stage 5 — Validation Context Request and sealed Context
- Resolve the exact Context Request and Dataset Manifest.
- Compare request/context manifest identity and hash, dataset lineage, lineage mode, replay mode, replay manifest, cutoff, requested scopes, specialist, consumer profile and required invariant set.
- Resolve every requested policy and contract reference to its exact immutable version/hash.
- Resolve every context component to its exact typed record/event and recompute its hash/identity.
- Run ProtectedLevel, MSS, BOS and Consumption cross-record checks before finalizing Context status so findings in the referenced source-event bundle closure cannot be omitted from readiness. The dependency identifier set includes payload-level transition/swing/break/consumption IDs and array-valued event references, not only envelope event IDs.
- Verify every required component has exactly one component resolution; every RESOLVED component includes the exact matching resolved_ref.
- Non-RESOLVED components carry stable reason codes and do not claim a resolved target.
- Recompute context readiness. VALIDATION_CONTEXT_READY is valid only when at least one component exists, every required component is RESOLVED, all required scopes are complete, all required policies/contracts resolve, all required source and RP-06 dependencies resolve, and no cycle/cutoff/lineage/scope/hash finding exists.
- Missing or unresolved prerequisites imply INCOMPLETE or BLOCKED according to cause; never READY.
- Compare recomputed status with the sealed Context's declared context_status. A mismatch is a finding; never rewrite the Context or its hash.
- READY context is prerequisite evidence only, not proof of specialist success.

### Stage 6 — RP-06 evidence and replay lineage
- Resolve only the seven RP-06 event families allowed by the frozen RP-07 contract.
- Verify exact event family/ID, dataset lineage, replay lineage, causal dependency edges and point-in-time availability.
- Verify invalidation and reevaluation references are causally scoped; do not invalidate unrelated descendants.
- Keep AS_KNOWN_AT_TIME and CORRECTED_DATASET lineages distinct.
- A corrected dataset must not overwrite or relabel an as-known record; it requires its own lineage and exact manifest/replay references.
- Never infer that a late correction was historically available at the original cutoff.

### Stage 7 — ProtectedLevel and ModelQualification

ProtectedLevel:
- ProtectedLevelId is the exact string alias of the resolved SwingId; it is not a second entity.
- Resolve active ProtectedLevel references from the exact immutable StructuralTransitionSnapshot.
- Verify required Swing type/polarity, instrument, timeframe, source and dataset lineage, availability cutoff and exact protection epoch.
- Verify MSS candidate/accepted role protected-level ID equals protected-swing ID and the pre-transition snapshot's active ProtectedLevel ID.
- Verify accepted MSS transition references and epochs against exact pre/post snapshots.
- UNKNOWN pending-protection snapshots cannot expose active protection or satisfy accepted MSS/C2.
- This stage checks identity/linkage prerequisites only. It does not independently prove RP-01 seven-candle swing geometry or RP-04/RP-05 selector correctness; those remain specialist-validator responsibilities.

ModelQualification:
- Resolve each new versioned qualification's exact manifest, lineage, replay mode, policy, Validation Context and evidence IDs.
- Require a READY matching Context as prerequisite for a newly context-verified QUALIFIED decision.
- Every new versioned QUALIFIED decision requires exactly one source-event bundle reference pinned by that Context's immutable request; the exact bundle hash binds all strategy evidence and DomainEvents consumed by the qualification.
- Model A requires exact CISD evidence.
- Model B requires exact CISD and sweep evidence with compatible setup, direction, source and cutoff lineage.
- C1 requires all Model B evidence, qualified Displacement, qualified FVG and aligned eligible H1 bias; MSS is optional.
- C2 requires all C1 evidence plus one accepted direction-matched H1 MSS role linked to the exact H1 StructuralTransitionSnapshot projected by the qualification's H1 bias snapshot.
- H4 is descriptive and cannot replace or veto H1 by default.
- Optional C1 MSS, when supplied, must pass the same accepted-role and exact H1 linkage checks.
- Raw break, MSS candidate, BOS, UNKNOWN/pending snapshot, H4 MSS or unrelated H1 transition never satisfies C2.
- Missing/unresolved prerequisites yield PENDING/BLOCKED as appropriate, not QUALIFIED. A known failed predicate yields REJECTED/INVALID with reason codes; never silently downgrade or upgrade the record.
- ModelQualification is not risk approval or trade authorization.

## 6. Deterministic report and disposition

The closed report envelope contains:
- report_id, report_version, bundle_id, resolver_id, resolver_version;
- overall_status;
- context_results;
- qualification_results;
- findings;
- summary_counts.

Allowed overall statuses:
- CROSS_RECORD_VALIDATION_PASSED
- CROSS_RECORD_VALIDATION_FAILED
- CROSS_RECORD_VALIDATION_BLOCKED

FAILED means a known contradiction, identity/hash conflict, invalid cross-reference, false readiness claim, invalid temporal relation or violated invariant was found. BLOCKED means a required dependency is missing, unsupported, ambiguous or incomplete such that a valid conclusion cannot be reached. If both occur, FAILED takes precedence; otherwise BLOCKED takes precedence over PASSED.

Findings have stable fields: finding_id (deterministic from ordered finding content), stage, severity, code, record_type, record_id, path, related_refs and message. Tests assert stable codes and paths, not prose.

No runtime, hash-map iteration order, file path, machine name or generated timestamp may affect semantic result or finding order. generated_at is metadata and excluded from deterministic result comparison.

## 7. Explicitly deferred work

Phase 5B-4 does not implement:
- independent expected-slot generation or authoritative calendar conformance;
- MT5 extraction, provider receipt/finality proof or broker-specific clock reconstruction;
- full RP-01 swing geometry, RP-02 selector, RP-03 directional authority, RP-04 protected structure or RP-05 BOS/MSS specialist recomputation;
- numerical freshness TTLs or unapproved policy thresholds;
- new DomainEvent families, event identity migration or event transport;
- database persistence, distributed resolver services or agent autonomy;
- EA order management, risk sizing, profitability claims or live execution.

Any invariant depending on deferred evidence is explicitly BLOCKED, not passed by assumption.

## 8. Implementation increments and acceptance gates

- 5B-4A — Design Freeze: this contract and input/output envelope are frozen.
- 5B-4B — Typed Index and Hash/Reference Resolver: strict bundle admission, schema gates, identity indexes, hash verification, exact typed reference resolution and deterministic report skeleton.
- 5B-4C — Dataset/Source Resolver: manifest/index/ledger scope and count reconciliation; observation/admission/synchronization cross-checks.
- 5B-4D — Context/RP-06 Resolver: request/context consistency, readiness recomputation, lineage/cutoff/dependency checks.
- 5B-4E — ProtectedLevel/Qualification Gates: exact Swing alias, snapshot/MSS links and A/B/C1/C2 evidence gates.
- 5B-4F — Adversarial Fixtures, Tests and Windows Runner: positive/negative fixture bundles, deterministic report vectors, regression integration and local validation script.

Local validation is requested only after all increments are committed and read-back verified. Acceptance requires:
1. Existing Phase 4E, Phase 4F and Phase 5B-3 gates remain green.
2. Every supplied record passes its existing schema/hash/identity gate.
3. Positive cross-record bundles pass with zero findings.
4. Negative probes for every invariant are rejected with expected stable finding codes.
5. Shuffled input collection order produces byte-equivalent semantic result content.
6. Exact duplicate records are idempotent; conflicting duplicate keys fail closed.
7. No unresolved, partial or UNKNOWN source/context can be represented as READY.
8. No qualification passes with missing, wrong-family, wrong-lineage, late, pending or direction-mismatched required evidence.
9. Tests make no claim that deferred specialist or market-data proofs are implemented.

## 9. Initial disposition

Phase 5B-4A design is frozen. Implementation may proceed on assistant/direct-development in small, verified commits. main remains untouched. The two local HERMES control-center documents are updated only during the next verified local synchronization checkpoint, using backups and read-back verification.
