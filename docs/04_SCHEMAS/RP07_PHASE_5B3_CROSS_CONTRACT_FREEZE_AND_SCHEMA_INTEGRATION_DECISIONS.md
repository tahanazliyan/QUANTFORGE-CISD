# RP-07 Phase 5B-3A — Cross-Contract Freeze and Schema Integration Decisions

- Decision Record ID: `QF-CISD-RP07-PHASE-5B3A-CROSS-CONTRACT-FREEZE-001`
- Version: 0.1.0
- Status: CROSS-CONTRACT FREEZE COMPLETED / SCHEMAS AND FIXTURES AUTHORED / WINDOWS VALIDATION PENDING
- Branch: `assistant/direct-development`
- Date: 2026-11-22
- Dependencies: Phase 4B–4F; Phase 5A-2a..2e; Phase 5B-1; Phase 5B-2

## 1. Purpose

This decision record freezes the cross-contract vocabulary required before machine-readable integration of:

1. immutable Registry Artifacts;
2. Dataset Manifest, Source Revision Index and Coverage Ledger;
3. Raw Acquisition Observation, Source Admission Assessment and Source Synchronization Assessment;
4. Validation Context Request and sealed Validation Context;
5. ProtectedLevel identity and UNKNOWN pending-protection snapshots;
6. the existing ModelQualification record with point-in-time C1/C2 evidence.

The freeze prevents similarly named fields, incompatible references, duplicated status enums, or independent hash implementations from being introduced by different validators.

This phase does not select a broker, feed, data vendor, market calendar, storage system, policy threshold, source-finality grace period, or execution venue.

## 2. Non-negotiable compatibility decisions

### 2.1 Existing domain-event contract remains stable

- The existing `DomainEventRecord` union remains at **16 event types** in this phase.
- The Phase 4F event identity recipe `1.0.0` and its existing projection remain unchanged.
- Existing Phase 4B/4C/4D payload meanings and legacy root record branches are preserved.
- No `MODEL_QUALIFICATION_RECORDED`, `SOURCE_OBSERVATION_RECORDED`, `SOURCE_ADMISSION_ASSESSED` or `SOURCE_SYNCHRONIZATION_ASSESSED` event type is added to the 16-event union in this phase.
- Source observation, admission and synchronization are represented as separately typed **append-only evidence records** in the evidence-contract schema. They have their own record IDs, schema versions, content hashes and versioned hash recipes. They are resolvable through typed record references; they are not mutable registry artifacts.
- A later event-sourcing/transport requirement may propose wrappers in a separately reviewed decision. It must not silently reinterpret these record families as Phase 4F events.

This boundary is deliberate: raw acquisition and adapter-readiness evidence have their own source-specific canonical content and lifecycle. Placing them in the current event union would require an explicit event identity/catalogue migration, while a separate immutable evidence ledger provides append-only provenance without changing historical event IDs.

### 2.2 Registry artifacts remain control-plane evidence

The Registry Artifact family remains exactly:
- `CALENDAR`
- `INSTRUMENT_SPECIFICATION`
- `POLICY`

A Source Capability Profile is a separate immutable profile record with its own identity and hash. It is not silently recast as a Policy or added to the Phase 5A-2a `artifact_type` enum.

Calendar, Instrument Specification and Policy artifact identities remain exact and immutable. No latest-version fallback or last-write-wins resolution is permitted.

### 2.3 No legacy record is retroactively upgraded

Legacy `ModelQualification` records that lack cutoff, manifest, lineage, context, policy hash or new hash metadata remain structurally readable. They are not considered newly context-verified qualifications and are not assigned fabricated evidence retrospectively.

## 3. Canonical identifier and reference vocabulary

All identifiers are non-empty, case-sensitive strings unless their family schema states a stricter grammar. Typed identifier aliases do not change the underlying string value.

### 3.1 Registry and policy references

`RegistryArtifactReference` is a closed object with exactly:
- `artifact_type`: `CALENDAR`, `INSTRUMENT_SPECIFICATION` or `POLICY`;
- `artifact_id`;
- `artifact_version`;
- `content_hash`: 64 lowercase hexadecimal SHA-256 characters.

