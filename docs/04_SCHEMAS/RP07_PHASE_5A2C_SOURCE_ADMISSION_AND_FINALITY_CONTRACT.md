# RP-07 Phase 5A-2c — Source Admission, Finality and Synchronization Contract

- Decision Record ID: \`QF-CISD-RP07-PHASE-5A2C-SOURCE-ADMISSION-001\`
- Version: 0.1.0
- Status: CONTRACT BASELINE PROPOSED / PROVIDER PROFILES DEFERRED / IMPLEMENTATION NOT STARTED
- Branch: \`assistant/direct-development\`
- Date: 2026-11-22
- Dependencies: RP-01 through RP-06; Phase 4B source/correction payloads; Phase 4D availability/replay contracts; Phase 5A-2a immutable registries; Phase 5A-2b Dataset Manifest and Coverage Contract

## 1. Purpose

This contract defines the evidence required before a raw source observation may be admitted as a canonical source candle revision for RP-01 and downstream structural validation.

It separates five facts that must never be conflated:

1. **Observation:** bytes/fields were obtained from a named source through a named adapter.
2. **Receipt/availability:** the acquisition path actually observed the data at a defensible knowledge time.
3. **Market-bar closure:** the represented market interval has ended under the exact calendar and timeframe.
4. **Source finality:** the source-specific evidence/rule supports treating the observation as the accepted revision for this admission decision; this does not mean a provider can never publish a later correction.
5. **History readiness/completeness:** the requested source history range is synchronized and sufficiently reconciled for the declared scope.

A candle's close boundary, an adapter's successful return, a positive number of returned bars, or a terminal synchronization flag cannot independently prove all five facts.

This is a source-neutral contract. Provider-specific evidence grammars, adapter capabilities and approval profiles are separate versioned artifacts/contracts. No broker, feed, terminal, vendor or source-finality convention is selected here.

## 2. Normative boundaries

- RP-01 availability bases remain exactly \`OBSERVED_RECEIPT\`, \`SIMULATED_BAR_CLOSE\`, and \`UNKNOWN\`.
- A market-time bar close is not a receipt timestamp and is not proof of provider finality.
- \`SIMULATED_BAR_CLOSE\` is a declared research assumption, never historical proof of observed receipt.
- \`UNKNOWN\` has no inferred availability time and fails closed for point-in-time eligibility.
- Source candle revisions and corrections remain immutable and append-only.
- The source revision identity is provider-issued or locally monotonic as allowed by RP-01; a local identity MUST NOT be presented as a provider revision ID.
- Source Admission does not select Swing, break-reference, protected-level or continuation candidates and does not change RP-02/RP-04/RP-05 selector semantics.
- Source Admission does not create a trade signal, strategy qualification, risk approval or execution authorization.
- Phase 4E generic semantic validation and Phase 4F event identity do not prove source finality or history completeness.
- Phase 5A-2b remains the authority for Dataset Manifest scope, expected slots and coverage completeness.
- Phase 5A-2a remains the authority for exact Calendar, Instrument Specification and Policy artifact resolution.

## 3. Architectural classification and record model

### 3.1 Separate observation, revision and admission decision

The architecture distinguishes:

- **Raw Acquisition Observation:** immutable record of what an adapter actually received or read, including exact raw-content hash and acquisition provenance.
- **Canonical Source Candle Revision:** immutable RP-01 source record representing a normalized candle revision with exact logical key, OHLC, source lineage, availability and registry references.
- **Source Admission Assessment:** append-only decision evaluating one observation/revision candidate against one exact Source Admission Policy and source capability profile at one cutoff.
- **Synchronization Assessment:** immutable evidence about readiness and reconciliation of a requested source-history scope.
- **Dataset Manifest:** immutable inventory and coverage statement that references the selected admitted revisions and synchronization evidence.

These are not interchangeable identifiers. An observation ID does not become a candle revision ID; a candle revision ID does not prove admission; an admission assessment does not prove whole-range completeness.

### 3.2 Event and artifact boundary

Raw observations, admission decisions and synchronization assessments are evidence records with immutable identity and point-in-time meaning. They MUST be represented in the append-only evidence/event layer when machine-readable schemas are introduced. They MUST NOT be modeled as mutable registry artifacts or added to an existing event payload by silently changing its meaning.

The eventual event design may introduce separately typed records such as \`SOURCE_OBSERVATION_RECORDED\`, \`SOURCE_ADMISSION_ASSESSED\`, and \`SOURCE_SYNCHRONIZATION_ASSESSED\`. These are proposed event-family names only; this contract does not claim that their JSON schemas, event IDs or DomainEventRecord union branches already exist.

A later schema subphase must define exact wrappers, typed IDs, closed payloads, envelope identity projections and compatibility tests. Until then, this contract is normative design only.

## 4. Raw Acquisition Observation

Each raw observation MUST preserve, to the extent genuinely exposed by the source/adapter:

- immutable observation ID;
- source/feed identity and source endpoint/venue/server context;
- adapter ID, adapter version and configuration/profile version;
- canonical instrument identity and provider symbol mapping;
- timeframe and exact bar logical key (including original source timestamp representation);
- raw source payload or immutable content-addressed raw payload reference;
- raw payload content hash and hash recipe;
- acquisition attempt ID and correlation to the requested range;
- acquisition start and completion times;
- observed-receipt time only when the acquisition path actually observed the receipt;
- clock provenance, timestamp precision and known clock uncertainty;
- provider publication/update time only if explicitly supplied by the provider;
- response status, transport/protocol status and source error codes;
- raw source finality/closed indicators exactly as supplied, without reinterpretation;
- raw history readiness/synchronization fields exactly as supplied;
- source revision identifier exactly as supplied, if any.

A filesystem modification time, process start time, script invocation time, log-write time, or later database insertion time MUST NOT be substituted for observed receipt.

If an adapter reads an existing history file without observing its original delivery, it records a file/history acquisition observation, not a fabricated historical provider receipt. The file's own timestamp is provenance only unless its semantics and authority are explicitly established.

Raw payloads MUST be retained or content-addressed so the normalization and admission result can be reproduced. Redaction may protect secrets, but must not silently remove fields material to source identity, finality, revision, availability or content integrity.

## 5. Market-bar closure versus source finality

### 5.1 Market-bar closure

A bar is market-time closed only when its interval is complete under the exact resolved Calendar artifact and timeframe schedule. Its open and close boundaries must be deterministically derivable from the calendar, including session breaks and DST behavior.

The source adapter must provide enough evidence to establish that the requested bar is not the currently forming bar. Where the source API exposes only a current/previous bar position, the adapter must capture the exact query and returned series context that supports its classification.

Market-bar closure is not equivalent to provider finality. A closed bar can later be corrected or revised.

### 5.2 Source finality classes

Every source capability profile and admission assessment must identify one of these finality evidence classes:

- \`PROVIDER_EXPLICIT_FINALITY\`: provider explicitly identifies the exact observation/revision as final/closed under a documented, versioned provider contract.
- \`APPROVED_ADAPTER_RULE\`: no explicit provider finality field exists, but a separately reviewed, versioned adapter rule establishes market-bar closure and defines the limits of the source's finality claim.
- \`UNPROVEN\`: available evidence does not establish finality/closure for the required use.
- \`CONFLICTED\`: source indicators or observations disagree in a way that cannot be deterministically resolved under the approved profile.

The first two classes are not claims that the provider will never issue a correction. They only establish admissibility for the declared policy/cutoff. Later corrections remain append-only and follow RP-01/RP-06.

No generic elapsed-time delay, arbitrary number of seconds/minutes, repeated identical response, unchanged OHLC snapshot, or absence of a new tick may be treated as finality unless an exact source-specific approved policy explicitly defines and justifies that rule. This contract approves no such numeric grace period.

### 5.3 Finality decision outcomes

- \`FINALITY_ESTABLISHED\`: the exact versioned source profile and policy support the declared finality class for this observation.
- \`FINALITY_NOT_ESTABLISHED\`: the evidence shows the bar is forming or not yet final under the source contract.
- \`FINALITY_UNKNOWN\`: required source evidence/profile is absent or unavailable.
- \`FINALITY_CONFLICTED\`: contradictory source observations or indicators prevent a unique conclusion.

Only \`FINALITY_ESTABLISHED\` may proceed to admission for RP-01 confirmed-event use. The other outcomes remain recorded evidence and cannot be silently promoted.

## 6. Availability and receipt provenance

### 6.1 OBSERVED_RECEIPT

An \`OBSERVED_RECEIPT\` claim requires:

- a real acquisition/receive event captured by the adapter;
- exact observation ID and content hash;
- receipt timestamp from the acquisition path's clock;
- clock identity/source, precision and known uncertainty;
- an immutable link between the receive observation and the resulting normalized source revision;
- no later substitution of file time, bar close, provider publication time or manifest persistence time.

Where the adapter cannot establish clock quality or exact receipt ordering, it must retain the uncertainty and apply the approved availability policy. It must not manufacture precision.

A local process receiving a historical bar today proves that the local process observed that historical bar today; it does not prove that the provider first published it at the historical bar close.

### 6.2 SIMULATED_BAR_CLOSE

This basis is permitted only where an exact immutable \`AVAILABILITY_ASSUMPTION\` Policy artifact declares the research assumption, scope and semantics. The admission record must preserve that basis and policy reference.

It cannot be relabeled as \`OBSERVED_RECEIPT\`, even if the bar is market-time closed and the source is synchronized.

### 6.3 UNKNOWN

When availability is unknown:
- no \`availability_time\` may be inferred or populated;
- the observation may be retained for non-point-in-time inventory/research;
- it cannot satisfy an RP-06 point-in-time eligibility requirement;
- it cannot be used to claim as-known availability before the evaluation cutoff.

Unknown availability is not equivalent to unavailable data and not equivalent to a negative market event.

## 7. Source revision identity and conflict handling

The admission assessment must resolve the exact source revision identity under the immutable Source Revision Selection Policy and source capability profile.

- Preserve a provider-issued revision ID exactly when one exists and its semantics are documented.
- Otherwise assign a source-scoped, monotonically increasing local observation/revision identity using an explicitly versioned allocator.
- The local identity must be unique within its declared scope and append-only; it does not assert provider ordering or provider authorship.
- Never derive revision order from file enumeration, database insertion order, lexical IDs, machine clock alone or network arrival order unless the approved source policy explicitly defines the relevant ordering semantics.
- Duplicate observation delivery with identical source identity and content is idempotent.
- Same purported immutable identity with different content/hash is an immutable-key conflict and must be quarantined.
- Multiple competing revisions for one logical candle key remain discoverable in the revision index. Source Revision Selection Policy must resolve them deterministically or the slot remains ambiguous.
- A changed OHLC payload is not overwritten into an existing revision. It creates a new source revision/correction fact with provenance and exact dependency relationships.

Source Admission MUST NOT invent a provider trust ranking or select a "best" provider where multiple feeds disagree. Feed arbitration is a separate policy decision and remains open.

## 8. Synchronization and requested-range reconciliation

### 8.1 Synchronization evidence scope

Each synchronization assessment is bound to an exact tuple:

- source/feed and adapter profile;
- canonical instrument and provider symbol mapping;
- one timeframe;
- requested market-time interval and boundary convention;
- acquisition attempt(s) and exact start/completion times;
- exact Calendar artifact used for expected-slot generation;
- exact source revision/index snapshot observed;
- synchronization/readiness result and unresolved findings.

Evidence for a different symbol, timeframe, source, server, interval or calendar cannot satisfy this scope.

### 8.2 Readiness outcomes

The adapter must report one of:

- \`READY_FOR_SCOPE\`: source-specific evidence supports that the requested history scope is synchronized and reconciled to the stated snapshot/cutoff.
- \`PARTIAL\`: some requested data is available but the exact requested scope is not fully reconciled.
- \`NOT_READY\`: source explicitly indicates history is not ready, unavailable or still being built/downloaded.
- \`UNKNOWN\`: the adapter cannot establish readiness.
- \`CONFLICTED\`: multiple observations/status indicators contradict one another or the source history changes during the captured acquisition in an unresolved way.

\`READY_FOR_SCOPE\` is not, by itself, Dataset Scope Complete. The Dataset Manifest still needs every expected slot accounted for and all selected revisions admitted.

### 8.3 Range reconciliation

The acquisition adapter must preserve:
- requested start/end and interval semantics;
- actual returned first/last bar keys;
- expected/returned counts where those counts are meaningful;
- missing ranges and unresolved slots;
- server/terminal history boundaries where exposed;
- source errors, partial-return indications and retry/reconciliation history;
- exact content/index hash for the resulting snapshot.

A positive returned count does not prove the requested range was returned. A zero count does not prove a scheduled closure. A successful connection or reconnection does not prove history synchronization. A source readiness flag is a point-in-time source fact, not a substitute for the independently generated expected-slot ledger.

## 9. Admission assessment

Each assessment is immutable and bound to:

- exact raw observation reference(s) and hashes;
- exact candidate canonical source revision identity and content hash;
- exact logical candle key, source/feed, instrument, timeframe and source lineage;
- exact Calendar and Instrument Specification artifact references/hashes;
- exact Source Admission Policy ID/version/hash;
- exact source capability profile ID/version/hash;
- availability basis and evidence, or explicit absence for UNKNOWN;
- market-bar closure and source-finality outcome;
- synchronization assessment reference and scope;
- evaluation cutoff and assessment time;
- machine-readable reason codes and deterministic validator version.

### 9.1 Admission outcomes

The Source Admission decision is one of:

- \`ADMITTED\`: every required source identity, content, calendar/specification, closure/finality, availability and policy condition for this declared use is satisfied.
- \`REJECTED\`: available evidence contradicts a required condition (for example malformed OHLC, invalid tick alignment, a forming bar or a known policy violation).
- \`PENDING\`: a required fact is not yet available and may be resolved by a later observation/reconciliation; this is not a pass.
- \`QUARANTINED\`: an identity/content conflict, source contradiction or integrity issue requires isolation and cannot be resolved by normal selection.

These are Source Admission outcomes only. They do not extend the global \`LifecycleState\`, \`FreshnessState\`, \`EligibilityDecision\` or \`StructuralDirection\` enums.

### 9.2 Conditions for ADMITTED

An assessment may be \`ADMITTED\` only if:

1. observation identity, raw payload and source/feed lineage resolve uniquely;
2. canonical instrument, timeframe and logical bar key resolve;
3. exact Calendar and historical Instrument Specification artifacts resolve and are effective for the bar;
4. OHLC is finite, valid and exactly aligned to the historical tick size using decimal/integer-tick arithmetic;
5. market-bar closure is established;
6. source-finality class is permitted by the exact Source Admission Policy and source capability profile;
7. availability basis is valid for the declared consumer and cutoff;
8. source revision identity and immutable content hash are consistent;
9. no unresolved duplicate identity, conflicting revision or source contradiction affects the candidate;
10. any required synchronization/readiness condition for the requested use is met;
11. all required evidence was available by the evaluation cutoff under RP-06;
12. the admission policy and all referenced artifacts are supported and hash-verified.

A candle may be admitted for a limited inventory purpose while not being eligible for a particular point-in-time structural evaluation. The consumer's exact scope and cutoff remain explicit; admission is not a universal trading qualification.

### 9.3 No retroactive promotion

A later observation, provider correction, newly available calendar, improved clock evidence or policy change creates a new admission assessment. It cannot rewrite an earlier PENDING/REJECTED/QUARANTINED result or backdate availability.

A later successful synchronization may support a new manifest/evaluation. It does not change the earlier snapshot.

## 10. MetaTrader 5 adapter profile constraints

MetaTrader 5 is a possible future adapter, not a normative source of universal market truth. No MT5 extraction code is authorized or implemented by this contract.

The official MQL5 reference documents that:
- \`CopyRates\` position zero denotes the current bar; it returns the number copied or \`-1\`, and an EA/script can receive only data ready by timeout while history download/build continues;
- \`MqlRates.time\` is the period start time and its OHLC/volume/spread fields do not include a provider-issued finality or revision field;
- \`SeriesInfoInteger\` exposes \`SERIES_SYNCHRONIZED\` as a current symbol/period history-state flag, along with first/last/count metadata;
- \`TimeCurrent\` is the last known trade-server quote time, while \`TimeGMT\` is calculated using the local computer's time and DST settings; \`TimeTradeServer\` is calculated in the terminal and depends on computer time settings.

Therefore a future MT5 adapter MUST:

1. preserve raw broker-server bar-open wall time separately from normalized UTC;
2. identify broker, server, account/feed context and symbol mapping without storing credentials;
3. pin the historical broker-server timezone/DST mapping; never use current PC UTC offset to normalize historical bars;
4. use the exact requested CopyRates range and preserve requested/returned counts, first/last bar keys, return code and GetLastError where relevant;
5. treat position zero as the current/forming bar and exclude it from closed-bar evidence;
6. capture \`SERIES_SYNCHRONIZED\`, \`SERIES_FIRSTDATE\`, \`SERIES_LASTBAR_DATE\`, \`SERIES_BARS_COUNT\` and relevant server/terminal history boundaries as observations, not as standalone proof of complete history;
7. repeat/reconcile partial retrieval without changing the identity of already captured observations;
8. distinguish source history readiness from market-bar closure and provider finality;
9. never fabricate provider receipt time, provider revision ID, authoritative holiday schedule or finality flag;
10. retain raw server-time data without claiming UTC/calendar continuity if historical mapping is unresolved.

A non-current CopyRates bar may support an approved adapter rule for market-bar closure, but it does not prove that the provider will never revise that bar. Any stronger finality claim requires explicit source-specific evidence and approval.

## 11. Deterministic findings

The specialist should emit stable findings, including:

- \`SOURCE_OBSERVATION_ID_CONFLICT\`
- \`SOURCE_RAW_HASH_MISMATCH\`
- \`SOURCE_FEED_ID_UNRESOLVED\`
- \`SOURCE_INSTRUMENT_MAPPING_UNRESOLVED\`
- \`SOURCE_REVISION_IDENTITY_UNRESOLVED\`
- \`SOURCE_REVISION_IMMUTABLE_KEY_CONFLICT\`
- \`SOURCE_FINALITY_UNPROVEN\`
- \`SOURCE_FINALITY_CONFLICTED\`
- \`MARKET_BAR_NOT_CLOSED\`
- \`MARKET_BAR_CLOSURE_UNRESOLVED\`
- \`SOURCE_RECEIPT_PROVENANCE_MISSING\`
- \`SOURCE_CLOCK_QUALITY_UNKNOWN\`
- \`UNKNOWN_AVAILABILITY_USED\`
- \`SIMULATED_AVAILABILITY_POLICY_MISSING\`
- \`SOURCE_SYNCHRONIZATION_NOT_READY\`
- \`SOURCE_SYNCHRONIZATION_SCOPE_MISMATCH\`
- \`SOURCE_HISTORY_PARTIAL\`
- \`SOURCE_HISTORY_RANGE_MISMATCH\`
- \`SOURCE_REVISION_SELECTION_AMBIGUOUS\`
- \`SOURCE_CALENDAR_UNRESOLVED\`
- \`SOURCE_INSTRUMENT_SPECIFICATION_UNRESOLVED\`
- \`SOURCE_ADMISSION_POLICY_UNRESOLVED\`
- \`SOURCE_CAPABILITY_PROFILE_UNRESOLVED\`
- \`SOURCE_EVIDENCE_AFTER_CUTOFF\`

Finding ordering must be deterministic by contract-defined family priority, exact scope key and stable code; it must not depend on event arrival order or host enumeration.

## 12. Required tests before implementation

- Raw observation duplicate delivery with identical hash is idempotent.
- Same observation ID with different payload/hash is quarantined.
- Provider revision ID preserved without reinterpretation.
- Local monotonic revision identity is unique and never represented as provider-issued.
- Market bar close boundary versus current/forming bar.
- Provider explicit finality accepted only under exact capability profile.
- Approved adapter rule accepted only for its declared source/scope/version.
- No generic elapsed-time grace period silently establishes finality.
- Contradictory finality flags yield CONFLICTED.
- Closed bar later corrected creates a new revision/admission assessment.
- OBSERVED_RECEIPT without genuine acquisition evidence rejected for point-in-time use.
- File modification time cannot stand in for provider receipt.
- SIMULATED_BAR_CLOSE requires exact policy and remains an assumption.
- UNKNOWN has no availability time and fails point-in-time eligibility.
- Partial positive CopyRates result cannot establish READY_FOR_SCOPE.
- \`SERIES_SYNCHRONIZED=true\` alone cannot establish Dataset Scope Complete.
- Requested/returned range mismatch and incomplete history block readiness.
- Broker-server wall time cannot be normalized using current PC offset.
- Historical tick-size/calendar version mismatch blocks admission.
- Later reconciliation does not mutate earlier manifest or admission.
- Same inputs/cutoff/profile/policy produce byte-identical results.

## 13. Implementation sequence and gates

1. Freeze this source-neutral evidence vocabulary and admission boundary.
2. Define immutable Source Capability Profile grammar and approval provenance.
3. Define raw acquisition observation, admission assessment and synchronization assessment schemas/event wrappers with typed IDs.
4. Define the Source Admission Policy body schema against the already-decided RP-01 requirements; do not add thresholds.
5. Define exact source observation/admission/synchronization identity projections and known-answer vectors, separate from Phase 4F and registry hashes.
6. Implement source-neutral semantic validation and deterministic findings.
7. Add provider/adapter-specific profiles only when source documentation and actual acquisition evidence are available.
8. Integrate admission and synchronization references into Dataset Manifest/Validation Context resolution without changing Phase 4B semantics.
9. Add positive, negative, boundary, conflict, partial-history, late-arrival and correction tests.
10. Run the complete local validation suite on Windows before marking any implementation gate passed.

## 14. Explicit exclusions and deferred decisions

This contract does NOT:
- select a broker, feed, vendor, venue or provider;
- approve a specific source capability profile;
- claim MT5 exposes provider finality or provider revision IDs;
- set a numeric wait/grace period for candle finality;
- define a universal broker-server timezone or holiday calendar;
- add a generic \`is_closed\` property to the existing Phase 4B source payload;
- modify Phase 4B/4D event schemas in this subphase;
- define source arbitration across competing providers;
- implement MT5 extraction, Python acquisition or a storage backend;
- implement RP-01 through RP-06 specialist validators;
- grant strategy qualification, risk approval, live execution or AutoTrading permission.

## 15. Initial disposition

- Observation / revision / admission / synchronization separation: DEFINED.
- Market-bar closure versus provider finality: DEFINED.
- Availability and receipt provenance: DEFINED.
- Source revision identity/conflict boundary: DEFINED.
- Synchronization scope and readiness outcomes: DEFINED.
- Admission outcomes and ADMITTED prerequisites: DEFINED.
- MT5 adapter constraints: DOCUMENTED / NOT IMPLEMENTED.
- Source Capability Profile schema: NOT IMPLEMENTED.
- Source Admission / Synchronization event schemas: NOT IMPLEMENTED.
- Source Admission validator: NOT IMPLEMENTED.
- Dataset Manifest integration: PENDING 5A-2d.
- Validation Context Resolver: NEXT SUBPHASE 5A-2d.
- \`main\`: UNCHANGED.
- Live trading authorization: NOT GRANTED.

## 16. Official technical references

- MQL5 \`CopyRates\`: https://www.mql5.com/en/docs/series/copyrates
- MQL5 \`MqlRates\`: https://www.mql5.com/en/docs/constants/structures/mqlrates
- MQL5 \`SeriesInfoInteger\`: https://www.mql5.com/en/docs/series/SeriesInfoInteger
- MQL5 history database properties: https://www.mql5.com/en/docs/constants/tradingconstants/enum_series_info_integer
- MQL5 \`TimeCurrent\`: https://www.mql5.com/en/docs/dateandtime/timecurrent
- MQL5 \`TimeGMT\`: https://www.mql5.com/en/docs/dateandtime/timegmt
- MQL5 \`TimeTradeServer\`: https://www.mql5.com/en/docs/dateandtime/timetradeserver
