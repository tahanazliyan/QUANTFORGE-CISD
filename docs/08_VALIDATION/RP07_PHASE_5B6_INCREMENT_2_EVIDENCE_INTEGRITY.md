# RP-07 Phase 5B6 Increment 2 — Evidence Integrity & Typed Linking

- Status: REVIEW FIX APPLIED / TARGET-WINDOWS REVALIDATION PASSED
- Previous local baseline: 41/41 tests passed on commit 70f26ba3570b3cada311721eca36e5883aa79fbc; this baseline predates the review fix.
- Post-review-fix Windows validation: PASSED, 43/43 tests on repository commit `68dde4aa7bd074a6bb9fa1e9a835bf8c59034004`, generated `2026-11-23T06:50:20.7288415Z`.
- Environment: Windows PowerShell 7.7.0; Python 3.14.7; official local runner; Safe Repository Sync `SYNCED`; working tree `CLEAN`.
- Suite results: `test_rp01_source_swing.py` 27/27 (exit 0); `test_rp01_evidence_integrity.py` 16/16 (exit 0); aggregate `43/43`.
- Final marker: `RP01_EVIDENCE_INTEGRITY_REVIEW_FIX_LOCAL_VALIDATION_PASSED`.
- Review correction: SynchronizationRecordReference is identifier-only in the approved schema; the resolver now performs typed ID resolution without requiring an undeclared content_hash.
- Added regression tests: 2; expected combined suite count after correction: 43 (27 Swing + 16 evidence-integrity).
- Branch: assistant/direct-development
- Baseline commit: 540459e390b49211cba41c7f5407a2affe7dce95
- Scope: RP-01 evidence integrity preflight; no source admission or trading authorization.

## Purpose

Increment 1 established source-admission evidence preflight and deterministic seven-candle Swing geometry. Increment 2 adds a separate integrity layer so the preflight can distinguish a well-formed record from evidence whose exact bytes, content hash, or typed links have not been verified.

## Implemented boundary

The module tools/cisd-validation/rp01_evidence_integrity.py:

1. Accepts typed record envelopes and an explicit raw-payload byte map.
2. Recomputes SHA-256 from the exact bytes for each SourceObservation.raw_payload_ref and compares it with raw_payload_hash. Decoded text is not accepted as a substitute for bytes.
3. Reuses tools/cisd-validation/evidence_hash_contract.py for the existing RFC 8785 JCS / SHA-256 recipes. No second canonicalization implementation is introduced.
4. Verifies content hashes for record types that already have approved recipes.
5. Resolves typed references by record family, identifier, version where present, and content hash where the schema defines one.
6. Checks selected cross-record feed, adapter, instrument, timeframe, bar-key, lineage, and capability-profile scope relationships.
7. Returns deterministic, fail-closed findings for missing, ambiguous, mismatched, malformed, or tampered evidence.

## Important limitations

- This is an integrity and typed-link preflight, not the SOURCE_ADMISSION policy interpreter.
- Policy-body grammar is intentionally not invented. The current schema does not define a closed SOURCE_ADMISSION policy-body grammar.
- Registry artifact content hashes are verified, but this increment does not establish external issuer signatures, authority provenance, or cryptographic registry trust.
- Source-candle revision records are typed linkage targets only; the current hash recipe catalog does not define a SOURCE_CANDLE_REVISION record recipe here.
- JSON Schema validation remains a separate validation layer.
- ValidationContext and DatasetManifest links are checked for the implemented reference families, but this is not the complete Validation Context resolver contract or exhaustive requested-range reconciliation.
- No provider/feed is selected. No provider-specific finality grammar, calendar/timezone resolver, acquisition adapter, MT5 adapter, EA, Strategy Tester, AutoTrading, or live trading authorization is added.
- GAP-01 through GAP-12 remain OPEN until their own evidence requirements are independently closed.

## Test coverage authored

The new unit suite covers valid exact-byte payload hashing, raw-payload tampering, missing and wrong-type payloads, record content-hash tampering and malformed hashes, profile reference resolution, missing/ambiguous references, reference-hash mismatch, scope mismatch, unsupported record types, malformed envelopes, and deterministic finding order.