`PolicyArtifactReference` is a closed object with exactly:
- `policy_id`;
- `policy_version`;
- `policy_family`;
- `content_hash`.

The existing Phase 4B/4D `PolicyReference(policy_id, policy_version)` remains unchanged. A new hash-bearing reference is used by Phase 5A/5B evidence contracts. A validator must verify that the legacy ID/version pair equals the corresponding new exact reference before consuming the artifact.

### 3.2 Dataset and content-addressed references

- `DatasetManifestReference`: `manifest_id`, `manifest_version`, `content_hash`.
- `SourceRevisionIndexReference`: `index_id`, `index_version`, `hash_recipe_version`, `content_hash`.
- `CoverageLedgerReference`: `ledger_id`, `ledger_version`, `hash_recipe_version`, `content_hash`.
- `ValidationContextReference`: `context_id`, `hash_recipe_version`, `content_hash`.
- `SourceEvidenceReference`: `record_type`, `record_id`, `hash_recipe_version`, `content_hash`.
- `SourceCapabilityProfileReference`: `profile_id`, `profile_version`, `content_hash`.

Every reference resolves to exactly one immutable record with the declared hash. A bare lineage ID, event ID, path, filename or mutable database key is not a substitute for a content-addressed reference where a hash-bearing reference is required.

The evidence schema uses constrained reference subfamilies rather than accepting any record token in every relationship:
- Observation references resolve only to SOURCE_OBSERVATION records.
- Admission references resolve only to SOURCE_ADMISSION_ASSESSMENT records.
- Synchronization evidence references resolve only to SOURCE_SYNCHRONIZATION_ASSESSMENT records.
- A Source Admission's synchronization pointer is a typed RecordReference containing record_type and record_id only; the resolver fetches the immutable target and verifies its content hash independently. This is intentional to keep the content-hash dependency graph acyclic.
- Validation Context RP-06 evidence references are restricted to the seven RP-06 event families and use exact event IDs. ModelQualification is not an upstream RP-06 event.
- A ContextComponentReference can resolve approved upstream artifacts, dataset/index/ledger, source evidence, capability profiles or DomainEvent records. It cannot resolve the Context itself or a ModelQualification that depends on that Context.
- ModelQualificationReference is a distinct downstream reference type and must not be included in the Validation Context it points back to.

No content-hash projection may contain its own digest, and no upstream hash may depend transitively on a downstream record that itself includes the upstream hash. A detected cycle is a semantic integrity failure and blocks context readiness.

### 3.3 Record type tokens

The following source evidence `record_type` tokens are frozen:
- `SOURCE_OBSERVATION`
- `SOURCE_ADMISSION_ASSESSMENT`
- `SOURCE_SYNCHRONIZATION_ASSESSMENT`
- `SOURCE_CAPABILITY_PROFILE`
- `SOURCE_REVISION_INDEX`
- `COVERAGE_LEDGER`
- `DATASET_MANIFEST`
- `VALIDATION_CONTEXT_REQUEST`
- `VALIDATION_CONTEXT`
- `MODEL_QUALIFICATION`

Existing domain event references continue to use the existing event/record typing rules; these tokens do not add event types to `DomainEventRecord`.

## 4. Exact field-name freeze

The following names are canonical and case-sensitive. Alternate spellings, abbreviations and aliases are not permitted in new version-1.0.0 evidence objects.

### 4.1 Registry Artifact envelope

- `artifact_type`
- `artifact_id`
- `artifact_version`
- `artifact_schema_version`
- `registry_hash_recipe_version`
- `scope`
- `effective_from`
- optional `effective_to`
- `artifact_body`
- `provenance`
- `content_hash`
- `recorded_at`

Effective intervals are UTC half-open `[effective_from, effective_to)`. Missing `effective_to` means no declared upper bound, not proof of perpetual applicability.

### 4.2 Dataset Manifest envelope

