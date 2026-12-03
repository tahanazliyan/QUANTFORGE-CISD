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

### 3.3 Cross-contract approval/provenance inventory

The same generic `$defs/Provenance` object is reused across three materially different roles; the role-specific contracts do not yet provide a separate approval-evidence grammar:

| Consumer | Normative source | What is established | What remains unspecified |
|---|---|---|---|
| `RegistryArtifactBase.provenance` | Phase 5A-2a §§3, 4 and 6 | Registry artifact provenance must carry issuer/source, publication/version, acquisition details and authority evidence; Policy artifacts explicitly require authority/approval provenance. | Authority target family, issuer/delegation binding, authenticated approval identity, verification procedure and point-in-time authority validity. |
| `SourceCapabilityProfile.approval_provenance` | Phase 5A-2c §§3, 5 and 13 | The schema requires an approval-provenance object; source capability profiles declare feed/adapter/scope/finality/receipt/revision/synchronization capabilities. Phase 5A-2c lists defining the immutable profile grammar and approval provenance as a future contract step. | The approval grammar is not frozen. The shared Provenance object does not identify an approver credential, approval record family, signature, trust root, delegation chain, revocation state or effective approval interval. |
| `DatasetManifest.provenance` | Phase 5A-2b §§3, 8 and 12 | Manifest provenance records producer/creation context, source publication/acquisition references and authority evidence; the contract explicitly says content integrity does not prove publisher authority. | Independent evidence that the named producer/publisher was authorized for the declared source, dataset and time scope. |

The schema requires only `authority_name` and `source_reference` inside Provenance. `authority_evidence_ref` is optional and remains an opaque Identifier. Requiring the outer `approval_provenance` object on SourceCapabilityProfile does not make its inner authority proof resolvable or authentic.

The Phase 5A-2c finality classes (`PROVIDER_EXPLICIT_FINALITY`, `APPROVED_ADAPTER_RULE`, `UNPROVEN`, `CONFLICTED`) classify the strength/status of source-finality evidence. They do not themselves authenticate who approved a Source Capability Profile or establish that the provider is entitled to issue the asserted data. Source finality, acquisition receipt and publisher/approver authority remain separate proof dimensions.

The project-internal Technical Decision Authority policy delegates technical design/implementation decisions to the project technical lead. That internal delegation is not an external provider, calendar publisher or timezone-data publisher credential and cannot satisfy any of the three provenance consumers.

**Disposition:** OPEN. Preserve one shared provenance data structure for now, but do not infer a universal approval object or implement verification from its current fields. A future source-neutral contract must explicitly define role-specific subject/scope and authority binding while retaining distinct consumer semantics.

### 3.4 Timezone database identity versus provenance

The `CalendarTimezone` schema pins `iana_timezone`, `tzdb_release`, `tzdb_artifact_hash`, resolver identity/version and ambiguous/nonexistent local-time rules. Phase 5A-2a also requires the market schedule and its publisher/authority to have provenance separate from the timezone rule set.

The inspected `CalendarTimezone` object has no explicit source/publisher/acquisition-provenance reference for the timezone database artifact. Its cryptographic hash identifies the pinned bytes; by itself it does not establish who published those bytes, how they were acquired, or whether the publisher/source was authoritative. The inspected contract does not fully specify whether this provenance is supplied by a separate evidence record or by another governed artifact.

**Disposition:** OPEN / contract clarification required. Do not conflate timezone-data byte identity with timezone-data publisher authenticity, and do not reuse market-calendar publisher provenance as timezone-database provenance without an explicit contract.

## 4. Calendar and non-trading closure evidence

The schema currently exposes three distinct identifier paths:
- `CalendarClosure.provenance_ref`;
- `CalendarArtifactBody.exceptional_closure_evidence_refs[]`;
- `NonTradingInterval.closure_evidence_ref`, conditionally required for `EVIDENCED_EXCEPTIONAL_CLOSURE`.

The Phase 5A-2a contract requires authoritative evidence for exceptional closures; the Phase 5A-2b contract distinguishes scheduled closures from evidenced exceptional closures and unresolved non-trading intervals. Neither contract, as currently frozen, defines an exact target-family/hash contract connecting these three fields.

**Disposition:** OPEN. Do not assume the three fields share one target family or that a generic record ID alone proves a closure. A future contract must define target identity, source authority, effective interval, timezone/calendar scope, evidence hash and cutoff semantics before resolver implementation.

### 4.3 Calendar closure time grammar cross-check

The schema already gives `CalendarSessionWindow.local_open` and `local_close` a strict `HH:MM` grammar and fixes their boundary convention to `[open,close)`. By contrast, `CalendarClosure.local_start` and `local_end` remain generic `Identifier` values. `NonTradingInterval.interval_start` and `interval_end` are canonical UTC timestamps.

These three representations are not self-bridging. The current contract/schema does not define how a closure endpoint is encoded as a local date plus wall-clock time, how it binds to the containing CalendarTimezone, how ambiguous/nonexistent DST endpoints are resolved, or how the exact UTC interval is derived and compared with a CoverageLedger interval. The session-window `HH:MM` grammar cannot simply be copied to closure endpoints because closures may span dates.

**Disposition:** OPEN. The calendar contract must define a date-aware local endpoint grammar, timezone binding, DST fold/gap policy, interval boundaries and deterministic UTC derivation before closure resolution is implemented. Do not parse the current Identifier values heuristically.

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


### 3.1 Provenance schema consumer inventory

The current RP07_EVIDENCE_ARTIFACTS.schema.json defines $defs/Provenance with:

- required authority_name and source_reference;
- optional authority_evidence_ref, publication_time, acquired_at, and publisher_version;
- authority_evidence_ref is only an Identifier, not a typed/hash-bearing evidence reference.

The exact schema consumers are:

| Consumer path | Meaning / current boundary |
|---|---|
| RegistryArtifactBase.provenance | Common provenance for Calendar, Instrument Specification and Policy registry artifacts. |
| SourceCapabilityProfile.approval_provenance | Approval provenance for a source capability profile. |
| DatasetManifest.provenance | Producer, creation context, source publication/acquisition and authority evidence for a dataset manifest. |