The original 14 evidence-integrity tests and 27 Swing tests passed on the pre-review-fix baseline (41/41). Two regression tests now cover successful resolution of a schema-conformant identifier-only synchronization reference and fail-closed behavior when its target is absent. The corrected code has now passed the official Windows local runner: 27/27 Swing + 16/16 Evidence Integrity = 43/43, with both suite exit codes 0 and the final review-fix marker. The report was generated at `2026-11-23T06:50:20.7288415Z` on commit `68dde4aa7bd074a6bb9fa1e9a835bf8c59034004`.

## Next

The post-fix Windows gate is complete (43/43). Next, continue the schema-to-implementation inventory for remaining typed references and add coverage only where the approved contracts specify exact semantics. SOURCE_ADMISSION policy-body formalization remains a separate subsequent increment.


## Initial Schema-to-Implementation Typed Reference Inventory — 2026-11-23

### Audit boundary and method

This is a source-level inventory, not a new execution or validation result. The audit compared:

- `RP07_EVIDENCE_ARTIFACTS.schema.json` reference definitions and artifact properties;
- the eleven frozen hash recipes in `evidence_hash_contract.py`;
- the RP-01 evidence-integrity preflight in `rp01_evidence_integrity.py`;
- the broader RP-07 Phase 5B-4 semantic resolver in `cross_record_resolver.py`;
- the Phase 5A-2B Dataset Manifest/Coverage contract, Phase 5A-2D Validation Context Resolver contract, and Phase 5B-4B/4G addenda;
- the existing RP-01 evidence-integrity and cross-record resolver test suites.

**Important boundary:** `rp01_evidence_integrity.py` is a narrow integrity/typed-link preflight. It is not the complete resolver. The existing `cross_record_resolver.py` already implements substantial Dataset Manifest, revision-index, coverage, Validation Context, replay, event-bundle, and RP-06 linkage semantics. A missing branch in the RP-01 preflight must not be described as globally unimplemented when the Phase 5B-4 resolver supplies that behavior.

### Family-level inventory

