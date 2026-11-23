# RP-07 Typed Reference Inventory & Semantic Gap Audit

- Audit ID: QF-RP07-TYPED-REFERENCE-AUDIT-20261123-01
- Status: SOURCECORRECTION SPECIALIST IMPLEMENTED / WINDOWS VALIDATED 63-63; PROVENANCE / CLOSURE AUDIT OPEN
- Audit mode: read-only source/schema/contract inspection; no implementation or test execution in this audit
- Branch: `assistant/direct-development`
- Branch HEAD at audit start: `a080504fa369ff054ae8111703d0a919c470d2b5`
- Date: 2026-11-23

## 1. Purpose and boundary

This audit continues the typed-reference inventory after the RP-07 Phase 5B4 implementation-validation gate passed. It distinguishes:
- reference resolution already implemented and locally validated in Phase 5B4;
- specialist semantic invariants that remain outside the generic cross-record resolver;
- opaque evidence identifiers for which no target-family/hash/authority grammar is frozen.

The audit does not close GAP-01 through GAP-12, establish provider trust/finality, or authorize downstream execution.

## 2. SourceCorrection: contract-to-implementation audit

### 2.1 Normative contract basis

The following existing contracts already define the required semantics:

- `RP07_PHASE_4B_SOURCE_AND_SWING_PAYLOAD_CONTRACTS.md`, §4:
  - a correction is an immutable fact linking two distinct revisions of the same logical candle;
  - original and corrected revisions must resolve to the same logical candle key and source/feed lineage;
  - revision IDs must differ;
  - hashes must differ for a material correction;
  - correction provenance and reason must be resolvable and trustworthy under the applicable admission policy;
  - untrusted or ambiguous provider corrections are quarantined rather than silently applied.
- `RP07_PHASE_5A2B_DATASET_MANIFEST_AND_SOURCE_COVERAGE_CONTRACT.md`, §§7 and 11:
  - a Source Revision Index is the exact immutable revision universe for its manifest and records revision ID, feed, source lineage, canonical instrument, timeframe, bar-open/close, content hash, availability and selection disposition;
  - a CORRECTED_DATASET has a distinct output lineage, exact parent manifest/lineage, exact correction set and corrected source revision identities, truthful correction availability and an immutable cutoff.
- `RP07_PHASE_5A_INVARIANT_TRACEABILITY_MATRIX.md`, invariant RP01-CORR-001:
  - minimum proof includes original/corrected revision resolution, logical-key equality, differing hashes and exact dependency closure.
- `RP07_PHASE_4D_LIFECYCLE_ELIGIBILITY_DEPENDENCY_REPLAY_CONTRACTS.md` and Phase 4E:
  - corrected replay remains isolated from as-known history; invalidation follows only actual dependency edges; the generic validator does not replace the RP-06 correction/closure specialist.

### 2.2 Schema mapping

In `CISD_EVENT_CONTRACTS.schema.json` (`SourceCorrectionPayload` / `SourceCorrectionEvent`):
- `original_revision_id`, `corrected_revision_id`;
- `original_content_hash`, `corrected_content_hash`;
- `source_feed_id`, `instrument.instrument_id`, `timeframe`, `bar_open_time`;
- `correction_reason` and `correction_provenance`;
- `correction_source_received_time` is conditionally required for `OBSERVED_RECEIPT`;
- the event envelope requires `source_lineage_id`.

The schema description explicitly leaves hash inequality, logical-key equality, trust/admission and dependency impact to semantic validation. Structural schema acceptance is therefore insufficient.

### 2.3 Current Phase 5B4 implementation

In `tools/cisd-validation/cross_record_resolver.py`, `_resolve_manifest_parent`, `_resolve_manifest_correction_set` and `_validate_replay_correction_set` currently provide:
- exact parent Dataset Manifest ID/version/content-hash resolution;
- parent/output dataset-lineage separation;
- typed `SOURCE_CORRECTION` reference resolution in the declared parent/input dataset lineage;
- correction source-feed comparison against the corrected Manifest;
- observed-receipt, availability ordering and Manifest-cutoff checks;
- exact Manifest correction-event-ID versus Replay correction-event-ID reconciliation.

