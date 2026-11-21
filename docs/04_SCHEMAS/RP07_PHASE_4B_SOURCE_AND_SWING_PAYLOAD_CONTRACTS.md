# RP-07 Phase 4B — Source and Swing Payload Contracts

- Decision Record ID: `QF-CISD-RP07-PHASE-4B-SOURCE-SWING-PAYLOADS-001`
- Version: 0.1.0
- Status: PAYLOAD CONTRACTS DECIDED / JSON SCHEMA INTEGRATED / SCHEMA VALIDATION PASSED / SEMANTIC VALIDATION PENDING
- Package: RP-07 — Schema & Invariant Engineering
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Dependencies: RP-01 through RP-06; RP-07 Phase 2 and Phase 3
- Schema: `docs/04_SCHEMAS/CISD_EVENT_CONTRACTS.schema.json`

## 1. Purpose and scope

This phase defines strict payload contracts for the first three source-evidence event families:

1. `SOURCE_CANDLE_REVISION`
2. `SOURCE_CORRECTION`
3. `SWING_CONFIRMATION`

The contracts implement the already-decided RP-01 source-evidence rules and RP-06 append-only correction/replay boundaries. They do not introduce new swing geometry, source trust ranking, freshness thresholds, structural-break semantics, or trading rules.

The three payloads are admitted into the tagged `DomainEventRecord` union. Existing nine legacy root records remain present as separate compatibility branches; no historical record is retroactively wrapped or assigned unobserved metadata.

## 2. Shared event-envelope requirements

All three event families use the existing `EventEnvelope` and must:

- carry the exact matching `event_type`;
- carry `source_lineage_id`;
- retain separate schema and semantic-contract versions;
- use canonical UTC timestamps for new domain records;
- use exact canonical decimal strings for market prices and tick sizes;
- exclude mutable universal lifecycle/status fields;
- retain source/replay lineage rather than infer it from display symbols or timestamps.

Additional lineage requirement:

- `SWING_CONFIRMATION` is derived evidence and requires `dataset_lineage_id`.
- Source ingestion/correction records require source lineage and must not fabricate a replay manifest.

Availability conditions:

- `OBSERVED_RECEIPT` requires envelope `availability_time` and the corresponding payload receipt timestamp.
- `SIMULATED_BAR_CLOSE` requires `availability_time` and an explicit versioned `availability_assumption_ref` (a `PolicyReference`).
- `UNKNOWN` must omit `availability_time`; it cannot satisfy point-in-time consumer eligibility.
- `recorded_at` remains persistence time and is not a substitute for source receipt or availability.

## 3. SOURCE_CANDLE_REVISION

### 3.1 Semantic identity

One immutable source observation/revision for one logical candle key:

- source/feed identity;
- canonical instrument identity;
- timeframe;
- bar open time.

A new material OHLC or instrument-specification revision creates a new `candle_revision_id`; an existing revision is never overwritten.

### 3.2 Required payload fields

- `source_observation_id`
- `candle_revision_id`
- `source_feed_id`
- `source_revision_identity`
- `instrument`
- `timeframe`
- `bar_open_time`
- `bar_close_time`
- `ohlc`
- `instrument_specification_snapshot`
- `calendar_reference`
- `content_hash`

`source_revision_identity` is exactly one of:

- provider-issued `provider_revision_id`; or
- locally assigned monotonic `local_observation_revision` for the logical candle key.

`source_received_time` is required when the envelope declares `OBSERVED_RECEIPT`. It must not be fabricated for simulated or unknown historical availability.

### 3.3 Integrity invariants

The JSON Schema enforces local types, required fields, exact revision-identity alternative, positive canonical decimal lexical forms, and the 64-character lowercase SHA-256 content-hash shape.

The semantic validator must additionally verify:

- the logical candle key is stable and unambiguous;
- bar open/close boundaries match the referenced versioned calendar;
- the candle is closed;
- OHLC envelope relations are valid;
- every OHLC price is exactly aligned to the historical tick size in the specification snapshot;
- source/feed and instrument provenance are internally consistent;
- the content hash recomputes from the contract-defined canonical revision content;
- observed receipt and availability ordering is truthful.

This payload represents an admitted source revision. Rejected/quarantined raw ingestion observations and their reason-code records remain a separate ingestion/health concern; this phase does not mislabel them as accepted candle revisions.

## 4. SOURCE_CORRECTION

### 4.1 Semantic identity

A correction is an immutable fact linking two distinct revisions of the same logical candle. It does not mutate the original revision or any derived event.

### 4.2 Required payload fields

- `correction_record_id`
- `source_feed_id`
- `instrument`
- `timeframe`
- `bar_open_time`
- `original_revision_id`
- `corrected_revision_id`
- `original_content_hash`
- `corrected_content_hash`
- `correction_reason`
- `correction_provenance`

`correction_source_received_time` is required when the envelope declares `OBSERVED_RECEIPT`.

### 4.3 Integrity invariants

The semantic validator must verify:

- original and corrected revisions resolve to the same logical candle key and source/feed lineage;
- the revision IDs are distinct;
- old and new content hashes are distinct for a material correction;
- the corrected revision exists and is itself an immutable source revision;
- correction provenance and reason are resolvable and trustworthy under the applicable admission policy;
- correction availability is not backdated;
- only actual dependent Swing windows and their true descendants are invalidated/re-evaluated;
- as-known history remains unchanged and corrected-dataset replay uses a separate lineage.

Provider trust ranking and conflict arbitration remain `DEFERRED`; an untrusted or ambiguous correction must be quarantined rather than silently applied.

## 5. SWING_CONFIRMATION

### 5.1 Semantic identity and geometry

The source window contains exactly seven candle revisions in canonical market-time order:

`[left-3, left-2, left-1, pivot, right-1, right-2, right-3]`

The pivot index is exactly `3`; left and right confirmation counts are each exactly `3`.

- `SWING_HIGH`: pivot High is strictly greater than every other High in the seven-candle window.
- `SWING_LOW`: pivot Low is strictly less than every other Low in the seven-candle window.
- Equal High rejects only the High predicate; equal Low rejects only the Low predicate.
- High and Low predicates are independent.
- A qualifying outside candle emits two separate events with distinct Swing IDs and shared source-window identity.
- OHLC does not establish intrabar order.

### 5.2 Required payload fields

- `swing_id`
- `swing_type`
- `instrument`
- `timeframe`
- `pivot_candle_revision_id`
- `source_window_candle_revision_ids` (exactly seven unique IDs)
- `pivot_window_index` (const 3)
- `pivot_price`
- `pivot_time`
- `confirmation_candle_revision_id`
- `confirmation_time`
- `left_confirmation_count` (const 3)
- `right_confirmation_count` (const 3)
- `calendar_reference`

The event envelope additionally requires `source_lineage_id` and `dataset_lineage_id`.

### 5.3 Temporal and source-window invariants

The semantic validator must verify:

- all seven IDs resolve in the declared dataset and source lineage;
- all seven revisions have the same canonical instrument and timeframe;
- source order is strictly increasing and calendar-contiguous;
- all seven bars are closed and valid;
- the pivot revision is exactly element 4 (zero-based index 3);
- the confirmation revision is exactly the final/rightmost element;
- `pivot_time` equals the pivot candle's close time;
- `confirmation_time` equals the final right-side candle's close time;
- pivot price equals the source High for `SWING_HIGH` or source Low for `SWING_LOW`;
- strict unique-extreme predicate passes using canonical decimal arithmetic;
- availability is no earlier than confirmation and every required source revision's availability;
- identical source IDs, pivot type, instrument/timeframe and contract version yield deterministic identity;
- correction creates a new corrected-lineage result and never mutates the original event.