Phase 5A-2a requires registry provenance to cover issuer/source, publication/version, acquisition and authority evidence. It separately requires provenance for the market schedule/publisher and for timezone database provenance. Phase 5A-2b requires Dataset Manifest provenance and explicitly states that content integrity does not prove publisher authority.

The inspected generic resolver has no consumer-specific resolution path for Provenance.authority_evidence_ref. It therefore does not establish:
- which immutable record family is the authority target;
- the exact target identity/version and content-hash recipe;
- issuer-to-authority binding or delegation;
- signature/authentication verification, key identity or revocation semantics;
- publication/receipt availability and evaluation-cutoff eligibility.

**Disposition:** OPEN / opaque authority identifier. Preserve it as unresolved evidence metadata; do not silently reinterpret it as SourceEvidenceReference, RegistryArtifactReference, RecordReference or a cryptographic signature object.


### 3.2 Authority target-family availability check

The inspected 70-definition RP-07 evidence-artifact schema contains no dedicated AuthorityEvidence record definition. Its SourceEvidenceReference union is limited to source observations, source admission/synchronization assessments, source capability profiles, source revision indexes, coverage ledgers and dataset manifests. RegistryArtifactReference is limited to Calendar, Instrument Specification and Policy artifacts.

Accordingly, neither reference family currently supplies a normative target for an external issuer/authority proof. Reusing SourceObservation or a registry artifact as authority proof would conflate source/acquisition evidence or the governed artifact itself with independent evidence of the publisher's authority.

**Disposition:** no existing target family is approved by the inspected schema. A future target may be introduced only through an explicit contract and schema change defining the authority subject, issuer/delegation relation, immutable identity, integrity recipe, authenticity verification and point-in-time applicability. No target is selected in this audit.

### 4.2 Calendar local-time representation gap

The current CalendarClosure schema declares local_start and local_end as generic Identifier values. The Phase 5A-2a contract requires explicit closure effective dates, provenance, timezone/DST behavior and boundary inclusion/exclusion; the Phase 5A-2b contract requires an exact applicable interval for exceptional closure evidence.

The current schema shape does not itself constrain:
- a canonical local date/time lexical grammar;
- whether each endpoint is date-only or local wall-clock time;
- timezone binding to the containing CalendarTimezone;
- ambiguous/nonexistent local-time resolution at the closure endpoints;
- interval boundary convention and validation of start-before-end;
- deterministic conversion to the exact UTC effective interval used by a CoverageLedger NonTradingInterval.

This is a schema/contract gap distinct from the opaque evidence-reference target gap. It must not be repaired by silently treating Identifier values as UTC timestamps or by relying on the host timezone.

**Disposition:** OPEN. The calendar contract/schema must freeze the local-time value grammar, timezone binding, DST resolution, interval boundary semantics and canonical UTC applicability derivation before a closure resolver can be implemented.

### 4.1 Calendar closure field-by-field inventory

The schema has three distinct paths with different structural roles:

| Schema path | Structural rule | Contract role | Resolver status |
|---|---|---|---|
| CalendarArtifactBody.scheduled_closures[].provenance_ref | Required Identifier within each CalendarClosure. | Provenance pointer attached to a calendar closure record. | No typed target, version/hash or authority resolution contract. |
| CalendarArtifactBody.exceptional_closure_evidence_refs[] | Optional array of Identifier values. | Calendar-level references for exceptional closure evidence. | No target family, exact identity tuple, hash or applicability resolver. |
| CoverageLedger.non_trading_intervals[].closure_evidence_ref | Required only when disposition is EVIDENCED_EXCEPTIONAL_CLOSURE; prohibited for SCHEDULED_CLOSURE. | Exact evidence pointer for a particular non-trading interval. | No contract mapping this pointer to the calendar-level list or to an immutable evidence target. |

These fields MUST NOT be collapsed into one interchangeable reference type. In particular:
- CalendarClosure.provenance_ref is not proven to be the same thing as an exceptional-closure evidence record.
- Membership in exceptional_closure_evidence_refs does not by itself bind a particular ledger interval.
- A NonTradingInterval.closure_evidence_ref string does not prove authority, exact effective interval, timezone/calendar applicability or point-in-time availability.
- Scheduled closures and evidenced exceptional closures remain distinct dispositions; a source-data gap cannot be promoted to a closure.

Phase 5A-2a requires authoritative support for exceptional closures and provenance/effective dates for exceptions. Phase 5A-2b requires an exact resolvable evidence reference and applicability interval, and states that unresolved intervals block the affected scope.

**Disposition:** OPEN. Before implementation, a normative contract must define (a) target family and immutable identity, (b) evidence content/hash recipe, (c) issuing authority and authenticity/verification basis, (d) calendar/instrument/feed/timezone applicability, (e) effective interval and boundary convention, and (f) publication/receipt/availability and cutoff semantics. It must also explicitly define whether and how the three paths relate; no implicit equality or list-membership inference is permitted.

### 5.1 Generic consumer-to-resolver inventory (current inspected schema)