Owner-run Windows Phase 5B4 validation passed 77/77 tests and all required deterministic smoke gates on commit `7f3e1f117c1ed88cd5107e74cff768551508c1c9`. This validates the implemented Phase 5B4 scope only.

### 2.4 Confirmed semantic gaps

The current corrected-manifest resolver does **not** yet:
1. resolve `original_revision_id` to an exact revision in the parent Manifest's Source Revision Index;
2. resolve `corrected_revision_id` to an exact revision in the corrected output Manifest's Source Revision Index;
3. compare the correction's old/new hashes with the respective endpoint revision hashes;
4. prove that both endpoints share the same `source_feed_id`, canonical `instrument_id`, `timeframe`, `bar_open_time` and `source_lineage_id`, including equality with the correction event's source lineage;
5. reject equal revision IDs or equal old/new content hashes as a material correction;
6. validate the internal consistency of `correction_provenance.source_feed_id` against the correction payload's source feed.

The current end-to-end corrected-manifest test demonstrates parent/correction-set reference resolution and cutoff handling, but its fixture uses synthetic original/corrected revision IDs and hashes without resolving both endpoints in the parent and corrected revision indexes. It must not be interpreted as proof of the complete Phase 4B SourceCorrection contract.

### 2.5 Architecture decision for the next implementation increment

**DECIDED:** Implement the internal SourceCorrection endpoint semantics in a dedicated RP-01 SourceCorrection specialist validator, not by expanding the generic Phase 5B4 cross-record resolver.

Rationale:
- Phase 4B assigns these invariants to the RP-01 source-evidence semantic validator.
- The Phase 5B4 cross-record resolver contract explicitly does not replace RP-01 through RP-06 domain specialists or prove their full invariants.
- Keeping typed parent/manifest/replay linkage in Phase 5B4 and source-correction semantic proof in RP-01 preserves layer ownership and avoids duplicating the specialist logic in generic infrastructure.

The specialist validator's minimum proof model should:
- bind the exact parent and corrected Dataset Manifests and their exact Source Revision Index records;
- resolve the original endpoint in the parent revision universe and the corrected endpoint in the corrected output revision universe;
- compare both endpoint identities against the correction payload's logical candle key and source lineage;
- compare endpoint content hashes against the correction payload's old/new hashes and require distinct IDs/hashes;
- fail closed on missing, ambiguous, cross-feed, cross-instrument, cross-timeframe, cross-bar or cross-source-lineage endpoints;
- preserve the existing availability/cutoff rules and leave dependency-closure/invalidation decisions to the RP-06 specialist.

The validator must use the already-frozen Source Revision Index and source-revision event contracts; it must not invent a new revision identity or hash recipe.

### 2.7 RP-01 SourceCorrection specialist implementation — IMPLEMENTED / LOCAL VALIDATION PENDING