- `manifest_id`
- `manifest_version`
- `manifest_schema_version`
- `manifest_hash_recipe_version`
- `dataset_lineage_id`
- `lineage_mode`
- optional `parent_manifest_ref`
- optional `parent_dataset_lineage_id`
- `source_feed_id`
- `source_adapter_id`
- `source_adapter_version`
- `coverage_scopes`
- `evaluation_cutoff`
- `availability_basis_policy_ref`
- `calendar_artifact_refs`
- `instrument_specification_artifact_refs`
- `source_revision_selection_policy_ref`
- `source_revision_index_ref`
- `coverage_ledger_ref`
- `synchronization_evidence_refs`
- `correction_set_refs`
- `provenance`
- `recorded_at`
- `content_hash`

`lineage_mode` is exactly `AS_KNOWN_AT_TIME` or `CORRECTED_DATASET`. `LIVE_FORWARD` is not a replay or dataset lineage mode.

### 4.3 Coverage scope

Every coverage scope contains:
- `source_feed_id`
- `instrument_id`
- `timeframe`
- `market_time_start`
- `market_time_end`
- `interval_convention`, fixed to `[start,end)`
- `calendar_artifact_refs`
- `instrument_specification_artifact_refs`
- `expected_slot_generator_version`
- `coverage_ledger_ref`
- `coverage_counts`

The scope key is the exact tuple:
`(source_feed_id, instrument_id, timeframe, market_time_start, market_time_end, interval_convention, applicable_calendar_reference_set)`.

Timeframe is singular per scope. A multi-timeframe request is represented by multiple scope objects. Endpoints are not rounded or widened.

`coverage_counts` contains integer counts for `expected_slot_count`, `admitted_revision_count`, `missing_count`, `unavailable_count`, `quarantined_count`, `unresolved_count`, `scheduled_closure_count`, `exceptional_closure_count` and `unresolved_non_trading_interval_count`. Counts are assertions to be recomputed from the ledger; they do not independently prove completeness.

### 4.4 Source Revision Index and Coverage Ledger

The logical Source Revision Index binds:
- `index_id`, `index_version`, `index_schema_version`, `index_hash_recipe_version`;
- `dataset_lineage_id`, `source_feed_id`;
- `entries` and `revision_entry_count`;
- `content_hash`.

Each index entry binds the exact `candle_revision_id`, `source_lineage_id`, `source_feed_id`, `instrument_id`, `timeframe`, `bar_open_time`, `bar_close_time`, `content_hash`, source revision identity, exact calendar/specification references, availability basis/time, optional source-admission reference and selection disposition.

Index entries use the canonical ordering in Phase 5A-2b: source/feed, instrument, timeframe, bar-open time, candle revision identity. Chunk boundaries, retrieval order, compression and storage paths do not change the logical root hash.

The logical Coverage Ledger binds:
- `ledger_id`, `ledger_version`, `ledger_schema_version`, `ledger_hash_recipe_version`;
- `coverage_scope` as an identity-only scope projection that deliberately omits `coverage_ledger_ref` (the containing Dataset Manifest CoverageScope carries that reference). This prevents a self-referential content-hash cycle;
- exact coverage scope identity and `expected_slot_generator_version`;
- `expected_slots`;
- `non_trading_intervals`;
- `accounting_status`, `source_data_status` and recomputable `coverage_counts`;
- `content_hash`.

Expected-slot dispositions remain exactly `ADMITTED_REVISION`, `MISSING`, `UNAVAILABLE`, `QUARANTINED`, `UNRESOLVED`. Non-trading interval dispositions remain exactly `SCHEDULED_CLOSURE`, `EVIDENCED_EXCEPTIONAL_CLOSURE`, `UNRESOLVED_NON_TRADING_INTERVAL`.

Both `accounting_status` and `source_data_status` use `COMPLETE`, `INCOMPLETE` or `BLOCKED`. Accounting completeness does not imply source-data completeness.

### 4.5 Source evidence records

All source evidence records are immutable, append-only, closed objects. They use `record_schema_version`, a family-specific `hash_recipe_version`, a stable typed record ID, `content_hash` and `recorded_at`. Content hashes exclude `content_hash` itself and local persistence-only metadata.

