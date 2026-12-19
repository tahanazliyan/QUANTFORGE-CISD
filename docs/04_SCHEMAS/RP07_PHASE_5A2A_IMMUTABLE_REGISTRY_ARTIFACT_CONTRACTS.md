# RP-07 Phase 5A-2a — Immutable Registry Artifact Contracts

- Decision Record ID: `QF-CISD-RP07-PHASE-5A2A-REGISTRY-ARTIFACTS-001`
- Version: 0.1.0
- Status: CONTRACT BASELINE PROPOSED / SOURCE SELECTION OPEN / IMPLEMENTATION NOT STARTED
- Branch: `assistant/direct-development`
- Date: 2026-11-22
- Dependencies: Phase 5A-2 Registry and Dataset Completeness Audit; Phase 4B source payloads; Phase 4D policy references; Phase 4F JCS/identity implementation

## 1. Purpose

This record specifies the first immutable evidence-registry artifact contracts:

1. Calendar Registry;
2. Instrument Specification Registry;
3. Policy Registry; and
4. the common registry-artifact envelope, content-integrity and resolution rules.

This is a source-neutral contract. It does not select a broker, market-data provider, holiday publisher, or registry hosting product. It does not yet define Dataset Manifest, Source Admission, or the Validation Context Resolver; those remain Phase 5A-2b through 5A-2d.

The contract is designed to resolve the existing Phase 4B/4D references without silently changing their meaning or breaking legacy records.

## 2. Architecture decision

Registry artifacts are immutable control-plane evidence objects, not market-domain events.

They MUST NOT be added to the `DomainEventRecord` union merely to make them addressable. They are stored in a versioned registry artifact set and resolved by exact typed key:

- Calendar: `(calendar_id, calendar_version)`
- Instrument specification: `(instrument_id, specification_version, applicability_scope)`
- Policy: `(policy_id, policy_version)`

Each key MUST resolve to exactly one immutable artifact and one content hash. A key that resolves to zero artifacts, multiple artifacts, or conflicting hashes is unresolved and blocks the dependent validation.

### 2.1 Compatibility with existing event contracts

The current event schema already contains:
- `SourceCalendarReference(calendar_id, calendar_version)`;
- `SourceInstrumentSpecificationSnapshot(specification_version, tick_size)`;
- `InstrumentIdentity(instrument_id, display_symbol?, venue?, specification_version?)`;
- `PolicyReference(policy_id, policy_version)`;
- `ReplayManifestPayload` references to dataset lineage and policy versions.

Phase 5A-2a does not add hash fields to these existing structures. Instead, the immutable registry index maps each existing exact ID/version reference to one artifact and verifies the artifact's stored content hash. This preserves the Phase 4B/4D payload contract while closing the external-reference resolution gap.

The instrument snapshot's embedded `tick_size` remains a denormalized evidence copy. The registry artifact is the historical specification authority; the semantic validator MUST verify that the snapshot's version and tick size exactly match the resolved artifact. A mismatch is a hard finding, not an invitation to choose one value.

No current registry artifact may be mutated in place. If the content changes, publish a new version and update only newly created records/replays to reference it. Existing event identity and historical evaluation are not rewritten.

## 3. Common Registry Artifact Envelope

Every registry artifact MUST carry the following logical envelope. Exact JSON property names and the machine-readable JSON Schema are deferred to the schema integration substep after this contract review.

| Field | Requirement |
|---|---|
| `artifact_type` | Closed discriminator: `CALENDAR`, `INSTRUMENT_SPECIFICATION`, or `POLICY`. |
| `artifact_id` | Stable, non-empty, case-sensitive family-specific identifier. |
| `artifact_version` | Immutable version label; never reused for different content. |
| `artifact_schema_version` | Version of the artifact's structural contract. |
| `registry_hash_recipe_version` | Version of the canonical content-hash projection and encoding. |
| `scope` | Exact applicability scope required by the artifact family. |
| `effective_from` | Canonical UTC timestamp at which the artifact becomes applicable. |
| `effective_to` | Optional canonical UTC exclusive upper bound; absent means no declared end, not infinite truth. |
| `artifact_body` | Family-specific canonical content. |
| `provenance` | Issuer/source references, source publication/version, acquisition details and authority evidence. |
| `content_hash` | Lowercase SHA-256 digest of the canonical artifact content projection. |
| `recorded_at` | Canonical UTC persistence time; not a substitute for source publication/effective time. |

### 3.1 Effective interval semantics

Effective intervals use UTC and half-open semantics: `[effective_from, effective_to)`.