| Reference family | Exact schema consumer(s) | Current resolver path | Constraints / disposition |
|---|---|---|---|
| RecordReference | ValidationContextRequest.replay_manifest_ref; ValidationContext.replay_manifest_ref; DatasetManifest.correction_set_refs[] | Replay is resolved as a typed domain event in the Context dataset lineage; correction-set entries are constrained to SOURCE_CORRECTION and resolved in the declared parent/input lineage. | Not a universal family-agnostic fallback. Unsupported correction record types are rejected; duplicate refs, missing parent lineage, feed mismatch, receipt/availability and cutoff failures are reported. |
| DomainEventReference | Only through ContextComponentReference.oneOf | Context component dispatch resolves by exact event family + record ID + dataset lineage; ambiguous lineage-free resolution fails. | Keep exact event-family and lineage checks. No generic event-ID-only acceptance. |
| RP06EventReference | ValidationContext.rp06_evidence_refs[] | Exact RP-06 event-ID resolution with declared dataset lineage; availability must be known and no later than Context cutoff. | Separate from ordinary DomainEventReference resolution; RP-06 dependency closure semantics remain the RP-06 specialist's responsibility. |
| ContextComponentReference | ComponentResolution.resolved_ref | Dispatched by exact typed shape to registry, policy, manifest, revision index, coverage ledger, source profile, content-addressed evidence, domain event or contract resolution. | Unsupported typed shapes fail closed. A RESOLVED component must carry a typed target that re-resolves; non-RESOLVED components cannot claim one. |
| SynchronizationRecordReference | SourceAdmissionAssessment.synchronization_assessment_ref | resolve_unhashed_record_reference requires exactly one record for the declared family/ID, followed by feed/instrument/timeframe/index/scope/readiness checks. | This is a dedicated exact-unique record path, not permission to use unhashed references as a generic substitute for typed/hash-bearing refs. |
| Content-addressed typed references | Context component references and dedicated evidence-reference arrays | resolve_content_reference requires exact family, record ID, declared hash recipe and matching target content hash; unique match required. | Existing recipe registry is authoritative; unknown recipes/families do not receive inferred hashes. |
| Registry / Policy / Contract / Manifest / Index / Ledger references | Dedicated fields in Context, Manifest, Replay and registry consumers | Dedicated resolvers bind exact immutable IDs/versions and required hashes; policy resolution additionally checks body identity/family. | Keep family-specific scope/effective-time checks. |

Source inspection confirms that the current cross_record_resolver.py already implements several of these exact paths. The audit does not authorize replacing them with one generic resolver or broadening accepted record_type values.

### 5.2 Confirmed non-resolution boundaries

The current generic resolver does not resolve the opaque authority/closure identifiers listed in §§3.1 and 4.1. The existence of resolve_unhashed_record_reference does not close these gaps: its current observed consumer is the dedicated synchronization-assessment reference, where the expected record family and follow-on scope checks are known.

No new implementation is justified until the relevant target grammar and authority contract are frozen.

## 6. Work package sequence

1. Implement and test the dedicated RP-01 SourceCorrection endpoint validator against the existing Phase 4B / 5A-2b contracts.
2. Keep correction provenance trust OPEN until a target-family and authority-verification contract is approved.
3. Freeze a source-neutral authority-evidence target/verification contract for the three Provenance consumers; explicitly resolve SourceCapabilityProfile approval semantics and timezone-database publisher provenance before implementing a resolver.
4. Freeze the distinct CalendarClosure, exceptional-closure-list and NonTradingInterval evidence relationships, including target/hash/authority/scope/effective-time/cutoff semantics; separately freeze CalendarClosure local-time grammar and UTC applicability derivation.
5. Complete and maintain the consumer-to-resolver matrix; preserve existing exact lineage-specific resolver paths and fail-closed unsupported references.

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

## 8. Current-HEAD freshness check and progress-model validation — 2026-11-23

This addendum preserves the original audit baseline above. It does not rewrite the historical baseline or claim that the audit itself ran at the latest commit.

### 8.1 Repository delta since the audit baseline

- Historical audit baseline: `a080504fa369ff054ae8111703d0a919c470d2b5`.
- Current branch HEAD before this addendum: `91ffbcd3e20615b806889f89b56a4fdee8334fd7`.
- GitHub comparison: 16 commits ahead, 0 behind.
- The intervening file set is limited to README/progress-model documentation, handoff/roadmap/knowledge-index updates, the typed-reference audit itself, RP-01 SourceCorrection implementation/tests/runner, and project-progress renderer/tests.
- No normative RP-07 evidence schema or Phase 4B / Phase 5A-2a..2d contract file changed in this interval. Therefore the authority/provenance and calendar-closure contract gaps recorded in §§3–4 remain applicable to the current source baseline.

### 8.2 Owner-run project progress tool validation

Owner-provided Windows report confirms:
- branch: `assistant/direct-development`;
- tested HEAD: `91ffbcd3e20615b806889f89b56a4fdee8334fd7`;
- working tree: `CLEAN`;
- renderer unit tests: 6/6 passed;
- README/model check: `PROJECT_PROGRESS_README_IN_SYNC`;
- final marker: `PROJECT_PROGRESS_MODEL_VALIDATION_PASSED`.

This validates only the engineering progress-model renderer and its README synchronization. It does not validate any RP-01..RP-07 semantic contract, strategy behavior, provider finality, EA, MT5 integration, Strategy Tester or trading readiness.

The Safe Sync output was captured as PowerShell formatting records (`FormatStartData`, `FormatEntryData`, etc.) rather than normalized text. Git branch/HEAD/working-tree checks and subsequent tests independently passed; the report-capture formatting should be corrected in the runner invocation before relying on its human-readable Sync transcript.

### 8.3 External standards scan — candidate building blocks only

A non-normative standards scan identified:
- W3C Verifiable Credentials Data Model v2.0 as a model for issuer claims and machine-verifiable credential integrity. Its trust model explicitly leaves the verifier's decision about which issuers to trust, and for which purposes, outside the data model.
- IETF RFC 7515 (JWS) as a standard representation for signed/MAC-protected content.
- IETF RFC 3161 as a timestamp-token protocol for evidence that a datum existed before a stated time.

These standards are candidate building blocks, not adopted QUANTFORGE contracts. A valid signature proves control of a signing key under a verification method; it does not independently establish that the key holder is authorized for a specific provider, calendar, dataset, feed, instrument, time interval or claim. The project must separately define trust-anchor/issuer authorization, delegation, revocation/status, scope and point-in-time validity. RFC 3161 time-stamping can support proof-of-existence but does not establish the truth or authority of the timestamped claim.

References:
- W3C VC Data Model v2.0: https://www.w3.org/TR/vc-data-model/
- RFC 7515 (JWS): https://www.rfc-editor.org/rfc/rfc7515.html
- RFC 3161 (TSP): https://www.rfc-editor.org/rfc/rfc3161.html

### 8.4 Updated audit disposition