| Reference family / fields | Schema and hash contract | RP-01 preflight | Phase 5B-4 resolver | Inventory result |
|---|---|---|---|---|
| Dataset Manifest: calendar/specification refs | Exact artifact type, ID, version and hash; included in manifest recipe | Resolves both lists | Resolves exact registry artifacts, including scope-level refs | COVERED across layers |
| Dataset Manifest: source revision index | Exact index ID/version/hash; included in recipe | Resolves ID/version only in its limited path | Resolves exact hash/version; checks lineage, feed, count, ordering and selected revisions | COVERED in Phase 5B-4 |
| Dataset Manifest: availability and revision-selection policies | Exact policy ID/version/family/hash; both in manifest recipe | Resolves availability policy only | Resolves both policies, checks exact family and effective interval at cutoff | COVERED in Phase 5B-4 |
| Dataset Manifest: coverage ledger(s) | Exact ledger ID/version/hash; root ref is in recipe; per-scope ledger refs are part of CoverageScope | Not fully resolved | Resolves manifest root and per-scope ledgers; reconciles scope identity, generator version, counts, slots and selected revisions | COVERED in Phase 5B-4 |
| Dataset Manifest: synchronization evidence | Content-addressed typed evidence ref; included in recipe | Not traversed from manifest | Uses content-reference resolution against the declared family, recipe and digest | COVERED in Phase 5B-4, subject to source-specific grammar limits |
| Dataset Manifest: parent manifest | Exact DatasetManifestReference is schema-defined and hash-bound | Not traversed | Exact parent ID/version/hash resolution and parent/output lineage separation | COVERED in Phase 5B4; owner-run Windows validation passed |
| Dataset Manifest: correction_set_refs | Generic RecordReference array is schema-defined and hash-bound | Not traversed | Exact typed SOURCE_CORRECTION resolution in parent/input lineage; availability/cutoff checks; exact Manifest-to-Replay correction-event set reconciliation | COVERED for reference/linkage layer in Phase 5B4; internal SourceCorrection endpoint semantics remain OPEN |
| Dataset Manifest: provenance | Structured Provenance object is included in the manifest hash projection | Hash binds the declared fields only | No provenance-authority/provenance-reference validation found | OPEN; integrity is not authority verification |
| ValidationContextRequest: manifest/replay refs | Exact manifest ref; generic typed RecordReference for replay; both hash-bound | Not resolved by this preflight | Context resolution binds request to exact manifest and replay reference, then resolves replay event under lineage | COVERED in Phase 5B-4 |
| ValidationContextRequest: required policies/contracts | Exact typed references and request hash projection | Not resolved by this preflight | Required policies are included in exact policy-set checks; contracts are resolved and required as RESOLVED components | COVERED in Phase 5B-4 |
| ValidationContextRequest: source event bundle refs | Bundle ID/version/hash; request recipe includes the field | Not resolved by this preflight | Dedicated transport resolver pins exact top-level bundle identity and recomputed bundle digest; v1 rejects unsupported multi-bundle composition | COVERED in Phase 5B-4B/4G |
| ValidationContext: context_request_id | Identifier in schema and context hash projection | Not traversed | Resolves exact request, checks one-request/one-context use and request/context field equality | COVERED in Phase 5B-4 |
| ValidationContext: replay manifest | Generic RecordReference; conditionally required for corrected replay; hash-bound | Not traversed | Requires exact request/context agreement and resolves replay event; checks corrected/as-known mode and correction event links | COVERED in Phase 5B-4 |
| ValidationContext: RP-06 evidence refs | Typed RP-06 event IDs; included in context recipe | Not traversed | Resolves exact event IDs in the declared lineage and checks availability against context cutoff | COVERED in Phase 5B-4 |
| ValidationContext: component_resolutions | One-of typed resolved reference; included in context recipe | Not traversed | Enforces component completeness, unique component IDs, RESOLVED target presence, non-RESOLVED reason codes, and exact component target resolution | COVERED in Phase 5B-4 |
| Source Revision Index entries | Entry structure is hashed as part of index recipe; selected entries require admission refs | Checks feed scope and selected admission ref only | Checks count/order, scope, time/cutoff, calendar/spec references, selected revision/admission and ledger reconciliation | COVERED in Phase 5B-4 for implemented checks |
| Coverage Ledger expected slots | Slot arrays are hash-bound; admitted slots require candle revision ID | No ledger traversal | Recomputes counts and reconciles admitted slot revisions with selected index entries | COVERED in Phase 5B-4 |
| Coverage Ledger non-trading intervals | Interval structure is hash-bound; exceptional closure requires `closure_evidence_ref` identifier | No ledger traversal | No direct resolution of `closure_evidence_ref` found | OPEN |
| Generic RecordReference / DomainEventReference / RP06EventReference | Schema supplies typed record family and ID; not all families have individual evidence hash recipes | Only selected RP-01 families are resolved | Dedicated event resolver resolves by exact event type/ID and lineage; exact event-ID mode is used for RP-06 records | COVERED for supported event families; generic arbitrary record families remain constrained by the transport/schema union |
| ContractReference and EventBundleReference | Contract and bundle identities are content-addressed; not part of the eleven evidence-record recipes | Not resolved by this preflight | Dedicated exact contract-artifact and source-event-bundle resolvers exist | COVERED in Phase 5B-4B |
| Provenance / external authority | Provenance fields are present in schema/hash projections | No authority proof | No issuer-signature or authority proof in the inspected resolver | OPEN by design; a content hash alone does not establish publisher authority |

### Confirmed implementation separation

1. `rp01_evidence_integrity.py` currently handles exact raw payload bytes, evidence-record hashes, duplicate typed identities, selected profile/admission/synchronization links, and selected feed/instrument/timeframe/bar-key scope checks.
2. `cross_record_resolver.py` is the existing broader semantic resolver. Its Dataset Manifest and Context paths cover many links absent from the RP-01 preflight; these are not to be duplicated blindly in Increment 2.
3. The eleven content-hash recipes include `DATASET_MANIFEST`, `SOURCE_REVISION_INDEX`, `COVERAGE_LEDGER`, `VALIDATION_CONTEXT_REQUEST`, and `VALIDATION_CONTEXT`. Recipe inclusion binds the declared value but does not, by itself, resolve the referenced target or prove external authority.
4. `RecordReference` is structurally generic. A reference must be dispatched only through a supported typed family/contract; do not infer a target record family or hash recipe from an arbitrary identifier.
5. The existing 43/43 Windows result remains the RP-01 post-review-fix validation result. This inventory was performed by source inspection only; no tests were rerun and no implementation behavior was changed by this audit.

### Open gaps to carry forward