Implementation files:
- \`tools/cisd-validation/rp01_source_correction.py\`
- \`tools/cisd-validation/test_rp01_source_correction.py\`

The validator accepts the exact correction event, parent Manifest and Source Revision Index, and corrected Manifest and Source Revision Index. It:
- verifies the existing \`DATASET_MANIFEST\` and \`SOURCE_REVISION_INDEX\` hashes through \`evidence_hash_contract.py\` and frozen recipe 1.0.0;
- checks each Manifest's exact Source Revision Index reference, dataset lineage and source feed;
- resolves Original only in the parent index and Corrected only in the corrected-output index, requiring unique resolution;
- compares both endpoint logical keys and source lineage with the correction payload/event;
- compares endpoint hashes with the respective old/new correction payload hashes and requires distinct IDs and hashes;
- preserves endpoint and correction availability/cutoff checks, including the existing availability-assumption policy reference for simulated availability;
- keeps provenance authenticity and RP-06 dependency closure outside this specialist.

The implementation intentionally does not recompute source-candle revision content hashes: the existing hash helper has no frozen SourceCandleRevision recipe, and inventing one would violate the contract boundary. It verifies endpoint hash binding from the Source Revision Index against the correction payload instead.

The implementation does not impose a new \`selection_disposition\` rule; selection remains governed by the exact Source Revision Selection Policy. It also does not impose a parent-manifest lineage-mode restriction beyond the existing exact parent reference and distinct output-lineage requirements.

The RP-01 Evidence Integrity Windows runner now includes the 20-test SourceCorrection suite alongside the existing 27 Swing and 16 Evidence Integrity tests, with an aggregate expected count of 63. New success marker: \`RP01_SOURCE_CORRECTION_SPECIALIST_LOCAL_VALIDATION_PASSED\`.

**Implementation status:** implementation, tests and aggregate runner are committed. Owner-provided Windows Safe Sync and local execution are now confirmed by the report recorded in §2.8. Provenance trust, source-admission policy interpretation, provider finality and RP-06 closure remain OPEN / outside scope.

### 2.6 Provenance trust remains separately OPEN

The schema's `correction_provenance` contains `source_feed_id` and a non-empty `provenance_reference` string, but does not define a target record family, version/hash binding or authority-verification grammar. Phase 4B requires correction provenance to be resolvable and trustworthy under the applicable admission policy, while provider trust ranking/conflict arbitration is explicitly deferred.

Therefore:
- enforce the simple source-feed consistency check when implementing endpoint semantics;
- do not reinterpret `provenance_reference` as `SourceEvidenceReference`, `Provenance.authority_evidence_ref` or another type without a normative contract;
- keep trust/authenticity unresolved until a source-neutral target and verification contract is formally defined.


### 2.8 RP-01 SourceCorrection specialist — Windows local validation PASSED

Owner-provided Windows runner report:

- GeneratedAt: `2026-11-23T08:05:31.4258511Z`.
- Repository: `tahanazliyan/QUANTFORGE-CISD`.
- Branch: `assistant/direct-development`.
- Safe Repository Sync: `SYNCED`; tested commit: `a9ddd3835c72bdeb883ba65b453e9a3f6af5456b`; working tree: `CLEAN`.
- Runtime: PowerShell `7.7.0`; Python `3.14.7`.
- `test_rp01_source_swing.py`: 27/27, exit code 0.
- `test_rp01_evidence_integrity.py`: 16/16, exit code 0.
- `test_rp01_source_correction.py`: 20/20, exit code 0.
- Aggregate: **63/63**, all three suites discovered and executed.
- Final marker: `RP01_SOURCE_CORRECTION_SPECIALIST_LOCAL_VALIDATION_PASSED`.

The 20-test SourceCorrection suite includes positive parent-to-corrected endpoint resolution and negative checks for missing/ambiguous endpoints, endpoint hash mismatch, logical-key mismatch, lineage/feed mismatch, identical revision IDs/hashes, manifest/index reference mismatch, cutoff violation and unknown endpoint availability.

**Validated scope:** RP-01 source-admission preflight, seven-candle Swing geometry, exact raw-payload byte hashing, existing content-hash recipes, typed-link/scope and synchronization-reference regressions, and SourceCorrection endpoint identity/hash/lineage/availability checks.

**Limitations remain:** this validation does not establish provenance authenticity, RP-06 dependency closure, SOURCE_ADMISSION policy-body interpretation, full Validation Context resolution, provider finality, EA compilation, MT5 integration, Strategy Tester, AutoTrading or live-trading authorization. GAP-01 through GAP-12 remain OPEN; no Provider, Feed or Broker is selected.

## 3. Provenance and authority references

In `RP07_EVIDENCE_ARTIFACTS.schema.json`:
- `Provenance.authority_evidence_ref` is an opaque Identifier;
- `CalendarClosure.provenance_ref` is an opaque Identifier;
- the same `Provenance` object is used by registry artifacts and source capability profiles.

Phase 5A-2a requires registry provenance to represent issuer/source references, publication/version, acquisition details and authority evidence, and requires exceptional closures to be supported by authoritative evidence. However, the inspected schema/contract set does not freeze the authority-evidence target family, exact identity tuple, hash recipe, signature/authentication mechanism or point-in-time availability proof.

**Disposition:** OPEN. A content hash of the containing artifact binds the declared provenance fields but does not prove the external publisher's authority. No target family or cryptographic trust mechanism is inferred.

## 4. Calendar and non-trading closure evidence

The schema currently exposes three distinct identifier paths:
- `CalendarClosure.provenance_ref`;
- `CalendarArtifactBody.exceptional_closure_evidence_refs[]`;
- `NonTradingInterval.closure_evidence_ref`, conditionally required for `EVIDENCED_EXCEPTIONAL_CLOSURE`.

The Phase 5A-2a contract requires authoritative evidence for exceptional closures; the Phase 5A-2b contract distinguishes scheduled closures from evidenced exceptional closures and unresolved non-trading intervals. Neither contract, as currently frozen, defines an exact target-family/hash contract connecting these three fields.

**Disposition:** OPEN. Do not assume the three fields share one target family or that a generic record ID alone proves a closure. A future contract must define target identity, source authority, effective interval, timezone/calendar scope, evidence hash and cutoff semantics before resolver implementation.

## 5. Generic, domain-event and RP-06 references — initial map

The RP-07 evidence schema has several distinct reference families:
- `RecordReference`: generic `record_type + record_id`; used by Manifest correction references and replay-manifest links;
- `DomainEventReference`: a closed event-family union with `record_type + record_id`;
- `RP06EventReference`: a narrower RP-06 event-family union;
- `ContextComponentReference`: a closed `oneOf` over registry, policy, dataset, index, ledger, source evidence, domain event and contract references;
- content-addressed evidence references: include a declared record family, hash-recipe version and content hash;
- `ContractReference` and `EventBundleReference`: resolved by their dedicated Phase 5B4B paths.

The current resolver has exact typed-event resolution by event family, record ID and declared dataset lineage, exact event-ID resolution for the RP-06 paths, and content-reference resolution by family/recipe/hash. This is not permission to accept arbitrary `RecordReference.record_type` values: unsupported families must remain fail-closed.

**Disposition:** PARTIAL INVENTORY. The next generic-reference pass must enumerate every schema property/consumer pair, confirm its exact resolver path and lineage rule, and add tests only where an approved contract supplies semantics. No generic fallback or inferred hash recipe is allowed.

## 6. Work package sequence

1. Implement and test the dedicated RP-01 SourceCorrection endpoint validator against the existing Phase 4B / 5A-2b contracts.
2. Keep correction provenance trust OPEN until a target-family and authority-verification contract is approved.
3. Audit and formalize authority/provenance evidence references without conflating integrity with issuer authenticity.
4. Audit CalendarClosure, exceptional-closure and NonTradingInterval evidence references and freeze their target/hash/time semantics.
5. Complete the generic RecordReference / DomainEventReference / RP06EventReference consumer-to-resolver matrix.

## 7. Evidence and limitations

Source-level evidence inspected at the audit baseline:
- `CISD_EVENT_CONTRACTS.schema.json`;
- `RP07_EVIDENCE_ARTIFACTS.schema.json`;
- Phase 4B, 4D and 4E contracts;
- Phase 5A-2a and 5A-2b contracts;
- Phase 5A invariant traceability matrix;
- Phase 5B4 cross-record resolver contract and implementation;
- Phase 5B6 Increment 2 typed-reference inventory.

No code or test behavior changed as part of this audit. No tests were executed by this audit. The previously owner-reported Phase 5B4 Windows pass remains valid only for its recorded commit and scope. GAP-01 through GAP-12 remain OPEN; no Provider, Broker or feed is selected; no EA/MT5/Strategy Tester/AutoTrading/live-execution authorization is implied.