No authority target family, cryptographic suite, trust-anchor model, closure evidence target, local closure-time grammar or resolver behavior is selected by this addendum. The next design increment remains contract-first:
1. separate evidence integrity/authenticity from authority authorization;
2. define role-specific subject/scope bindings for the three Provenance consumers;
3. define timezone-data publisher provenance separately from market-calendar publisher provenance;
4. define the three closure-reference relationships and date-aware local endpoint semantics;
5. preserve exact lineage/cutoff behavior and existing fail-closed resolver paths.

No resolver implementation is authorized by this addendum. GAP-01 through GAP-12 remain OPEN; no Provider, Broker or feed is selected; no EA/MT5/Strategy Tester/AutoTrading/live-execution authorization is implied.



## 9. Step 1.7 addendum — Typed target and immutable identity review

- Review branch HEAD: `eecdd08b73b7802f29fdeebd9e5767ffb6a9eb86`.
- Reviewed schema: `docs/04_SCHEMAS/RP07_EVIDENCE_ARTIFACTS.schema.json`.
- Reviewed proposal: `docs/04_SCHEMAS/RP07_AUTHORITY_EVIDENCE_AND_PROVENANCE_CONTRACT_PROPOSAL.md`.
- This is a source/schema design addendum; no code, Schema, resolver or test was changed/run by this step.

### 9.1 Confirmed structural distinctions

`Identifier` is only a non-empty string. `RecordReference` contains a record family/type and record ID but no version/hash. Existing typed reference families vary: ContractReference binds contract ID/version/content hash; RegistryArtifactReference binds a constrained artifact family, ID/version/content hash; SourceEvidenceReference binds a constrained record family, record ID, recipe version and content hash. Other family-specific references use their own projections. Their shapes are not interchangeable and do not establish a universal identity grammar.

Opaque identifiers still include:
- `Provenance.authority_evidence_ref`;
- `CalendarClosure.provenance_ref`;
- `CalendarArtifactBody.exceptional_closure_evidence_refs[]`;
- `NonTradingInterval.closure_evidence_ref`.

The inspected schema has no standalone AuthorityEvidence, AuthorityTrustProfile, AuthorityVerificationAssessment or dedicated Delegation Evidence target family. `CalendarTimezone.tzdb_artifact_hash` is a digest field, not a typed reference to a timezone distribution/runtime artifact.

### 9.2 Identity model boundaries

Keep target family, stable ID, immutable version/revision, content digest, hash recipe/canonicalization, lineage, retrieval URI and semantic claim/scope as distinct dimensions. URI is a locator, not identity. Digest proves content equality only under its declared recipe; it does not identify semantic target family or establish authority. Lineage is a relationship graph, not a substitute for target identity. Same ID across versions and same digest across semantic families must not be silently conflated.

### 9.3 Proposed fail-closed reference rules

1. Dispatch only through an explicit target-family allowlist and family-specific identity projection.
2. Reject unsupported family, cross-family substitution, ambiguous/duplicate matches, missing targets and version/digest mismatch.
3. Treat aliases, case/normalization variants and mutable URI redirects as unresolved unless a future frozen grammar defines deterministic handling.
4. Check lineage and scope separately after identity resolution.
5. Reject orphan evidence and cyclic dependency references where the future graph contract prohibits cycles.
6. Do not add a generic resolver until reference grammar, target families, exact identity projections and approved hash recipes are frozen.
7. Never infer a hash recipe or canonicalization from a neighboring reference family.

### 9.4 Calendar closure paths remain distinct

The scheduled closure's per-record `provenance_ref`, Calendar-level `exceptional_closure_evidence_refs[]`, and interval-specific `closure_evidence_ref` for `EVIDENCED_EXCEPTIONAL_CLOSURE` are not interchangeable. Calendar-list membership does not prove that a particular ledger interval is covered. No implicit equality, interval binding, or authority inference is permitted. Scheduled closure remains distinct from evidenced exceptional closure; missing data is not closure.

### 9.5 Stage 3 golden-vector candidates

Wrong target family; same ID/different version; same digest/different semantic target; mutable URI; missing target; duplicate identity; alias/case/normalization ambiguity; unsupported target family; multiple resolution candidates; content hash mismatch; orphan evidence; reference cycle; valid identity but invalid lineage; version/hash cross-pair; and exceptional evidence listed at Calendar level but not bound to the exact ledger interval.

Expected outputs/reason codes remain for Stage 3. This addendum does not select an identity tuple, URI policy, hash recipe, canonicalization, schema shape or resolver implementation.

### 9.6 Disposition

Step 1.7 is COMPLETE as a PROPOSED / NON-NORMATIVE design inventory only. Steps 1.8–1.10 remain OPEN. No Schema or resolver implementation is authorized. No tests were executed. GAP-01 through GAP-12 remain OPEN; no provider/feed/broker or live-trading readiness is implied.


## 10. Step 1.8 addendum — Consumer integration and migration review

- Review baseline: branch `assistant/direct-development`, HEAD `b58f76dbacf75bf97580d6b0f79c487924c66bfc`.
- Sources reviewed: current RP-07 Evidence Artifacts schema; Phase 5A-2a Registry Artifact contract; Phase 5A-2b Dataset Manifest/Coverage contract; Phase 5A-2c Source Admission/Finality contract; prior typed-reference audit and Authority proposal.
- Audit mode: read-only source/schema/contract comparison. No implementation or test execution.

### 10.1 Consumer mapping

**RegistryArtifactBase.provenance**
- Subject identity already consists of the exact artifact family/type, artifact ID, artifact version and registry content hash under its existing recipe.
- The authority claim for publishing that artifact must bind to this exact subject.
- Policy approval is a distinct claim from artifact publication. Calendar publisher authority is also distinct from the authority of the embedded timezone-data publisher and from any closure-specific issuer.
- The common Provenance object cannot be presumed to encode multiple independent claims merely because it is present.

**SourceCapabilityProfile.approval_provenance**
- The approval subject is the exact profile identity/version/content hash under its own profile recipe, including source feed, adapter/version, applicability scope and capability declarations.
- Required presence of the outer Provenance object is not equivalent to proof of authenticated approval; the inner authority evidence reference remains optional and opaque.
- `APPROVED_ADAPTER_RULE` classifies a source-finality evidence basis. It does not prove that the Source Capability Profile was approved by an authorized issuer.