**Raw Acquisition Observation** canonical identity:
- `observation_id`
- `record_schema_version`
- `observation_hash_recipe_version`
- `source_feed_id`
- `source_endpoint_id`
- `source_adapter_id`
- `source_adapter_version`
- `source_capability_profile_ref`
- `instrument_id`
- `provider_symbol`
- `timeframe`
- `bar_key` (retains raw source timestamp representation and its declared time basis)
- `raw_payload_ref`
- `raw_payload_hash`
- `acquisition_attempt_id`
- `correlation_id`
- `acquisition_started_at`
- `acquisition_completed_at`
- optional `observed_receipt_time`
- `clock_provenance`
- optional `provider_publication_time`
- `response_status`
- `transport_status`
- `source_error_codes`
- `raw_finality_indicators`
- `raw_readiness_indicators`
- optional `provider_revision_id`
- `content_hash`
- `recorded_at`

The raw payload is retained outside the record or by immutable content-addressed reference. A file modification time, process start, log time or later persistence timestamp is never substituted for an observed receipt.

**Source Capability Profile** canonical identity:
- `profile_id`, `profile_version`, `profile_schema_version`, `profile_hash_recipe_version`;
- `source_feed_id`, `source_adapter_id`, `source_adapter_version`;
- `applicability_scope`, `supported_timeframes`;
- `finality_evidence_classes`, `receipt_clock_capabilities`, `revision_identity_capability`, `synchronization_capabilities`;
- `evidence_grammar_version`, `approval_provenance`, `content_hash`, `recorded_at`.

A profile states documented adapter/source capabilities. It does not by itself prove any particular observation final or ready.

Source availability/finality shape rules are frozen:
- `UNKNOWN` forbids `availability_time`, `receipt_evidence_ref` and `availability_assumption_policy_ref`.
- `OBSERVED_RECEIPT` requires `availability_time` and exact receipt observation reference; it forbids an availability-assumption policy.
- `SIMULATED_BAR_CLOSE` requires `availability_time` and a hash-bearing `AVAILABILITY_ASSUMPTION` Policy Artifact reference; it forbids a receipt observation reference.
- `ADMITTED` requires market bar closure `CLOSED`, finality outcome `FINALITY_ESTABLISHED`, and an availability basis other than `UNKNOWN`.
- `UNPROVEN` source finality cannot produce `FINALITY_ESTABLISHED`; `CONFLICTED` source finality requires `FINALITY_CONFLICTED`.
- `REJECTED`, `PENDING` and `QUARANTINED` decisions require at least one reason code.

**Source Admission Assessment** canonical identity:
- `assessment_id`
- `record_schema_version`
- `admission_hash_recipe_version`
- `observation_refs`
- `source_revision_ref`
- `source_feed_id`, `source_lineage_id`, `instrument_id`, `timeframe`, `bar_key`
- `calendar_artifact_ref`
- `instrument_specification_artifact_ref`
- `source_admission_policy_ref`
- `source_capability_profile_ref`
- `availability_basis`
- optional `availability_assumption_policy_ref` (required when basis is `SIMULATED_BAR_CLOSE`)
- optional `availability_time`
- optional `receipt_evidence_ref`
- `market_bar_closure_outcome`
- `source_finality_class`
- `finality_outcome`
- `synchronization_assessment_ref` as a typed `RecordReference(record_type, record_id)` without an embedded content hash. The resolver independently resolves the exact record ID, fetches the immutable destination record and verifies its stored content hash. This avoids a hash cycle where Synchronization refers to the Source Revision Index and the Index contains the Admission content hash;
- `evaluation_cutoff`
- `assessment_time`
- `decision`
- `reason_codes`
- `validator_version`
- `content_hash`
- `recorded_at`

**Source Synchronization Assessment** canonical identity:
- `assessment_id`
- `record_schema_version`
- `synchronization_hash_recipe_version`
- `source_feed_id`
- `source_capability_profile_ref`
- `source_adapter_id`, `source_adapter_version`
- `instrument_id`, `provider_symbol`, `timeframe`
- `requested_range`
- `acquisition_attempt_refs`
- `calendar_artifact_ref`
- `source_revision_snapshot_ref`
- `returned_bounds`
- `expected_count`, `returned_count`
- `missing_ranges`
- `readiness_outcome`
- `reason_codes`
- `assessment_time`
- `validator_version`
- `content_hash`
- `recorded_at`