- The lower bound is inclusive.
- The upper bound is exclusive.
- An absent upper bound means no known end has been declared.
- The resolver MUST check the artifact's effective interval against the relevant market-time or policy-evaluation time as specified by the family.
- Overlapping artifacts for the same exact applicability scope are invalid unless a family-specific, separately approved precedence contract explicitly permits them.
- No implicit latest-version-wins, nearest-date, current-version, or local-machine fallback is allowed.

An artifact can be published/recorded later than its effective start. Its historical applicability does not imply it was known or available at an earlier point-in-time cutoff. Any point-in-time consumer must also check provenance/availability under RP-06; effective time and knowledge/availability time are distinct.

### 3.2 Content hash and immutability

Use canonical JSON serialization based on RFC 8785 JCS and SHA-256, with a separately versioned registry hash projection. The projection MUST include:
- artifact type, ID and version;
- artifact schema version;
- applicability scope;
- effective interval;
- complete family-specific artifact body;
- provenance fields that are part of the artifact's evidentiary authority.

The projection MUST exclude:
- the `content_hash` field itself;
- transport/delivery attempts and retry counters;
- host-local paths and machine-specific state;
- mutable storage metadata;
- `recorded_at` if it is only the local registry persistence timestamp.

The exact inclusion/exclusion list is part of `registry_hash_recipe_version` and MUST be tested with known-answer vectors before implementation. Do not assume the Phase 4F event identity projection is interchangeable with this registry artifact projection.

Integrity rules:
1. Same artifact type/ID/version with same hash and same canonical content is an idempotent duplicate.
2. Same artifact type/ID/version with different hash/content is an immutable-key conflict and MUST be quarantined.
3. Same hash with different artifact type or key is not automatically the same artifact.
4. A hash mismatch, unsupported hash recipe, duplicate JSON key, non-finite number, or non-canonical encoding blocks resolution.
5. No last-write-wins behavior is permitted.

## 4. Calendar Registry Artifact

### 4.1 Required identity and scope

A Calendar artifact MUST identify:
- `calendar_id` and `calendar_version`;
- calendar family: market-session calendar or other explicitly defined schedule class;
- venue/market/feed applicability;
- instrument or instrument-class applicability;
- supported timeframe/bar-schedule scope;
- effective interval;
- provenance for the market schedule and its publisher/authority.

A calendar ID MUST NOT ambiguously combine unrelated broker-server clocks or instrument schedules. If two feeds have different trading hours, daily rollover, holiday treatment or bar alignment, they require distinct applicability scopes and, where necessary, distinct calendar artifacts.

### 4.2 Timezone and DST rule set

The artifact MUST pin:
- canonical IANA timezone identifier where the schedule is defined in civil local time;
- exact IANA Time Zone Database release;
- exact timezone-data artifact or package identity and cryptographic hash used by the resolver;
- resolver implementation and version;
- explicit handling of ambiguous and nonexistent local wall times.

The timezone database defines civil timezone/DST rules. It does NOT define a broker's trading sessions, CFD trading hours, FX daily rollover, instrument holidays, or feed-specific bar alignment. Those belong to the market-calendar body and must have separate provenance.

For ambiguous or nonexistent local times around DST transitions, the resolver MUST apply an explicit calendar rule or return an unresolved/blocked result. It MUST NOT silently guess an offset or use the operating system's current timezone setting.

For deterministic Windows execution, the timezone data must be explicitly packaged or pinned. Python's `zoneinfo` may use system timezone data or the first-party `tzdata` package; Windows systems commonly lack a standard IANA database path, so relying on whichever host happens to be installed is not deterministic.

### 4.3 Schedule and closure model

The calendar body MUST define:
- weekly session windows and their timezone basis;
- explicit session labels and their meaning;
- expected bar-open schedule or a deterministic rule to generate it for each supported timeframe;
- market open/close boundary semantics;
- scheduled weekends, holidays and session breaks;
- exceptional closures only when supported by authoritative evidence;
- effective dates and provenance for exceptions.

The expected-slot generator MUST distinguish:
1. expected tradable bar slot;
2. scheduled no-trading interval;
3. explicitly evidenced exceptional closure;
4. expected slot with missing/unavailable source data.

A scheduled closure is not a missing candle. A missing expected bar cannot be relabelled as a holiday or closure merely to make coverage complete.

For every schedule boundary, specify whether the instant is included or excluded. The default contract convention for session windows is `[open, close)`, unless a market-specific schedule requires another explicitly declared rule.

### 4.4 Calendar validation