**DatasetManifest.provenance**
- Manifest producer authority binds to the exact immutable manifest snapshot.
- It does not blanket-authenticate every nested source feed, observation, candle revision, registry artifact, policy, Source Revision Index, Coverage Ledger, synchronization assessment or correction record.
- Each dependency keeps its own typed identity, integrity, authority and point-in-time eligibility checks. A manifest's producer claim is not source publisher authority.

### 10.2 Calendar/timezone consumer edges

- `CalendarClosure.provenance_ref` is associated with a scheduled closure entry in a particular Calendar artifact.
- `exceptional_closure_evidence_refs[]` is a Calendar-level evidence list and does not prove coverage of a particular ledger interval.
- `NonTradingInterval.closure_evidence_ref` is the exact evidence pointer for an `EVIDENCED_EXCEPTIONAL_CLOSURE` interval; it is prohibited for `SCHEDULED_CLOSURE`.
- The relation between these three references remains unresolved and must be explicit in a future contract.
- IANA release, downstream distribution artifact, runtime data actually loaded and market Calendar publisher remain separate provenance subjects.

### 10.3 Backward compatibility and hash migration risks

- Existing records must not be rewritten or reinterpreted by guessing the target family or role from opaque identifiers or descriptive names.
- Legacy records without exact authority proof remain structurally valid where their old schema allows them, but semantically authority-unverified. This does not globally decide accept/reject; the consuming policy must do so explicitly.
- Future typed fields require explicit schema/contract versioning and a deterministic migration policy. An invalid typed reference must not silently fall back to an opaque legacy alias.
- Registry, Dataset Manifest and Source Capability Profile have independent hash recipes/projections. Adding hashed provenance content requires recipe versioning and known-answer vectors for each affected family; old records remain interpreted under old recipes.
- No old hash is recalculated using a future recipe; no in-place rewrite of historical evidence is allowed.

### 10.4 Step 1.8 disposition

Step 1.8 is COMPLETE as PROPOSED / NON-NORMATIVE consumer mapping and migration analysis. No Schema, Resolver, hash recipe, cryptographic profile or migration code changed. No tests were run. Failure-state/reason-code taxonomy is deferred to Step 1.9. GAP-01 through GAP-12 remain OPEN.


## 11. Step 1.9 addendum — Authority / Provenance failure model

This is a design-only addendum. It defines candidate failure domains and propagation boundaries; it does not change the existing source-code audit findings or authorize implementation.

### Failure taxonomy (candidate, non-normative)

| Domain | Candidate reason codes | Meaning |
|---|---|---|
| Reference / identity | `REF_TARGET_MISSING`, `REF_FAMILY_UNSUPPORTED`, `REF_AMBIGUOUS`, `REF_IDENTITY_MISMATCH`, `REF_VERSION_MISMATCH`, `REF_HASH_MISMATCH`, `REF_MUTABLE_LOCATOR`, `REF_DUPLICATE_IDENTITY` | Target absent, unsupported, non-unique, or not the exact immutable subject |
| Integrity / signature | `INTEGRITY_UNVERIFIABLE`, `INTEGRITY_MISMATCH`, `HASH_RECIPE_UNSUPPORTED`, `SIGNATURE_INVALID`, `SIGNATURE_UNAVAILABLE`, `KEY_BINDING_UNESTABLISHED` | Byte/content integrity or cryptographic verification failure |
| Authority / delegation | `ISSUER_UNTRUSTED`, `ISSUER_NOT_AUTHORIZED`, `ROLE_MISMATCH`, `SCOPE_MISMATCH`, `DELEGATION_MISSING`, `DELEGATION_INVALID`, `DELEGATION_EXPIRED`, `SUBDELEGATION_NOT_ALLOWED`, `KEY_REVOKED`, `TRUST_STATUS_CONFLICTED` | Identity may be known, but authority chain/role/scope is absent, invalid or conflicting |
| Time / knowledge | `EVIDENCE_AFTER_CUTOFF`, `EFFECTIVE_INTERVAL_MISMATCH`, `REVOCATION_TIME_UNRESOLVED`, `TIMESTAMP_AUTHORITY_UNTRUSTED`, `CLOCK_PROVENANCE_UNRESOLVED` | Evidence is late, temporally inapplicable or cannot be ordered reliably |
| Graph / lineage | `LINEAGE_MISMATCH`, `EVIDENCE_ORPHANED`, `REFERENCE_CYCLE`, `DEPENDENCY_UNAVAILABLE` | Exact identity may resolve, but required dependency graph is invalid or incomplete |
| Consumer semantics | `CLAIM_SUBJECT_MISMATCH`, `CLAIM_TYPE_UNSUPPORTED`, `REQUIRED_EVIDENCE_ABSENT`, `CALENDAR_INTERVAL_NOT_BOUND`, `SOURCE_GAP_NOT_CLOSURE` | Evidence does not prove the precise consumer claim |

Reason-code strings are candidates only. Their namespace, stability, payload schema and versioning must be reviewed in Step 1.10 / Stage 3 before normative adoption.

### Proposed result axes (must remain orthogonal)

- Integrity: `MATCHED / MISMATCHED / UNVERIFIABLE`.
- Signature: `VALID / INVALID / UNAVAILABLE / UNSUPPORTED`.
- Identity binding: `ESTABLISHED / NOT_ESTABLISHED / CONFLICTED`.
- Issuer authorization: `AUTHORIZED / UNAUTHORIZED / INDETERMINATE`.
- Temporal eligibility: `ELIGIBLE / INELIGIBLE / INDETERMINATE`.
- Reference resolution: `RESOLVED / MISSING / AMBIGUOUS / UNSUPPORTED / MISMATCHED`.
- Claim assessment: candidate `VERIFIED / REJECTED / INDETERMINATE / UNVERIFIABLE`.