Observation, admission and synchronization remain distinct record families. They are never collapsed into a single boolean such as `is_valid` or `is_synchronized`.

### 4.6 Validation Context Request and snapshot

The immutable request uses:
- `context_request_id`
- `context_request_schema_version`
- `context_request_hash_recipe_version`
- `content_hash`
- `recorded_at`
- `dataset_lineage_id`
- `dataset_manifest_ref`
- optional `replay_manifest_ref`
- `replay_mode`
- `evaluation_cutoff`
- `requested_scopes`
- `specialist_id`
- `consumer_profile_id`
- `required_invariant_ids`
- `required_policy_refs`
- `required_contract_refs`
- `source_event_bundle_refs` (each contains `bundle_id`, `bundle_version`, and `content_hash`)
- `requested_market_time_interval`
- `validation_run_id`
- `resolver_version`

The sealed context uses:
- `context_id`
- `context_schema_version`
- `context_hash_recipe_version`
- `context_request_id`
- `resolver_version`
- exact `dataset_manifest_ref`, `dataset_lineage_id`, `lineage_mode`, `replay_mode`, optional `replay_manifest_ref`
- `evaluation_cutoff`, `requested_scopes`
- `resolved_registry_artifact_refs`
- `resolved_policy_refs`
- `source_revision_index_ref`
- `coverage_ledger_refs`
- `source_admission_evidence_refs`
- `source_synchronization_evidence_refs`
- `rp06_evidence_refs`
- `specialist_id`, `consumer_profile_id`, `required_invariant_ids`
- `component_resolutions`
- `context_status`
- `content_hash`

A READY context is a prerequisite only; it is not a specialist pass, model qualification, risk approval or trade authorization.

### 4.7 ModelQualification version-1 extension

The existing root `ModelQualification` record remains the sole qualification authority. New records may add:
- `qualification_schema_version` (separate from `model_version`);
- `evaluation_cutoff`;
- `qualification_policy_ref` (hash-bearing exact Policy Artifact reference with family `MODEL_QUALIFICATION`);
- `dataset_manifest_ref`;
- `dataset_lineage_id`;
- `replay_mode`;
- `validation_context_ref`;
- `qualification_hash_recipe_version`;
- `qualification_validator_version`;
- `pending_prerequisite_refs` (for `PENDING`);
- `content_hash`.

Existing fields retain their current names and meanings. `model_version` is never used as a schema version. `qualification_id` remains the stable record key; content hash is computed over the explicit qualification projection, excluding only `content_hash`.

For new `QUALIFIED` records, mandatory evidence is conditional:
- A: `cisd_event_id`.
- B: `cisd_event_id`, `sweep_event_id`.
- C1: Model B evidence plus `displacement_evidence_id`, `fvg_event_id`, `htf_bias_snapshot_id`.
- C2: all C1 evidence plus `mss_event_id`.

For a new `PENDING` decision, at least one explicit `pending_prerequisite_refs` entry is required. `REJECTED` and `INVALID` require at least one reason code. A pending record cannot conceal a known failed predicate. Legacy records without `qualification_schema_version` retain legacy shape validation.

The C1/C2 cross-record rules remain those in Phase 5B-2. In particular, C2 `mss_event_id` resolves to the exact EventEnvelope ID of `MSS_ROLE_ACCEPTED`, and that accepted transition must be exactly the H1 StructuralTransitionSnapshot projected by the same H1 Bias snapshot used by the qualification.

## 5. Frozen status vocabularies

These status families are distinct and must not be conflated:

| Family | Allowed values |
|---|---|
| Source finality evidence class | `PROVIDER_EXPLICIT_FINALITY`, `APPROVED_ADAPTER_RULE`, `UNPROVEN`, `CONFLICTED` |
| Finality outcome | `FINALITY_ESTABLISHED`, `FINALITY_NOT_ESTABLISHED`, `FINALITY_UNKNOWN`, `FINALITY_CONFLICTED` |
| Market-bar closure outcome | `CLOSED`, `NOT_CLOSED`, `UNKNOWN`, `CONFLICTED` |
| Source synchronization readiness | `READY_FOR_SCOPE`, `PARTIAL`, `NOT_READY`, `UNKNOWN`, `CONFLICTED` |
| Source Admission decision | `ADMITTED`, `REJECTED`, `PENDING`, `QUARANTINED` |
| Expected slot disposition | `ADMITTED_REVISION`, `MISSING`, `UNAVAILABLE`, `QUARANTINED`, `UNRESOLVED` |
| Non-trading interval disposition | `SCHEDULED_CLOSURE`, `EVIDENCED_EXCEPTIONAL_CLOSURE`, `UNRESOLVED_NON_TRADING_INTERVAL` |
| Dataset scope status | `COMPLETE`, `INCOMPLETE`, `BLOCKED` |
| Resolver component status | `RESOLVED`, `NOT_FOUND`, `AMBIGUOUS`, `SCOPE_MISMATCH`, `OUT_OF_EFFECTIVE_RANGE`, `HASH_MISMATCH`, `UNSUPPORTED_SCHEMA`, `UNSUPPORTED_HASH_RECIPE`, `LINEAGE_MISMATCH`, `CUTOFF_VIOLATION`, `INCOMPLETE_SCOPE`, `BLOCKED_DEPENDENCY`, `IMMUTABLE_KEY_CONFLICT` |
| Validation Context status | `VALIDATION_CONTEXT_READY`, `VALIDATION_CONTEXT_INCOMPLETE`, `VALIDATION_CONTEXT_BLOCKED`, `VALIDATION_CONTEXT_INVALID` |
| Structural Direction | Existing `UNKNOWN`, `NEUTRAL`, `BULLISH`, `BEARISH`, `CONFLICTED`; unchanged |
| Model decision | Existing `QUALIFIED`, `REJECTED`, `PENDING`, `INVALID`; unchanged |

These vocabularies do not modify RP-06 `LifecycleState`, `FreshnessState`, `EligibilityDecision`, RP-03 `StructuralDirection`, or the Phase 4D generic event lifecycle.

## 6. StructuralTransitionSnapshot schema invariants

The schema will enforce shape-level conditions; the specialist validator remains responsible for cross-record truth.

- `BULLISH` or `BEARISH` snapshots require `transition_kind`, `directional_state_epoch_id`, `protection_epoch_id` and `active_protected_level_id`.
- `UNKNOWN`, `NEUTRAL` and `CONFLICTED` snapshots must not carry `transition_kind`, `directional_state_epoch_id`, `protection_epoch_id` or `active_protected_level_id`.
- An `UNKNOWN` pending-evaluation snapshot requires at least one `reason_code`. Where a triggering break exists, it must be present in `source_break_event_ids` and `controlling_break_event_id`; `previous_snapshot_id` is included when one exists.
- A directional snapshot's active ProtectedLevelId is a typed semantic alias of the exact SwingId value. Schema validation cannot prove the cross-record equality; the RP-04/RP-05 specialist validator must resolve and prove it.
- For a BULLISH snapshot the protected Swing must be SWING_LOW; for BEARISH it must be SWING_HIGH.
- MSS candidate/accepted records must have `protected_level_id == protected_swing_id == pre-transition snapshot.active_protected_level_id`. This is a semantic invariant, not a JSON Schema same-value comparison.
- Consumption purpose/type/epoch combinations are schema-conditioned and are additionally cross-record validated.

A pending UNKNOWN snapshot is not NEUTRAL, does not preserve a broken old protection as active, cannot be accepted MSS or C2 evidence, and does not create a new directional-state epoch.

Source synchronization bounds follow the returned-row count: `returned_bounds` is required when `returned_count > 0` and forbidden when `returned_count = 0`. A zero-row query is valid evidence and must not fabricate first/last returned bar timestamps.

A `VALIDATION_CONTEXT_READY` snapshot requires at least one component resolution and every included component must have status `RESOLVED`. Any missing, ambiguous, scope-mismatched, hash-mismatched, unsupported or blocked component prevents READY; the resolver must not upgrade component status based on downstream policy.

## 7. Canonical ordering, decimal and time rules