Calendar tests MUST include:
- exact session open/close boundary;
- weekday/weekend and holiday closure;
- early close and exceptional closure;
- DST forward gap and backward fold;
- historical timezone-rule change;
- bar schedule across session boundary;
- different feed calendars for the same display symbol;
- overlapping effective versions;
- missing/ambiguous timezone artifact;
- deterministic results under different host timezones and operating systems.

## 5. Instrument Specification Registry Artifact

### 5.1 Required content

An Instrument Specification artifact MUST identify:
- canonical `instrument_id`;
- immutable `specification_version`;
- exact positive canonical-decimal `tick_size`;
- effective interval;
- applicability scope including venue/feed where specifications differ;
- provenance/source and publication/recorded evidence.

The display symbol is descriptive only and MUST NOT be used as the canonical instrument key.

For RP-01, `tick_size` is the required field. Contract size, volume step, minimum lot, stops level, swap, margin and execution properties are deliberately outside this RP-01 specification baseline. They may be addressed by a separate execution-instrument contract if required later; do not enlarge this registry without a demonstrated consumer requirement.

### 5.2 Resolution and validation

For each candle revision, resolve the exact specification by:
1. canonical instrument identity;
2. source/venue applicability;
3. candle market-time within the effective interval;
4. exact immutable specification version referenced by the source payload.

The resolver MUST reject:
- missing historical specification;
- multiple applicable specifications;
- overlapping effective intervals without approved precedence;
- non-canonical or non-positive tick size;
- event snapshot/version/tick-size mismatch;
- substitution of today's terminal symbol settings for historical specifications.

Price alignment MUST use exact decimal or integer-tick arithmetic. Binary floating-point epsilon and implicit rounding are prohibited.

## 6. Policy Registry Artifact

### 6.1 Required content

A Policy artifact MUST identify:
- stable `policy_id`;
- immutable `policy_version`;
- closed `policy_family`;
- policy schema/language version;
- canonical policy body;
- applicable instrument/timeframe/domain scope;
- effective interval;
- authority/approval provenance;
- exact dependency references to other immutable policy artifacts, if any;
- canonical content hash.

A policy body is not just a descriptive title or human-readable note. It must be machine-resolvable into the exact parameters and semantics consumed by the relevant validator. If the body is not yet formalized, the policy cannot be treated as executable or independently reproducible.

### 6.2 Policy family separation

At minimum, these families remain distinct:
- `BREAK_REFERENCE_SELECTOR`;
- `PROTECTED_LEVEL_SELECTOR`;
- `CONTINUATION_SELECTOR`;
- `STRUCTURAL_TRANSITION`;
- `OBSERVABILITY_FLOOR`;
- `SOURCE_ADMISSION`;
- `FRESHNESS`;
- `AVAILABILITY_ASSUMPTION`;
- `CONSUMER_ELIGIBILITY`;
- `SOURCE_REVISION_SELECTION`;\n- `MODEL_QUALIFICATION` — a distinct policy family for versioned Model A/B/C1/C2 qualification criteria and evidence gates.

One artifact MUST NOT silently serve as multiple selector families. Cross-family reuse requires an explicit canonical decision, not matching parameter values.

This registry does not approve new selector thresholds, tie-breaks, fallback behavior, freshness TTLs, session filters, or strategy predicates. It only makes already-approved policy content immutable and resolvable.

### 6.3 Policy resolution

A `PolicyReference(policy_id, policy_version)` must resolve to exactly one artifact of the expected family and applicable scope. The consumer MUST verify the artifact content hash and effective interval before evaluation.

An unknown policy family, unsupported policy schema version, missing body, ambiguous scope, or hash mismatch returns a blocked resolution. The validator must not infer policy behavior from a code default or a similarly named policy.

## 7. Registry Index and Resolution API contract

The registry index is an immutable lookup structure over artifact keys and content hashes. It may be implemented as files in Git, a content-addressed directory, or a database-backed immutable object store; physical storage selection is deferred.

The logical resolver interface accepts:
- artifact family/type;
- exact artifact ID and version;
- required applicability scope;
- relevant market/evaluation time;
- expected content hash, when supplied by the containing registry index or manifest.

It returns one of:
- `RESOLVED`;
- `NOT_FOUND`;
- `AMBIGUOUS`;
- `OUT_OF_EFFECTIVE_RANGE`;
- `SCOPE_MISMATCH`;
- `HASH_MISMATCH`;
- `UNSUPPORTED_SCHEMA`;
- `UNSUPPORTED_HASH_RECIPE`;
- `IMMUTABLE_KEY_CONFLICT`.