A valid signature must not mask an unauthorized issuer; a failed signature check must not be reported as a content-hash mismatch; and a missing artifact must not be reported as proof that the artifact is invalid. The final claim result is derived from required axes, not by collapsing them into one Boolean.

### Failure handling and propagation rules

1. **Fail closed at the claim boundary.** A required proof that is missing, unsupported, ambiguous, mismatched, late or outside scope cannot support the claim.
2. **Do not globally fail unrelated claims.** Propagate a failure only along explicit required dependency edges. A failure in one optional or independent claim does not automatically invalidate another consumer.
3. **Required dependency failure blocks the affected scope.** If a required authority/evidence dependency is unresolved, block the exact artifact, interval, feed, instrument or evaluation scope that depends on it; do not silently widen the block to unrelated scopes.
4. **Quarantine is not acceptance.** Quarantine preserves the artifact for investigation while preventing it from satisfying a required proof. It must not be treated as a successful resolution.
5. **No fallback by guess.** No alias, latest-version lookup, URI redirect, family substitution, legacy opaque-ID fallback or alternate hash recipe may repair a failed typed reference unless a future explicit migration contract authorizes it.
6. **Preserve independent outcomes.** Record integrity, signature, identity, authorization, temporal eligibility and lineage separately, including when one axis is not evaluated.
7. **Historical versus retrospective evaluation.** Evidence unavailable at the historical cutoff cannot satisfy an AS-KNOWN view. A later assessment may use later evidence only as a separately identified retrospective assessment; it must not rewrite the historical result.
8. **Revocation is bitemporal.** Evaluate revocation effective time and revocation knowledge/availability time separately. If either is unresolved and changes the result, return indeterminate rather than guessing.
9. **Cycles and orphan evidence.** Reject prohibited reference cycles and orphaned required evidence. Do not recursively resolve indefinitely.
10. **Missing source data is not closure.** A data gap remains a data/coverage failure; it cannot be converted into scheduled or exceptional closure.

### Consumer-specific impact

- Registry Artifact: a failed publisher claim blocks reliance on that artifact only where publisher authority is required; it does not automatically invalidate unrelated Registry artifacts.
- Source Capability Profile: failed approval proof prevents treating the profile as approved. It does not by itself prove the source data false or non-final; those are separate assessments.
- Dataset Manifest: failed producer authority blocks acceptance of the manifest as an authenticated producer claim. It does not automatically falsify every nested observation; dependencies retain their own assessments.
- Calendar scheduled closure: failure of its exact per-entry provenance blocks reliance on that scheduled closure where proof is required.
- Exceptional closure list: list membership alone is not interval proof. An unbound or conflicting entry cannot authorize a specific ledger interval.
- Coverage Ledger exceptional interval: missing/invalid exact interval evidence blocks that interval/scope; it must not be reclassified as scheduled closure.
- Timezone data: inability to prove the exact pinned runtime data source blocks deterministic local-to-UTC resolution for the affected evaluation; no host/system/latest fallback.

### Operational disposition model (candidate, not enum)

- `REJECT_CLAIM`: affirmative contradiction such as invalid signature, hash mismatch, unauthorized issuer or scope mismatch.
- `BLOCK_SCOPE`: required proof unavailable, unresolved or temporally ineligible for the affected scope.
- `QUARANTINE`: preserve conflicting/suspicious evidence for review without allowing it to satisfy the claim.
- `ALLOW_WITH_LIMITATION`: only where the consumer contract explicitly permits a bounded legacy/unverified mode; never inferred globally.
- `NO_ACTION`: failure is unrelated to the evaluated claim and no dependency edge propagates it.

These dispositions are not final enums or a universal policy. Step 1.10 must define precedence, required-vs-optional evidence, severity, audit payload and consumer policy ownership.


### 11.1 Resolver and dependency boundaries

- Existing family-specific resolver paths remain authoritative only within their current contracts.
- A required target that is missing, ambiguous, cross-family, version/hash mismatched or unsupported cannot satisfy a claim.
- Integrity, signature, identity binding, issuer authorization, time eligibility and lineage must be reported independently.
- Failure propagates only across explicit required dependency edges. A manifest producer failure does not automatically falsify nested source records; those records retain their own assessments.
- Calendar scheduled-closure provenance, Calendar-level exceptional evidence membership and exact ledger-interval evidence remain distinct. Missing interval binding blocks that interval; it does not promote the event to scheduled closure.
- Missing source data remains a coverage/data gap and must never be inferred to be a closure.
- Unavailable or unverified runtime tzdb binding blocks deterministic conversion for the affected evaluation; no system/latest fallback is permitted by inference.

### 11.2 Disposition

Step 1.9 is COMPLETE as PROPOSED / NON-NORMATIVE failure analysis. Candidate reason codes, result labels and operational dispositions require Step 1.10 review and Stage 3 expected-output vectors. No Schema, resolver, test or implementation was changed.


## 12. Step 1.10 addendum — Proposal review findings

The Authority Proposal §19 is the review record for cross-contract consistency, threat-model coverage and implementation blockers. Key source-level findings are:

- `Provenance.authority_evidence_ref` is optional and only an opaque `Identifier` in the current schema.
- `SourceCapabilityProfile.approval_provenance` is a required object, but the inner proof pointer is optional; structural presence does not prove authenticated approval.
- Registry Artifact and Dataset Manifest hash projections are distinct family-specific contracts. New Authority evidence families require their own exact projection and known-answer vectors.
- RP-01 admission outcomes must not be overloaded as global RP-07 claim outcomes.
- Historical verification must bind the exact trust-profile snapshot and evaluation cutoff.
- Parser/canonicalization differentials, duplicate JSON keys, Unicode normalization, algorithm downgrade, trust-anchor compromise, revocation rollback, graph cycles and resource exhaustion remain adversarial test requirements.

Step 1.10 review is complete, but Stage 1 contract exit is BLOCKED by AUTH-OPEN-01..AUTH-OPEN-12. No schema/resolver/implementation/test changes were made.


## 12. Stage 2 / Step 2.1 — Existing Calendar closure path semantics (2026-11-23)