The schema's seven-item array bound and `uniqueItems` do not prove ordering, membership, continuity, or strict-extreme geometry; those remain semantic invariants.

## 6. Canonical decimal correction

During Phase 4B inspection, the existing `CanonicalDecimal` lexical pattern was found to reject valid fractional values such as `0.1` and `1.25`. The primitive and its positive specialization were corrected.

Accepted examples:

- `0`
- `0.1`
- `0.001`
- `1`
- `1.25`
- `-0.5` (generic signed decimal only)

Rejected examples:

- `01`
- `1.0`
- `1.20`
- `1e-3`
- `+1`
- `-0`

`PositiveCanonicalDecimal` additionally rejects zero and all negative values. Exact tick alignment remains a semantic decimal-arithmetic check.

## 7. Root union and legacy compatibility

The root schema now contains:

- the original nine legacy record branches, unchanged in their definitions;
- one `DomainEventRecord` branch containing nine strict event wrappers: three source/swing wrappers from Phase 4B and six structural wrappers from Phase 4C.

Each wrapper binds one exact `event_type` constant to one payload definition. Envelope and payload objects reject undeclared properties. Unknown event types and event-type/payload mismatches fail closed.

The domain-event union remains strict and has no generic catch-all payload. RP-07 Phase 4C adds typed Structural Break, Structural Transition Snapshot, BOS role, MSS candidate/accepted role and consumption records. Lifecycle, Freshness, Eligibility, Dependency, Invalidation and Replay payloads remain for later dependency-ordered phases.

## 8. Validation boundary and evidence status

### Completed in repository tooling

- Schema fetched from the current development branch before modification.
- Semantic cross-record invariants integrated into `docs/04_SCHEMAS/CISD_EVENT_INVARIANTS.md` v0.2.0.
- JSON parse after each schema update: PASS.
- Legacy nine definitions retained.
- Root union expanded from nine to ten branches (nine legacy + one tagged domain-event union).
- Three event wrappers and exact discriminator constants added.
- Six positive domain-event fixtures authored (provider-issued and local-monotonic source revision identities, correction, Swing, UNKNOWN availability, and SIMULATED_BAR_CLOSE availability).
- Seventeen negative schema probes authored for discriminator, provenance, availability, lineage, cardinality, and strict-object-boundary failures.
- Targeted JavaScript regular-expression checks for canonical decimal examples: PASS.
- Availability assumptions and source/dataset lineage requirements integrated.

### Not yet established

- Full JSON Schema Draft 2020-12 validation: PASSED on Windows using isolated Python 3.14.7 environment and jsonschema 4.26.0; 72 definitions checked.
- Positive/negative JSON fixture suite: PASSED; 15/15 positive fixtures accepted and 22/22 negative probes rejected. See `docs/08_VALIDATION/RP07_SCHEMA_VALIDATION_EVIDENCE_20261121.md`.
- Cross-record semantic validator: NOT_IMPLEMENTED; normative invariant catalogue is updated, executable checks remain pending.
- Reference-model implementation/tests for source revisions, corrections and swings: NOT_IMPLEMENTED.
- Local Windows schema-validator execution: PASSED; top-level PowerShell orchestration has not yet been re-run end-to-end.
- Independent review: NOT_COMPLETED.
- Empirical validation: NOT_PERFORMED.
- Live authorization: NOT_GRANTED.

No claim of full schema validity or test execution is made from JSON parsing alone.

## 9. Deferred items

- Provider trust ranking and conflicting-provider arbitration.
- Rejected/quarantined ingestion event family and its final payload.
- Calendar registry schema and authoritative calendar source.
- Canonical content-hash projection implementation and source revision ID generator.
- Exact dependency-edge/invalidation event payloads and correction propagation implementation.
- Cross-record semantic validator implementation and execution.
- Reference-model implementation and local execution evidence.