No resolution state other than `RESOLVED` may be treated as a valid artifact. The resolver is read-only during validation and must not fetch a mutable live artifact and silently cache it as historical truth.

## 8. MetaTrader 5 adapter constraints

MetaTrader 5 is a future acquisition adapter, not the Calendar Registry or Instrument Specification Registry itself.

Official MQL5 documentation states:
- `CopyRates` returns the current bar when requested from position zero and may return `-1` while history is unavailable/not yet built; an EA/script may receive only the data ready by timeout while download continues.
- `TimeCurrent` is the last known trade-server time; `TimeGMT` is calculated using the local computer's clock/timezone settings.
- MQL5 chart/bar timestamps are broker-server-time values. They must not be blindly parsed as UTC timestamps.

Therefore an MT5 adapter MUST:
- preserve original broker-server wall-clock bar timestamps separately from normalized UTC timestamps;
- identify broker/server/feed and the exact historical server-time-to-UTC mapping used;
- pin the historical server timezone/DST schedule or another authoritative conversion source;
- never use the current PC offset as a substitute for historical broker offset;
- record CopyRates requested range, returned range/count, errors and synchronization/readiness state;
- distinguish current/forming bar from closed bars;
- repeat/reconcile retrieval until the requested range is demonstrably complete or mark it incomplete;
- not treat a partial positive count, zero count or `-1` as proof that the market had no bars;
- never fabricate provider receipt timestamps or provider revision IDs not exposed by the source.

If the historical broker timezone/DST mapping cannot be established, UTC normalization and calendar-contiguity claims for that data range are blocked. Raw server-time evidence may still be retained without mislabelling it as UTC.

## 9. Initial implementation and test gates

This contract is not yet a JSON Schema or runtime implementation. The following gates are required before it becomes an executable registry package:

1. Approve exact JSON artifact property names and closed object shapes.
2. Define registry artifact hash projection and publish known-answer vectors.
3. Define canonical scope matching and effective-interval overlap rules.
4. Define Calendar body grammar and DST ambiguity behavior.
5. Define Instrument Specification exact decimal/tick semantics.
6. Define Policy body schemas for each approved policy family without inventing missing semantics.
7. Implement read-only resolver and deterministic findings.
8. Add positive, negative, boundary, ambiguity, immutability-conflict, effective-time and cross-platform determinism tests.
9. Integrate the registry schemas/tests into local validation.
10. Execute on target Windows and capture the report.

Only after these gates should Phase 5A-2b Dataset Manifest reference the finalized registry artifact keys and hashes.

## 10. Open decisions retained

The following are intentionally NOT selected by this record:
- broker/venue-specific calendar and holiday publisher;
- canonical calendar for any particular symbol/feed;
- exact MT5 broker-server timezone/DST history;
- authoritative instrument-specification source for any broker;
- storage backend for registry artifacts;
- final JSON property names and machine-readable registry schemas;
- policy-body schema details where the underlying RP policy has not yet been fully formalized.

These require separate evidence and must not be filled with assumptions.

## 11. Research references

- IANA Time Zone Database overview: https://www.iana.org/time-zones
- IANA Time Zone Database release history: https://www.iana.org/time-zones/releases
- Python `zoneinfo` documentation, including system database and `tzdata` package resolution: https://docs.python.org/3/library/zoneinfo.html
- MQL5 `CopyRates` documentation: https://www.mql5.com/en/docs/series/copyrates
- MQL5 `TimeCurrent` documentation: https://www.mql5.com/en/docs/dateandtime/timecurrent
- MQL5 `TimeGMT` documentation: https://www.mql5.com/en/docs/dateandtime/timegmt

## 12. Initial disposition

- Common immutable registry-artifact envelope: CONTRACT BASELINE PROPOSED.
- Calendar Registry: STRUCTURE DEFINED / MARKET-SOURCE SELECTION OPEN.
- Instrument Specification Registry: STRUCTURE DEFINED / AUTHORITATIVE SOURCE OPEN.
- Policy Registry: STRUCTURE DEFINED / FAMILY BODY SCHEMAS PENDING.
- Existing Phase 4B/4D references: PRESERVED; no event-schema change in this subphase.
- Registry JSON Schema: NOT IMPLEMENTED.
- Registry resolver: NOT IMPLEMENTED.
- Dataset Manifest: NEXT SUBPHASE 5A-2b.
- Source Admission: PENDING 5A-2c.
- MT5 extraction adapter: FUTURE WORK PACKAGE / NOT IMPLEMENTED.
- `main`: UNCHANGED.
- Live trading authorization: NOT GRANTED.