**Status:** PROPOSED / NON-NORMATIVE design review. Source/schema inspection only; no implementation or tests.

### 12.1 Verified structural inventory

| Path | Existing structural semantics | Claim granularity |
|---|---|---|
| `CalendarArtifactBody.scheduled_closures[].provenance_ref` | Required opaque `Identifier` on each `CalendarClosure`; the same record contains `closure_id`, `local_start`, `local_end`, `reason_code`. | Per scheduled closure entry within a particular Calendar artifact. |
| `CalendarArtifactBody.exceptional_closure_evidence_refs[]` | Optional array of opaque `Identifier` values at Calendar-body level. | Calendar-level exceptional-evidence collection; not, by membership alone, an exact Ledger interval. |
| `CoverageLedger.non_trading_intervals[].closure_evidence_ref` | Opaque `Identifier`; conditionally required for `EVIDENCED_EXCEPTIONAL_CLOSURE`, prohibited for `SCHEDULED_CLOSURE`. | Exact exceptional non-trading interval record, with UTC `interval_start`/`interval_end` and its disposition. |

The schema also permits `UNRESOLVED_NON_TRADING_INTERVAL`; this is not evidence of closure and cannot be promoted to a successful non-trading explanation. No implicit equivalence exists among the three paths.

### 12.2 Contract and ownership boundary

- Phase 5A-2a owns Calendar registry artifact identity, applicability scope, effective interval, schedule publisher provenance, timezone/DST rule-set requirements and authoritative support for exceptional closures.
- Phase 5A-2b owns expected-slot generation and Coverage Ledger accounting. It distinguishes scheduled closure, evidenced exceptional closure and missing/unavailable source data; a missing expected bar is not a closure.
- Phase 5A-2c separates market-bar closure from provider finality, source receipt/availability and history readiness. A source response or zero returned bars cannot establish a calendar closure.
- Calendar publisher authority, exceptional-event issuer authority, source/feed authority and timezone-data publisher authority are distinct subjects.
- Calendar artifact producers own schedule entries and the Calendar-level evidence collection; the evidence issuer owns the underlying notice/claim; the Ledger producer owns the exact interval accounting and must preserve the exact evidence pointer and scope; downstream consumers must independently resolve all required identity, integrity, authority, temporal and lineage conditions.

### 12.3 Proposed linkage and failure handling

The following are design proposals, not approved enums or implementation rules:

1. A scheduled closure is supported only through its own per-entry provenance relationship, evaluated against the exact Calendar artifact identity/version/hash and the closure entry identity. It must not borrow an exceptional interval pointer.
2. Exceptional evidence must eventually bind to an immutable evidence identity and an exact closure claim: Calendar identity/version/hash, closure/event identity and type, exact effective interval and boundary, timezone, venue/market/feed/instrument applicability, issuer/role, publication/effective/receipt/availability times, evaluation cutoff and lineage.
3. Calendar-level list membership is an index/association only until a later contract defines stronger semantics. It does not prove that a particular Ledger interval is covered.
4. A Calendar-list evidence reference with no exact Ledger interval binding is an unbound Calendar-level claim; it cannot contribute exceptional-closure coverage to any Ledger interval.
5. A Ledger exceptional interval with a reference absent from the Calendar-level list is an unindexed/cross-artifact linkage discrepancy. It must not be silently accepted or silently rejected as a universal rule; the affected interval remains unresolved/blocked pending the explicit reconciliation rule in Step 2.2/2.5.
6. A reference mismatch, duplicate identity, ambiguous target, scope mismatch, interval mismatch, unavailable evidence, late evidence or contradictory notice cannot satisfy the affected closure claim. Keep the failure local to the exact required interval/scope.
7. Reusing one evidence record across multiple intervals is permitted only if the evidence's own immutable scope explicitly covers those intervals and the later contract defines deterministic partitioning; otherwise reject double counting and overlapping attribution.
8. A Calendar schedule that says tradable while the Ledger claims an exceptional closure, or a scheduled closure paired with an exceptional-evidence pointer, is a cross-contract conflict. Preserve both source records, record the conflict and block the affected interval/scope rather than rewriting one source to fit the other.
9. `SCHEDULED_CLOSURE`, `EVIDENCED_EXCEPTIONAL_CLOSURE` and `UNRESOLVED_NON_TRADING_INTERVAL` remain distinct. Never convert a source-data gap, outage, partial response or zero-bar result into either closure disposition.

### 12.4 Lifecycle, audit and consumer requirements

- Scheduled closures are part of a versioned Calendar artifact. A correction or cancellation produces a new governed Calendar version/notice; historical artifacts and assessments are not silently rewritten.
- Exceptional notices, corrections, withdrawals and revocations remain append-only evidence events. A later notice creates a new point-in-time assessment and does not backdate evidence availability or mutate an earlier cutoff result.
- Every evaluation should preserve exact Calendar and Ledger identities/hashes, all three reference values and their source paths, evidence identity/hash, closure/event ID/type, exact interval/boundary/timezone/scope, issuer and verification outcomes, publication/effective/receipt/availability/known times, evaluation cutoff, resolver/evaluator version, findings/reason codes and final consumer disposition.
- Consumers must distinguish evidence absent, target unavailable, identity ambiguous, evidence invalid, authority unresolved, temporally ineligible, scope mismatched and contradictory evidence. Candidate labels are not normative.
- Failure propagation is limited to the exact required claim and dependent interval/scope; unrelated calendars, feeds or intervals are not globally invalidated.

### 12.5 Stage 3 golden-vector families

Proposed fixtures include: scheduled closure with valid per-entry provenance; exceptional closure with exact Calendar+Ledger linkage; Calendar-list-only orphan; Ledger-only unindexed evidence; wrong Calendar version/hash; wrong closure ID/type; wrong interval start/end/boundary; wrong timezone or feed/venue/instrument scope; evidence after cutoff; unavailable/ambiguous target; revoked or unauthorized issuer; conflicting schedule and Ledger; duplicate/reused evidence and overlapping intervals; scheduled disposition with forbidden evidence pointer; unresolved interval with no evidence; missing source bars/outage incorrectly proposed as closure; corrected/cancelled notice with historical versus retrospective cutoffs; and deterministic replay with the same pinned inputs.