- SourceCorrection internal original/corrected revision resolution, logical-key/source-lineage equality and endpoint content-hash consistency; implement in a dedicated RP-01 specialist, not the generic Phase 5B4 resolver.
- Correction provenance trust: `correction_provenance.provenance_reference` has no frozen target-family/hash/authority grammar.
- Explicit validation of `Provenance.authority_evidence_ref` and CalendarClosure `provenance_ref`; keep issuer authority distinct from content integrity.
- Resolution/validation of `NonTradingInterval.closure_evidence_ref` and `CalendarArtifact.exceptional_closure_evidence_refs` for evidenced exceptional closures.
- Complete consumer-to-resolver inventory for generic RecordReference, DomainEventReference and RP06EventReference families.

No schema or implementation gap is closed by this inventory. GAP-01 through GAP-12 remain OPEN unless separately closed with their own required evidence.


## Parent Manifest and Correction-Set Linkage — IMPLEMENTED / PHASE5B4 WINDOWS VALIDATED

### Normative basis

The implementation follows these already-approved contracts:

- Phase 5A-2b: a corrected dataset has a distinct output lineage, identifies its exact parent Manifest/lineage, pins its exact correction set, and cannot include a correction unavailable by its evaluation cutoff.
- Phase 4E: every correction identity resolves as a typed `SOURCE_CORRECTION` record in the permitted input/correction lineage; corrected replay declares exact correction event IDs.
- Phase 4B: source corrections retain source lineage and, for observed receipt, carry `correction_source_received_time`.
- Phase 4D: corrected replay is immutable and isolated from its input/as-known lineage.

### Implemented in `cross_record_resolver.py`

1. Resolve `parent_manifest_ref` by exact Manifest ID, version and content hash.
2. Check the declared `parent_dataset_lineage_id` against the resolved parent and reject a corrected output that reuses its parent's lineage.
3. Resolve each Manifest `correction_set_refs` entry as exact typed `SOURCE_CORRECTION` in the declared parent/input dataset lineage.
4. Reject wrong reference families, duplicate correction references, missing targets, source-feed mismatch, unproven/non-observed correction availability, backdated availability, and corrections whose receipt/availability exceeds the Manifest cutoff.
5. Compare the resolved correction event IDs from the Manifest with the Replay Manifest's exact `correction_event_ids` set.
6. Resolve each Replay correction by exact event ID and require its event type to be `SOURCE_CORRECTION` and its dataset lineage to belong to the Replay Manifest's declared input lineage set. This corrects the previous erroneous attempt to resolve source corrections against the corrected output lineage.

### Regression coverage authored

- 13 focused unit tests for exact parent resolution, parent-lineage integrity, correction-set typed resolution, fail-closed cases, observed-receipt/cutoff rules, and replay correction-set equality/input-lineage constraints.
- 1 end-to-end corrected-manifest fixture test through schema, hash and Dataset Manifest validation.
- Cross-record unit suite expected count updated from 63 to **77** in `Run-Phase5B4ValidationWithClipboard.ps1`.

**Execution status: PASSED for the Phase 5B4 linkage scope.** The owner-run Windows runner synchronized commit `7f3e1f117c1ed88cd5107e74cff768551508c1c9`, executed 77/77 cross-record tests, and passed the positive Context, Model A/B and empty-bundle fail-closed smoke gates. Final marker: `PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED`; full evidence is recorded in `RP07_PHASE_5B4_IMPLEMENTATION_VALIDATION.md`.

**Scope qualification:** the existing corrected-manifest fixture proves parent/manifest correction-set reference resolution, not the internal SourceCorrection original/corrected revision endpoints or their hash consistency. Those semantics remain OPEN and are assigned to a dedicated RP-01 specialist validator.

### Explicit remaining gaps

- SourceCorrection original/corrected endpoint linkage, logical-key/source-lineage equality and endpoint hash consistency require a dedicated RP-01 semantic validator.
- Correction provenance trust remains OPEN: `provenance_reference` has no frozen target family/hash/authority-verification grammar.
- `Provenance.authority_evidence_ref`, CalendarClosure `provenance_ref`, CalendarArtifact `exceptional_closure_evidence_refs`, and `NonTradingInterval.closure_evidence_ref` remain opaque identifiers without frozen target-family/hash/time/authority contracts. Do not invent one.
- Remaining generic RecordReference and replay/event reference families require a complete consumer-to-resolver inventory.

No GAP-01 through GAP-12 is closed by this implementation alone. No provider/feed/broker is selected and no EA, Strategy Tester, AutoTrading or live-trading authorization is implied.