- All content hashes use RFC 8785 JCS over UTF-8 canonical bytes and SHA-256 over those exact bytes.
- Duplicate JSON member names, non-finite values, invalid Unicode scalar sequences and values outside the I-JSON interoperable numeric domain are rejected before canonicalization.
- Price and tick-size values remain canonical decimal strings. Do not pass them through binary floating point or normalize their lexical form in a hash projection.
- UTC timestamps use canonical strings with trailing `Z`; source wall-clock timestamps retain their original representation separately from normalized UTC.
- JCS sorts object property names recursively by UTF-16 code units. It does not reorder arrays.
- Every field defined as a logical set is sorted by its frozen typed key before projection. Every sequence whose order is semantically meaningful preserves its specified order.
- Absent optional fields differ from explicit `null`; omitted and null are never silently treated as equal.
- Unicode normalization is not performed. Strings are preserved exactly.

## 8. Schema integration package layout

The machine-readable evidence contracts are added in a separate Draft 2020-12 schema:
`docs/04_SCHEMAS/RP07_EVIDENCE_ARTIFACTS.schema.json`.

This schema covers Registry Artifacts, Source Capability Profiles, Dataset Manifest, Source Revision Index, Coverage Ledger, source evidence records, Validation Context Request and Validation Context. It does not change the primary root `oneOf` union.

The primary `CISD_EVENT_CONTRACTS.schema.json` may receive additive definitions/properties for the existing ModelQualification and StructuralTransitionSnapshot/BOS/MSS/Consumption records. The legacy root branches and 16-event DomainEventRecord union must remain intact.

The separate evidence schema is validated with dedicated fixtures and a separate validator entry point. A schema-valid artifact is not semantically valid until all hashes, references, ordering, scope, effective intervals, availability and completeness claims are recomputed.

## 9. Explicit deferrals

This freeze does not:
- approve numeric Source Admission, freshness, session or selector thresholds;
- choose provider-specific finality or a universal elapsed-time grace period;
- claim MT5 terminal history flags prove provider finality or entire-range completeness;
- claim a particular calendar, tzdb source, broker or instrument specification is authoritative;
- define all machine-executable Policy family bodies; an envelope-valid but unsupported body remains unusable and blocks the resolver;
- implement a provider adapter, live data acquisition, database or production event store;
- implement RP-01..RP-06 specialist truth validators;
- claim MQL5 compilation, Strategy Tester, broker execution or profitability;
- modify `main` or authorize live trading.

## 10. Acceptance gates

Phase 5B-3A is accepted only when:
1. the exact vocabulary in this decision record matches the machine-readable schemas;
2. all new evidence objects are closed Draft 2020-12 objects;
3. the primary event root union remains compatible;
4. all hash recipe projections have separate, versioned known-answer vectors;
5. schema and hash tests reject unknown members, duplicate keys, invalid values and recipe mismatches;
6. StructuralTransitionSnapshot shape rules reject direction without protection and reject active protection on UNKNOWN/NEUTRAL/CONFLICTED;
7. ModelQualification legacy fixtures still validate and new qualification fixtures enforce the C1/C2 evidence matrix;
8. local Windows validation is run and its report is inspected before any implementation gate is marked passed.

## 11. Initial disposition

- Cross-contract field names and reference shapes: FROZEN BY THIS RECORD.
- Status vocabulary: FROZEN BY THIS RECORD.
- Separate source evidence record boundary: DECIDED; no expansion of the 16-event union.
- Hash recipe catalog: separate Phase 5B-3B record.
- Evidence artifact schema: IMPLEMENTED IN BRANCH; 70 definitions / 12 record-family roots / 15 positive fixtures / 36 negative probes authored; Windows validation pending.
- Primary ModelQualification/StructuralTransitionSnapshot schema extensions: IMPLEMENTED IN BRANCH; legacy root compatibility preserved; 36 positive fixtures / 52 negative probes authored; Windows validation pending.
- Cross-record semantic validator: NOT IMPLEMENTED.
- Local Windows execution of Phase 5B-3: NOT EXECUTED; do not claim acceptance until the integrated report passes.
- Main branch: UNCHANGED.
- Live trading authorization: NOT GRANTED.