### 12.6 Explicit non-decisions and dependencies

- No target record family, typed reference grammar, hash recipe, canonicalization, signature suite, trust anchor or generic resolver is selected.
- No schema field or enum is changed or approved.
- Local endpoint grammar, timezone binding, DST fold/gap policy, interval boundary semantics and deterministic local-to-UTC derivation remain later Stage 2 work.
- AUTH-OPEN-01..AUTH-OPEN-12 remain open and continue to block Stage 1 exit, contract freeze and implementation readiness.
- Step 2.1 is complete only as a design review. The next step is 2.2 — Evidence identity and exact interval binding.


## 13. Stage 2 / Step 2.2 — Evidence identity and exact interval binding audit (2026-11-23)

**Status:** PROPOSED / NON-NORMATIVE design review only. No schema, resolver, hash recipe, cryptographic implementation or tests changed.

### 13.1 Verified existing structures

- `RegistryArtifactReference` and `CalendarArtifactReference` identify a Calendar artifact using type, artifact ID, artifact version and content hash. The full Calendar artifact additionally carries schema version, Registry hash-recipe version, applicability scope, effective interval, body, provenance and recorded time.
- `CalendarClosure` has a closure ID, opaque local start/end identifiers, reason code and required opaque `provenance_ref`.
- `CalendarArtifactBody.exceptional_closure_evidence_refs[]` is an optional array of opaque identifiers; no per-item closure ID, event type, interval or target family is encoded.
- `CoverageScopeIdentity` carries source feed, instrument, timeframe, UTC market-time range, `[start,end)` convention, Calendar references, Instrument Specification references and expected-slot generator version.
- `CoverageLedger` carries ledger ID/version/schema/hash-recipe version, coverage-scope identity, non-trading intervals, content hash and recorded time.
- `NonTradingInterval` carries interval ID, canonical UTC start/end, disposition and optional opaque closure-evidence reference. The schema conditionally requires the pointer for `EVIDENCED_EXCEPTIONAL_CLOSURE` and prohibits it for `SCHEDULED_CLOSURE`.
- None of these structures defines the target family or immutable identity grammar of the closure evidence itself.

### 13.2 Three-layer identity model proposed

1. **Evidence object:** exact target family/type, stable ID/namespace, version or immutable revision, schema/format version, exact bytes/content hash and independently versioned integrity recipe, plus lineage.
2. **Closure claim subject:** exact Calendar artifact type/ID/version/hash, Calendar schema/scope/effective interval, closure/event ID and type/revision, exact effective interval, boundary, timezone/tzdb/resolver binding, market/feed/venue/instrument/timeframe scope, issuer claim and point-in-time facts.
3. **Consumer Ledger binding:** exact Ledger ID/version/schema/hash, coverage scope, interval ID/UTC bounds/disposition and evidence reference. This is evaluated and retained as consumer-side assessment context, not folded into the evidence object's signed/hashed subject.

These are semantic dimensions only. They are not an approved identity tuple, schema shape or resolver contract.

### 13.3 Critical acyclic-hash finding

A closure evidence object must not include the content hash of a Coverage Ledger that itself includes the evidence reference. That would create a circular hash dependency. The exact Ledger identity/hash and interval binding belong in the verifier's immutable assessment/audit context.

The Calendar artifact currently contains an opaque evidence identifier; the evidence claim may bind to the immutable Calendar artifact hash without a cycle only while the Calendar hash projection does not include the evidence object's content hash. If a future typed reference embeds that hash into the Calendar body, the relationship must be redesigned to remain acyclic. Dependency ordering and known-answer vectors are mandatory before implementation.

### 13.4 Exact interval and scope requirements

- Preserve original local endpoints; do not infer their grammar from opaque identifiers.
- Bind timezone ID, pinned tzdb artifact/release/hash and resolver version.
- Resolve local endpoints to exact UTC endpoints only after later Stage 2 local-time/DST/boundary rules are frozen.
- Compare closure/event ID and type, exact Calendar version/hash, exact UTC interval and boundary, and feed/venue/instrument/timeframe applicability.
- Candidate strict default is exact evidence-interval equality with the Ledger interval. Broader evidence may support multiple Ledger partitions only under an explicit future partition/no-overlap/double-counting contract. Partial overlap or implicit widening is not proof.
- Unknown scope dimensions are not wildcards without an explicit bounded rule.

### 13.5 Identity failure and audit

Zero target, ambiguous target, mutable locator, unsupported family/version, identity with changed bytes/hash, wrong Calendar hash, wrong event ID/type, interval mismatch, timezone/runtime mismatch, scope mismatch or evidence after cutoff cannot satisfy the exact claim. Duplicate references to one immutable evidence object do not constitute independent corroboration.

Audit context must preserve the evidence identity/hash/recipe, closure subject, Calendar identity/hash/schema/scope, original local and resolved UTC interval, timezone/tzdb/resolver, issuer/authority outcomes, all temporal facts/cutoff, exact Ledger identity/hash/scope/interval/disposition, raw reference paths, resolution candidates, lineage, evaluator version and scoped findings.

### 13.6 Stage 3 vector families

Add vectors for evidence ID uniqueness and mutation, mutable locator substitution, Calendar version/hash mismatch, closure/event mismatch, exact versus broad/partial interval match, timezone/tzdb/resolver mismatch, scope mismatch, evidence after cutoff, duplicate references, hash-cycle detection, acyclic Calendar linkage, lineage preservation and deterministic replay.

### 13.7 Dependencies and non-decisions

- No target family, typed identity grammar, hash recipe, canonicalization, signature suite, trust anchor, schema field or resolver API is selected.
- Ledger equality versus controlled partition semantics remains open for Step 2.5.
- Corrections/revocations and temporal precedence remain for Step 2.3 and Authority blockers.
- Local endpoint grammar, DST, boundary and UTC derivation remain later Stage 2 work.
- Step 2.2 is complete only as a design review; no implementation or validation gate advanced.
