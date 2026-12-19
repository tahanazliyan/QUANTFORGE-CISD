# RP-07 Phase 5A-2b — Dataset Manifest and Source Coverage Contract

- Decision Record ID: \`QF-CISD-RP07-PHASE-5A2B-DATASET-MANIFEST-001\`
- Version: 0.1.0
- Status: CONTRACT BASELINE PROPOSED / SOURCE-ADMISSION DETAILS DEFERRED / IMPLEMENTATION NOT STARTED
- Branch: \`assistant/direct-development\`
- Date: 2026-11-22
- Dependencies: RP-01 through RP-06 canonical decision records; Phase 4B source payloads; Phase 4D replay contracts; Phase 4E semantic validation; Phase 4F identity implementation; Phase 5A-2a immutable registry artifact contracts

## 1. Purpose

This record defines an immutable, reproducible statement of the exact source-data universe and coverage scope available to a declared evaluation or replay.

A \`dataset_lineage_id\` identifies a lineage; it does not prove which source revisions belong to that lineage, whether the requested market-time interval is covered, whether expected bars are missing, or whether source history was synchronized.

The Dataset Manifest closes that evidence gap by binding:

1. exact source/feed, instrument, timeframe and market-time scope;
2. exact point-in-time cutoff and availability interpretation;
3. immutable Calendar, Instrument Specification and Source Revision Selection Policy artifacts;
4. the complete set of admitted source revision identities, or an immutable content-addressed index reproducing that set;
5. deterministic expected-slot generation and per-slot coverage accounting;
6. source synchronization evidence and unresolved gaps/conflicts;
7. append-only correction and parent/child lineage relationships; and
8. a versioned canonical content hash.

This is a source-neutral contract. It does not select a broker, market-data provider, MT5 extraction implementation, storage product, or provider-specific finality signal. Those belong to later evidence and adapter contracts.

## 2. Normative boundaries

The following rules remain authoritative and MUST NOT be changed by this contract:

- RP-01 requires real, valid, closed source candles; historical tick-size correctness; versioned calendar continuity; exact decimal/tick arithmetic; source lineage; and immutable revisions.
- RP-01 availability bases remain exactly \`OBSERVED_RECEIPT\`, \`SIMULATED_BAR_CLOSE\`, and \`UNKNOWN\`. Their meanings are not interchangeable.
- RP-02, RP-04 and RP-05 selector policies remain independent. The manifest does not define candidate ranking, tie-breaks, fallback behavior, or selector thresholds.
- RP-06 keeps \`AS_KNOWN_AT_TIME\` and \`CORRECTED_DATASET\` in distinct immutable lineages. Late evidence cannot be backdated. Corrections propagate only through actual dependency edges.
- Phase 4E checks recorded cross-record consistency; Phase 4F checks canonical event identity. Neither proves source coverage or market-data completeness.
- Phase 5A-2a registry artifacts are immutable control-plane evidence. The manifest resolves exact artifact IDs, versions and hashes; it does not replace those registries.
- A bar's market-time close boundary is not proof that the source had delivered a final bar by that time.
- Missing, unavailable, unsynchronized, partial, quarantined or conflicting source history is not an empty market and is not a scheduled closure.
- No specialist may infer completeness from the number of supplied events, the first/last timestamp, a successful API response, or a non-empty MT5 \`CopyRates\` result.

## 3. Architectural classification

A Dataset Manifest is an immutable dataset-evidence artifact, not a market-domain event.

It MUST NOT be added to the \`DomainEventRecord\` union merely to make it addressable. It is resolved by an exact immutable manifest key and content hash and is referenced by replay/validation context.

The manifest is distinct from:

- \`ReplayManifest\`: the Phase 4D event that records a replay operation, its mode, input/output lineage and policy/contract context;
- source candle revisions: the immutable market observations included or considered by a dataset;
- source admission evidence: the source-specific proof that an observation is admissible/final and that history is ready, defined in Phase 5A-2c;
- registry artifacts: Calendar, Instrument Specification and Policy objects defined in Phase 5A-2a.

A replay manifest MUST resolve to the exact Dataset Manifest(s) used as input/output. A lineage ID alone is insufficient.

## 4. Dataset Manifest logical envelope

The logical envelope is defined here before machine-readable schema integration. Property names below are the contract-level canonical names for this artifact family; implementation must preserve their meanings and closed-object boundaries.

| Field | Requirement |
|---|---|
| \`manifest_id\` | Stable, non-empty immutable identifier. |
| \`manifest_version\` | Immutable manifest format/content version; never reused for different content. |
| \`manifest_schema_version\` | Version of the Dataset Manifest structural contract. |
| \`manifest_hash_recipe_version\` | Version of the canonical manifest/index/coverage hash projection. |
| \`dataset_lineage_id\` | Exact immutable dataset lineage represented by this manifest. |
| \`lineage_mode\` | Exactly \`AS_KNOWN_AT_TIME\` or \`CORRECTED_DATASET\`; no \`LIVE_FORWARD\` mode is introduced. |
| \`parent_manifest_ref\` | Optional exact parent manifest reference for a derived/corrected dataset; required where the declared lineage relationship requires one. |
| \`parent_dataset_lineage_id\` | Parent lineage for a corrected dataset; must differ from the corrected output lineage. |
| \`source_feed_id\` | Canonical source/feed identity. |
| \`source_adapter_id\` / \`source_adapter_version\` | Exact acquisition adapter and version that produced the captured evidence. |
| \`coverage_scopes\` | One or more independently complete-or-incomplete exact coverage scopes, defined in Section 5. |
| \`evaluation_cutoff\` | Canonical UTC point-in-time cutoff for inclusion/eligibility decisions. |
| \`availability_basis_policy_ref\` | Exact immutable policy reference governing how availability bases are interpreted; it does not convert UNKNOWN into known availability. |
| \`calendar_artifact_refs\` | Exact Calendar artifact ID/version/content-hash references used to generate expected slots. |
| \`instrument_specification_artifact_refs\` | Exact historical Instrument Specification artifact references applicable to each scope/market-time segment. |
| \`source_revision_selection_policy_ref\` | Exact immutable Source Revision Selection Policy artifact reference. |
| \`source_revision_index_ref\` | Exact immutable index root and content hash reproducing the source revision set. |
| \`coverage_ledger_ref\` | Exact immutable coverage-ledger root and content hash reproducing every expected slot and its disposition. |
| \`synchronization_evidence_refs\` | Exact immutable references to acquisition/synchronization evidence. Their source-specific grammar is deferred to Phase 5A-2c. |
| \`correction_set_refs\` | Exact correction identities included in a corrected dataset; empty for an uncorrected as-known dataset. |
| \`provenance\` | Manifest producer, creation context, source publication/acquisition references and authority evidence. |
| \`recorded_at\` | Canonical UTC time the manifest was persisted; not a substitute for source receipt, availability or evaluation cutoff. |
| \`content_hash\` | Lowercase SHA-256 digest of the canonical manifest content projection. |

The machine-readable schema MUST reject unknown properties. A future schema version may add fields only through an explicit contract version change; old manifests are not rewritten.

### 4.1 Identity and immutable-key rules

The immutable manifest key is \`(manifest_id, manifest_version)\`.

- The same key with the same canonical projection and hash is an idempotent duplicate.
- The same key with different canonical content or hash is an immutable-key conflict and MUST be quarantined.
- A changed scope, cutoff, revision set, registry artifact, coverage disposition, synchronization evidence, correction set, or lineage creates a new manifest identity/version.
- No last-write-wins, mutable manifest status, or in-place repair is allowed.
- A manifest is a snapshot of evidence, not a live query whose answer can change after publication.

## 5. Exact coverage scope

Each element of \`coverage_scopes\` MUST describe one unambiguous source-data partition:

- \`source_feed_id\`;
- canonical \`instrument_id\`;
- exactly one \`timeframe\`;
- \`market_time_start\`;
- \`market_time_end\`;
- explicit interval convention \`[market_time_start, market_time_end)\`;
- applicable Calendar artifact reference(s);
- applicable Instrument Specification artifact reference(s);
- expected-slot generator version;
- scope-level coverage ledger reference and deterministic counts.

The market-time interval is half-open. Expected candle slots are selected by their canonical bar-open identity in that interval. Scope endpoints MUST be aligned to the applicable calendar/timeframe schedule; an implementation MUST NOT silently round or widen a requested interval.

Each included candle revision must resolve to a complete bar whose open/close boundaries match the applicable calendar and timeframe. A forming or partial bar cannot be represented as an admitted closed-candle slot.

A manifest may contain several scopes, but each scope is independently evaluated. No completeness result for one instrument, timeframe, feed, calendar, or interval may be generalized to another.

A requested timeframe set is represented as multiple exact scope records, not a single broad label that obscures which timeframes were actually covered.

## 6. Expected-slot generation

### 6.1 Deterministic generator inputs

The expected-slot generator MUST be a pure, deterministic function of:

1. exact coverage-scope boundaries;
2. canonical instrument and timeframe;
3. exact Calendar artifact ID, version and content hash;
4. calendar resolver/generator implementation version;
5. the calendar's effective interval and applicable session/holiday/exception rules.

It MUST NOT depend on:

- local PC timezone or current UTC offset;
- current broker terminal settings;
- wall-clock time at validation;
- event arrival/storage order;
- current provider responses;
- inferred holidays or hand-edited gap filling.

The generator produces a canonical ordered sequence of expected tradable bar slots and a separate ordered sequence of non-trading intervals. Each expected slot has a deterministic identity derived from the scope identity, calendar artifact hash, timeframe, bar-open time and expected bar-close time under a versioned slot-identity recipe.

### 6.2 Expected bars versus non-trading intervals

The calendar output MUST distinguish:

- **Expected tradable bar slot:** a bar is expected from the applicable schedule.
- **Scheduled no-trading interval:** the authoritative calendar says no bar is expected (for example, a scheduled weekend, holiday or session break).
- **Evidenced exceptional closure:** an authoritative, versioned closure record overrides an otherwise expected trading interval.
- **Unresolved schedule interval:** the calendar, timezone/DST rule, effective version or exception evidence is missing or ambiguous.

A scheduled closure is not an expected candle slot and MUST NOT be inserted into the source candle revision index as a synthetic candle.

An exceptional closure requires an exact resolvable evidence reference and applicability interval. A gap in source data MUST NOT be reclassified as a holiday or closure merely to improve coverage.

If the expected-slot sequence cannot be deterministically generated for the entire requested scope, the scope is \`BLOCKED\`; the generator must not estimate the missing schedule.

### 6.3 Calendar boundaries and DST

The generator consumes the exact pinned Calendar artifact from Phase 5A-2a, including timezone database release/hash, resolver version, session schedule, holiday/exception rules and explicit ambiguous/nonexistent local-time behavior.

Calendar session windows use their declared boundary convention (the 5A-2a default is \`[open, close)\`). The generator must test exact open/close boundaries, DST gaps/folds and historical timezone-rule changes.

IANA timezone data alone does not establish broker trading hours, CFD schedules, FX rollover, holidays or feed-specific bar alignment. Those must be present in the Calendar artifact with provenance. Missing historical broker-server timezone mapping blocks UTC normalization and calendar-contiguity claims for the affected data; raw server-time evidence may be retained without being mislabeled as UTC.

## 7. Source Revision Index

### 7.1 Exact dataset universe

The \`source_revision_index_ref\` MUST reproduce the exact immutable set of source candle revision identities included in the manifest. A lineage ID, count, time range or list of Swing events is not a substitute.

The logical index contains, for each revision:

- exact \`candle_revision_id\`;
- exact source-feed and source-lineage identity;
- canonical instrument and timeframe;
- bar-open and bar-close market times;
- immutable content hash;
- source revision identity (provider-issued or local monotonic identity as allowed by RP-01);
- exact Calendar and Instrument Specification references;
- declared availability basis and availability time only when permitted by that basis;
- exact source-admission evidence reference when available under the applicable admission contract;
- inclusion/selection disposition under the exact Source Revision Selection Policy.

The index MUST also make all admitted competing revisions for the same logical candle key discoverable. If a unique selected revision cannot be determined under the referenced policy, the logical slot is unresolved; the manifest must not silently choose the newest timestamp, last-arriving row, highest revision number or lexical ID unless that exact rule is already part of the approved policy.

The index is an immutable inventory, not a mutable "current candle" table. Revisions remain append-only.

### 7.2 Canonical ordering and reproducibility

The logical revision index is sorted by a contract-defined canonical key:

1. source/feed identity;
2. canonical instrument identity;
3. timeframe;
4. bar-open market time;
5. candle revision identity.

The key comparison is exact and case-sensitive where identifiers are case-sensitive. Duplicate logical identities with conflicting content are represented as conflicts and block the affected scope; they are never collapsed by last-write-wins.

Physical storage may inline the index or store it in immutable content-addressed chunks. These are storage encodings only: after resolution, both MUST yield the same canonical logical ordered sequence and root hash. Chunk boundaries, file paths, compression, host and retrieval order MUST NOT change the logical hash.

If chunking is used, the root index MUST pin:
- index schema/version and hash recipe;
- exact chunk sequence and each chunk hash;
- total revision count;
- canonical first/last key per chunk;
- non-overlapping, gap-free key-range partitioning;
- the final canonical logical root hash.

A missing, duplicated, overlapping, out-of-order, hash-mismatched or unresolved chunk makes the index unresolved and blocks completeness.

### 7.3 Revision selection is not provider arbitration

The manifest pins the exact Source Revision Selection Policy but does not create a new provider-trust ranking or conflict-arbitration rule.

The policy must be an immutable Phase 5A-2a Policy artifact whose family is \`SOURCE_REVISION_SELECTION\`. If the policy does not define a deterministic choice for the available candidates, the slot is ambiguous/blocked. The manifest cannot repair an under-specified policy.

## 8. Coverage Ledger and slot dispositions

The \`coverage_ledger_ref\` resolves to an immutable, deterministic accounting of every generated expected slot and every non-trading interval intersecting the scope.

### 8.1 Expected-slot dispositions

Each expected tradable slot MUST have exactly one final accounting disposition in a given manifest:

| Disposition | Meaning | Complete coverage? |
|---|---|---|
| \`ADMITTED_REVISION\` | Exactly one policy-selected, resolvable, admitted closed source candle revision is bound to the slot. | Yes |
| \`MISSING\` | No admissible source revision is present for the expected slot. | No |
| \`UNAVAILABLE\` | Acquisition/source history was unavailable or not ready for the expected slot. | No |
| \`QUARANTINED\` | One or more candidate observations/revisions exist but are rejected or quarantined due to a conflict or failed admission condition. | No |
| \`UNRESOLVED\` | The slot's source revision, schedule, identity, admission, correction or selection state cannot be determined uniquely. | No |

A slot cannot have more than one final disposition. Supporting candidate revisions, acquisition observations and findings may be referenced separately without changing the one-disposition rule.

Only \`ADMITTED_REVISION\` counts as covered expected market data. The following are not covered bars: missing, unavailable, quarantined or unresolved slots.

### 8.2 Non-trading interval dispositions

Non-trading intervals are accounted separately from expected bar slots:

- \`SCHEDULED_CLOSURE\`: generated by the exact applicable Calendar artifact.
- \`EVIDENCED_EXCEPTIONAL_CLOSURE\`: supported by an exact authoritative closure evidence reference and applicable effective interval.
- \`UNRESOLVED_NON_TRADING_INTERVAL\`: schedule or closure evidence cannot be resolved.

The first two explain why no candle is expected; they do not create candle records or fill an expected slot. An unresolved interval blocks the affected scope.

### 8.3 Accounting completeness versus data completeness

The ledger MUST expose two separate results:

1. **Accounting completeness:** every generated expected slot and non-trading interval has exactly one ledger entry and all index/ledger hashes resolve.
2. **Source data completeness:** every expected tradable slot has \`ADMITTED_REVISION\`, and every non-trading interval is resolved as scheduled or authoritatively exceptional closure.

A ledger can be fully accounted while the dataset remains incomplete because one or more slots are missing, unavailable, quarantined or unresolved.

The scope result is one of:

- \`COMPLETE\`: accounting is complete; all expected slots have admitted revisions; all non-trading intervals are resolved; all required registry, index, synchronization and correction references resolve.
- \`INCOMPLETE\`: the schedule and ledger are resolvable, but at least one expected slot lacks an admitted revision or a known source-history gap/conflict remains.
- \`BLOCKED\`: a required calendar, registry artifact, index, ledger, synchronization evidence, source identity, policy, correction relationship or schedule fact is missing, ambiguous, hash-mismatched or otherwise not safely resolvable.

A scope MUST NOT be marked \`COMPLETE\` solely because its ledger entries sum to an expected count. The actual selected revisions and all required evidence must resolve.

### 8.4 Scope of impact

Completeness is evaluated at the smallest exact scope required by the consumer. A gap outside a declared evaluation interval does not automatically invalidate an unrelated scope. A gap inside the scope blocks any invariant whose candidate universe or continuity proof can depend on that gap.

A specialist may consume a narrower complete sub-scope only when its requested proof window is wholly contained in that sub-scope and the applicable canonical rule does not require a wider candidate universe. It must not use a local complete result to claim completeness for a larger selector universe.

No automatic truncation, nearest-complete-window substitution, fallback to older candidates, or gap interpolation is permitted.

## 9. Synchronization and source-readiness evidence

The manifest MUST reference immutable synchronization/acquisition evidence for every source scope. The evidence must identify, at minimum where the adapter exposes it:

- source/feed and adapter identity/version;
- requested and returned market-time ranges;
- acquisition start/completion times;
- requested and returned record counts or equivalent exact range accounting;
- source history readiness/synchronization result;
- partial, unavailable, still-downloading, revised or conflicted conditions;
- errors/retry/reconciliation facts relevant to the requested interval;
- raw observation/index hashes and exact resulting revision-index reference.

This section defines the manifest's required references and coverage consequences, not a universal provider-specific synchronization payload. Phase 5A-2c defines source-specific finality, receipt provenance and readiness grammar.

A generic \`synchronized=true\` flag is insufficient without the evidence and exact requested scope to which it applies. A successful request, positive record count, reconnection, or terminal "ready" indicator does not by itself prove the entire historical interval is complete.

If synchronization evidence is absent or cannot establish readiness for a required range, the scope is \`BLOCKED\` or \`INCOMPLETE\` as appropriate; it is never silently treated as an empty market or complete history.

## 10. Availability and point-in-time cutoff

The manifest's \`evaluation_cutoff\` is a canonical UTC knowledge-time boundary. It is distinct from bar market time, source receipt time, manifest \`recorded_at\`, and replay execution time.

For point-in-time inclusion:

- \`OBSERVED_RECEIPT\` may be considered available only from genuinely observed receipt evidence and its provenance. A timestamp value alone does not prove that the acquisition path observed it.
- \`SIMULATED_BAR_CLOSE\` may be used only under the exact versioned availability-assumption policy. It remains a research assumption, not proof of historical provider receipt.
- \`UNKNOWN\` has no inferred availability time and fails closed for point-in-time eligibility. Such raw evidence may be retained in a non-eligible inventory, but cannot support a complete eligible candidate universe where its absence/availability could affect the result.

A source revision with availability later than the manifest cutoff MUST NOT be included as available evidence in an \`AS_KNOWN_AT_TIME\` manifest. It cannot be backdated to bar close, acquisition start, file creation, or an inferred provider time.

If later acquisition discovers a late revision or correction, the earlier as-known manifest remains byte-for-byte and semantically immutable. A new manifest/evaluation may record the later-known evidence at its truthful availability time. The new result does not rewrite the earlier as-known decision.

The manifest hash includes the exact cutoff and availability interpretation. Changing either creates a new manifest.

## 11. Correction and replay-lineage rules

### 11.1 AS_KNOWN_AT_TIME

An \`AS_KNOWN_AT_TIME\` manifest:

- declares the exact cutoff;
- includes only revisions and correction facts genuinely available by that cutoff under their declared availability basis;
- excludes corrections not available at that cutoff;
- preserves the original source and dataset lineage;
- never uses a later corrected value to rewrite an earlier source revision, Swing, selector result or decision.

A later-discovered correction does not mutate or retroactively invalidate the old manifest's knowledge-time contents. Its effect is represented in a later append-only record/evaluation, with RP-06 dependency-scoped invalidation and reevaluation.

### 11.2 CORRECTED_DATASET

A \`CORRECTED_DATASET\` manifest:

- MUST have a new \`dataset_lineage_id\` distinct from the parent/as-known lineage;
- MUST identify its parent manifest and parent dataset lineage;
- MUST pin the exact correction set and corrected source revision identities;
- MUST include the correction provenance/availability facts and the exact source-revision selection policy;
- MUST use a cutoff no earlier than the genuine availability of every correction included;
- MUST preserve the original parent manifest and all prior event/decision identities.

A corrected dataset is a new immutable evidence universe, not an update to the original. The corrected manifest may be compared with its parent, but outputs and replay identities remain distinct.

### 11.3 Correction closure

The manifest pins the exact source revisions/correction set; it does not itself determine downstream dependency closure. Phase 4D/4E dependency and invalidation records, followed by the RP-06 specialist closure validator, determine which descendants are actually affected.

A correction MUST NOT invalidate unrelated records merely because they share an instrument, timeframe, date range or dataset parent. Conversely, an affected descendant cannot be treated as valid in a corrected replay until its exact dependency/invalidation/reevaluation state is resolved.

## 12. Content integrity and deterministic hashing

Dataset Manifest integrity uses RFC 8785 JSON Canonicalization Scheme (JCS) and SHA-256, with a dedicated \`manifest_hash_recipe_version\`.

This recipe is distinct from:
- Phase 4F Event Identity projection;
- Phase 5A-2a Registry Artifact content-hash projection;
- source candle revision content hashes;
- index chunk hashes and coverage-ledger hashes.

No projection may be reused by assumption. Each has its own exact versioned inclusion/exclusion contract and known-answer tests.

The manifest content projection MUST include:

- manifest ID/version and schema version;
- dataset lineage and lineage mode;
- parent manifest/lineage references;
- all exact source/feed/adapter identities;
- every coverage scope and interval boundary;
- evaluation cutoff and availability policy reference;
- exact registry artifact IDs, versions and hashes;
- source revision index root hash and logical item count;
- coverage ledger root hash and expected-slot/non-trading interval counts;
- synchronization evidence references and their content hashes;
- correction set and parent relationship;
- provenance fields that establish evidence authority.

The projection MUST exclude:

- \`content_hash\` itself;
- mutable delivery/retry counters;
- host-local paths, machine names and storage locations;
- chunk transport order when the canonical logical order is unchanged;
- compression/container metadata;
- mutable storage timestamps unrelated to evidence;
- local process IDs and nondeterministic diagnostics.

The exact field-level projection MUST be frozen under \`manifest_hash_recipe_version\` and accompanied by known-answer vectors before implementation. Unknown fields, duplicate JSON keys, non-finite numbers, invalid Unicode, non-canonical identifiers/timestamps/decimals or unsupported recipes MUST reject the manifest.

A hash proves byte/content identity under the declared projection; it does not prove that the source publisher was authoritative, that a bar was final, or that the coverage claim is true. Those require independent provenance, registry and source-admission validation.

## 13. Deterministic findings and result semantics

The manifest validator is read-only and returns deterministic findings. The following stable finding families are required; exact machine-readable codes may be refined during schema/test integration without changing their meaning:

- \`MANIFEST_IDENTITY_CONFLICT\`
- \`MANIFEST_HASH_MISMATCH\`
- \`UNSUPPORTED_MANIFEST_HASH_RECIPE\`
- \`DATASET_LINEAGE_MISMATCH\`
- \`PARENT_LINEAGE_MISMATCH\`
- \`COVERAGE_SCOPE_INVALID\`
- \`COVERAGE_INTERVAL_NOT_ALIGNED\`
- \`CALENDAR_REFERENCE_UNRESOLVED\`
- \`CALENDAR_EFFECTIVE_RANGE_MISMATCH\`
- \`EXPECTED_SLOT_GENERATION_UNRESOLVED\`
- \`REVISION_INDEX_MISSING\`
- \`REVISION_INDEX_HASH_MISMATCH\`
- \`REVISION_INDEX_PARTITION_INVALID\`
- \`DUPLICATE_LOGICAL_CANDLE_CONFLICT\`
- \`REVISION_SELECTION_AMBIGUOUS\`
- \`EXPECTED_SLOT_UNACCOUNTED\`
- \`EXPECTED_SLOT_MISSING\`
- \`EXPECTED_SLOT_UNAVAILABLE\`
- \`EXPECTED_SLOT_QUARANTINED\`
- \`EXPECTED_SLOT_UNRESOLVED\`
- \`EXCEPTIONAL_CLOSURE_UNEVIDENCED\`
- \`SYNCHRONIZATION_EVIDENCE_MISSING\`
- \`SYNCHRONIZATION_SCOPE_MISMATCH\`
- \`SOURCE_HISTORY_INCOMPLETE\`
- \`UNKNOWN_AVAILABILITY_USED\`
- \`REVISION_AVAILABLE_AFTER_CUTOFF\`
- \`CORRECTION_NOT_AVAILABLE_AT_CUTOFF\`
- \`CORRECTED_LINEAGE_NOT_DISTINCT\`
- \`CORRECTION_SET_MISMATCH\`
- \`REGISTRY_ARTIFACT_HASH_MISMATCH\`
- \`INSTRUMENT_SPECIFICATION_SCOPE_MISMATCH\`

Top-level manifest validation outcomes are:

- \`DATASET_MANIFEST_VALID\`: structure, identity, registry/index/ledger references and accounting are internally valid. This status alone does not mean every source slot is complete.
- \`DATASET_SCOPE_COMPLETE\`: the declared scope meets the full source-data completeness conditions in Section 8.3.
- \`DATASET_SCOPE_INCOMPLETE\`: the schedule/ledger can be evaluated, but known expected source data is missing, unavailable or quarantined.
- \`DATASET_SCOPE_BLOCKED\`: required evidence or deterministic resolution is absent/ambiguous, so completeness cannot be concluded.

These outcomes are not market-structure findings and do not authorize a Swing, break, model qualification or trade. A manifest can be structurally valid while its scope is incomplete or blocked.

## 14. Required tests before implementation

The contract implementation MUST include positive, negative, boundary, ambiguity, late-arrival, correction and determinism tests.

### 14.1 Scope and expected-slot tests

- Exact half-open start/end boundaries.
- Misaligned scope endpoints rejected rather than rounded.
- Session open/close boundary behavior.
- Multiple timeframes represented as separate exact scopes.
- Same symbol with different source/feed calendars.
- Calendar version effective-range boundary and overlapping version rejection.
- Weekend, holiday, session break and evidenced early/exceptional close.
- DST forward gap, backward fold and historical timezone-rule change.
- Different host timezone/OS produces identical expected slots.
- Missing calendar/timezone evidence blocks slot generation.

### 14.2 Revision-index and selection tests

- Empty index for a scope with expected slots is incomplete, not complete.
- Exact canonical revision ordering and permutation-invariant root hash.
- Same logical candle with multiple revisions and deterministic policy resolution.
- Under-specified or ambiguous revision selection blocks the slot.
- Duplicate identity with identical content is idempotent.
- Same identity with changed content/hash is quarantined conflict.
- Missing, duplicate, overlapping, out-of-order or hash-mismatched index chunk.
- Wrong instrument, timeframe, feed, source lineage or calendar/specification reference.
- Exact historical tick-size specification changes across the coverage interval.

### 14.3 Coverage and synchronization tests

- Every expected slot has exactly one disposition.
- Missing/unavailable/quarantined/unresolved slot prevents complete scope.
- Scheduled closure does not create a synthetic candle or missing expected slot.
- Exceptional closure requires exact authoritative evidence and effective interval.
- Fully accounted ledger with one missing bar is INCOMPLETE, not COMPLETE.
- Partial positive retrieval count, zero count, error, timeout or reconnect does not prove complete history.
- Requested/returned range mismatch and unsynchronized history block or mark incomplete as specified.
- Synchronization evidence for another instrument/timeframe/range cannot satisfy the scope.
- Unresolved source conflict cannot be relabeled as no-trading interval.

### 14.4 Availability, correction and replay tests

- OBSERVED_RECEIPT with real receipt provenance and cutoff boundary.
- OBSERVED_RECEIPT timestamp asserted without acquisition evidence is insufficient.
- SIMULATED_BAR_CLOSE requires exact policy and remains labeled as an assumption.
- UNKNOWN availability cannot be promoted to point-in-time eligible evidence.
- Late-arriving revision excluded from earlier as-known manifest; earlier hash unchanged.
- Correction available after cutoff cannot enter the earlier as-known manifest.
- Corrected dataset has distinct lineage, exact parent and correction set.
- Corrected output cannot reuse parent manifest or rewrite parent event/decision identity.
- Only true dependency descendants are invalidated in RP-06 closure tests.

### 14.5 Integrity and determinism tests

- RFC 8785/JCS known-answer vectors and SHA-256 known answers.
- Manifest, index and coverage-ledger projection separation.
- Unknown property, duplicate key, non-finite number, invalid Unicode and unsupported recipe rejection.
- Same logical content with different chunk boundaries yields the same logical root hash.
- Event delivery order, file enumeration order, host path and compression do not affect canonical results.
- Identical inputs/cutoff/policies produce byte-identical deterministic reports.

## 15. Implementation sequence and gates

The following order is mandatory:

1. Review and freeze the contract-level Dataset Manifest fields, scope model, slot dispositions, coverage semantics and lineage rules.
2. Define the exact manifest/index/coverage-ledger canonical projections and known-answer vectors; do not reuse Phase 4F or registry hash recipes by assumption.
3. Define closed Draft 2020-12 schemas for the manifest, revision index and coverage ledger, preserving the existing DomainEventRecord union.
4. Define the deterministic calendar expected-slot adapter interface against Phase 5A-2a artifacts; do not implement a broker-specific calendar without source evidence.
5. Define source-revision index resolution and policy-driven selection without inventing provider arbitration.
6. Define deterministic coverage evaluation and finding ordering.
7. Integrate synchronization evidence references while leaving provider-specific finality/receipt grammar to Phase 5A-2c.
8. Add positive, negative, boundary, ambiguity, late-arrival, correction and determinism fixtures.
9. Integrate manifest/index/ledger validation into the local validation runner.
10. Execute on the target Windows environment and capture actual output before marking any implementation gate passed.

No RP-01 Swing/selector specialist validator may claim a complete candidate universe until the exact requested scope has a \`DATASET_SCOPE_COMPLETE\` result and all other RP-06 admission preconditions pass.

## 16. Explicit exclusions and deferred decisions

This contract does NOT:

- select a market-data vendor, broker, exchange, calendar publisher or holiday source;
- define broker-specific session hours, rollover, holidays or DST rules;
- define provider-specific finality, receipt, synchronization or source-health payload grammar (Phase 5A-2c);
- invent provider trust ranking, conflict arbitration or revision-selection behavior;
- define numeric freshness TTLs, heartbeat periods or latency thresholds;
- add a generic \`is_closed\` field to source candle payloads;
- add Dataset Manifest or coverage-ledger records to the DomainEventRecord union;
- decide ProtectedLevel derived-versus-persisted identity;
- define C1/C2 qualification serialization;
- implement an MT5 extraction adapter, Python acquisition pipeline or storage backend;
- implement RP-01 through RP-06 specialist validators;
- modify existing Phase 4B/4D event payloads or reinterpret legacy records;
- change \`main\`, grant live trading authorization, or authorize AutoTrading.

## 17. Initial disposition

- Dataset Manifest: CONTRACT BASELINE PROPOSED.
- Exact coverage scope and half-open interval semantics: DEFINED.
- Expected tradable bar versus scheduled/exceptional closure: DEFINED.
- Revision index and deterministic source revision selection boundary: DEFINED.
- Per-slot coverage dispositions and completeness outcomes: DEFINED.
- Synchronization evidence references: REQUIRED / SOURCE-SPECIFIC GRAMMAR DEFERRED TO 5A-2c.
- Availability/cutoff and late-arrival handling: DEFINED.
- Corrected-dataset distinct lineage and exact correction set: DEFINED.
- Manifest/index/ledger machine-readable schemas: NOT IMPLEMENTED.
- Manifest/index/ledger hash vectors: NOT IMPLEMENTED.
- Expected-slot generator and coverage evaluator: NOT IMPLEMENTED.
- Source Admission contract: NEXT SUBPHASE 5A-2c.
- Validation Context Resolver: PENDING 5A-2d.
- Evidence reconciliation and traceability-matrix corrections: PENDING 5A-2e.
- RP-01 specialist validator: NOT STARTED.
- \`main\`: UNCHANGED.
- Live trading authorization: NOT GRANTED.
