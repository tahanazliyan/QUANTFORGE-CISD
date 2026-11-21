# QUANTFORGE-CISD — RP-07 Phase 5A Invariant Traceability Matrix

- Document ID: `QF-CISD-RP07-PHASE-5A-TRACEABILITY-001`
- Version: 0.1.0
- Status: INITIAL FIELD-LEVEL AUDIT / GAP DISPOSITION IN PROGRESS / NOT VERIFIED
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Schema baseline: `CISD_EVENT_CONTRACTS.schema.json` SHA `8506c10bff9b1de96a7f27cd31a3a520372113ee`
- Scope: RP-01 through RP-06 canonical invariants mapped to actual RP-07 schema fields and validation evidence.

## 1. Purpose and governing rules

This matrix is the Phase 5A audit artifact. It distinguishes a decided semantic rule from the ability of the current persisted event set to prove that rule. Schema presence is not semantic proof. A `PRESENT_STRUCTURAL` classification means the schema carries the principal evidence shape; it does not mean the invariant has been implemented or verified.

Canonical authority is the latest RP decision record and normative contract, not historical proposals or legacy reference-model code. The current schema baseline has 103 definitions, 10 root alternatives (9 legacy records plus `DomainEventRecord`), and 16 typed domain-event branches. The domain event wrapper is `/$defs/DomainEventRecord/oneOf`; every typed domain event has `/envelope` and `/payload`.

### Evidence classifications

- `PRESENT_STRUCTURAL`: principal evidence fields are explicitly represented; semantic recomputation is still required.
- `PARTIAL`: some evidence exists, but a cross-record index, immutable external artifact, complete candidate universe or temporal proof is also required.
- `EVIDENCE_GAP`: a required proof input is not explicitly represented in the current event contract; resolve whether an authoritative external immutable record can supply it before changing schema.
- `FIELD_MAPPING_PENDING`: exact mapping not yet reconciled.
- `TEST_DESIGN_PENDING`: invariant is mapped but adversarial test family is not yet specified.
- `VERIFIED`: reserved for completed implementation and actual target-environment execution; no row in this initial audit is VERIFIED.
- `BLOCKED`: canonical authority or required prerequisite is unresolved.

## 2. Canonical authority sources

| Domain | Canonical authority |
|---|---|
| RP-01 | `SOURCE_EVIDENCE_FOUNDATION_DECISIONS.md` v1.0.0; `SWING_CONFIRMATION_CONTRACT.md` v0.3.0 |
| RP-02 | `RP02_BREAK_REFERENCE_DECISIONS.md` v1.0.0; `STRUCTURAL_BREAK_EVENT_CONTRACT.md` |
| RP-03 | `RP03_DIRECTIONAL_AUTHORITY_DECISIONS.md` v1.0.0; `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` |
| RP-04 | `RP04_PROTECTED_STRUCTURE_INITIALIZATION_DECISIONS.md` v1.0.0; `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` |
| RP-05 | `RP05_CONTINUATION_BOS_MSS_CONSUMPTION_DECISIONS.md` v1.0.0; `STRUCTURAL_TRANSITION_STATE_MACHINE_CONTRACT.md` |
| RP-06 | `RP06_LIFECYCLE_FRESHNESS_CORRECTION_REPLAY_DECISIONS.md` v1.0.0; Phase 4D and 4E contracts |
| RP-07 schema | `CISD_EVENT_CONTRACTS.schema.json`; `CISD_EVENT_INVARIANTS.md`; Phase 4B/4D/4E contracts |

## 3. Invariant-level traceability

Columns: stable invariant ID; authority; actual event type; actual schema definition; exact payload/envelope JSON Pointer; evidence sufficiency; accountable specialist; required test families / disposition.

| Invariant ID | Canonical rule | Event type | Schema definition | JSON Pointer(s) | Evidence status | Owner | Required verification |
|---|---|---|---|---|---|---|---|
| `RP01-SRC-001` | RP-01 D1 / Source Evidence | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload/instrument/instrument_id; /payload/timeframe; /payload/source_feed_id; /envelope/source_lineage_id` | `PARTIAL` | RP-01 Source & Swing | Instrument/feed/timeframe identity exists; uniqueness and canonical logical-key composition require semantic registry. |
| `RP01-SRC-002` | RP-01 D1 / Source Evidence | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload/source_revision_identity; /payload/candle_revision_id; /payload/content_hash` | `PARTIAL` | RP-01 Source & Swing | Provider revision or local monotonic revision is represented; monotonicity and same-logical-key revision ordering require cross-record checks. |
| `RP01-SRC-003` | RP-01 D2 / Source Evidence | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload/ohlc/{open,high,low,close}; /payload/instrument_specification_snapshot/tick_size` | `PRESENT_STRUCTURAL` | RP-01 Source & Swing | Canonical positive decimal and historical tick size are serialized; OHLC envelope and exact tick alignment must be recomputed. |
| `RP01-SRC-004` | RP-01 D2 / Source Evidence | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload/instrument_specification_snapshot/specification_version` | `PARTIAL` | RP-01 Source & Swing | Version label exists, but immutable specification content/effective interval is not embedded or resolved by an explicit specification record in this payload. |
| `RP01-SRC-005` | RP-01 D3 / Source Evidence | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload/bar_open_time; /payload/bar_close_time; /payload/calendar_reference/{calendar_id,calendar_version}` | `PARTIAL` | RP-01 Source & Swing | Versioned calendar reference and bar boundaries exist; calendar artifact resolution and actual boundary validation are external semantic prerequisites. |
| `RP01-SRC-006` | RP-01 D3 / Source Evidence | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload/bar_open_time; /payload/bar_close_time; /payload/timeframe; /envelope/source_lineage_id` | `PARTIAL` | RP-01 Source & Swing | Per-bar identity/time data exists; canonical bar sequence and proof of contiguous seven-bar windows require ordered source-set reconstruction. |
| `RP01-SRC-007` | RP-01 D3 / Source Evidence | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload (no explicit synthetic/repaired provenance discriminator)` | `EVIDENCE_GAP` | RP-01 Source & Swing | Schema does not explicitly classify synthetic/interpolated/repaired origin or admission status; determine whether source trust registry supplies this. |
| `RP01-SRC-008` | RP-01 D4 / Swing Confirmation | `SWING_CONFIRMATION` | `SwingConfirmationPayload` | `/payload/source_window_candle_revision_ids; /payload/pivot_window_index; /payload/left_confirmation_count; /payload/right_confirmation_count` | `PRESENT_STRUCTURAL` | RP-01 Source & Swing | Exactly seven unique IDs, index 3 and 3+3 counts are structurally encoded; temporal order and actual membership are semantic. |
| `RP01-SRC-009` | RP-01 D4 / Swing Confirmation | `SWING_CONFIRMATION` | `SwingConfirmationPayload` | `/payload/pivot_candle_revision_id; /payload/pivot_price; /payload/pivot_time; /payload/swing_type` | `PARTIAL` | RP-01 Source & Swing | Pivot identity and declared value exist; equality to source candle High/Low and strict unique-extreme recomputation need source revisions. |
| `RP01-SRC-010` | RP-01 D4 / Swing Confirmation | `SWING_CONFIRMATION` | `SwingConfirmationPayload` | `/payload/swing_type; /payload/source_window_candle_revision_ids` | `PRESENT_STRUCTURAL` | RP-01 Source & Swing | High/Low are separate typed Swing records; validator must evaluate predicates independently and allow two records for one outside candle. |
| `RP01-SRC-011` | RP-01 D4 / Swing Confirmation | `SWING_CONFIRMATION` | `SwingConfirmationPayload` | `/payload/confirmation_candle_revision_id; /payload/confirmation_time; /envelope/availability_time; /envelope/availability_basis` | `PARTIAL` | RP-01 Source & Swing | Confirmation and event availability fields exist; require rightmost candle close, all dependency availability and evaluation completion ordering. |
| `RP01-SRC-012` | RP-01 D5 / Source Corrections | `SOURCE_CORRECTION` | `SourceCorrectionPayload` | `/payload/{original_revision_id,corrected_revision_id,original_content_hash,corrected_content_hash,correction_source_received_time,correction_provenance}` | `PRESENT_STRUCTURAL` | RP-01 Source & Swing | Append-only correction linkage is represented; same logical key, hash inequality, trust and actual dependency impact are semantic. |
| `RP01-SRC-013` | RP-01 D5 / Source Corrections | `SOURCE_CORRECTION` | `SourceCorrectionPayload` | `/payload/{original_revision_id,corrected_revision_id}; dependency events` | `PARTIAL` | RP-01 Source & Swing | Correction endpoints exist; exact downstream Swing invalidation requires explicit dependency closure and ordered invalidation records. |
| `RP01-SRC-014` | RP-01 / MT5 Source Admission | `SOURCE_CANDLE_REVISION` | `SourceCandleRevisionPayload` | `/payload (no MT5 CopyRates response/status fields)` | `EVIDENCE_GAP` | RP-01 Source & Swing | Partial/-1/not-ready/unsynchronized acquisition state is not represented by this accepted-revision payload; ingestion adapter must quarantine unavailable reads. |
| `RP02-BRK-001` | RP-02 D1 / Break Reference | `STRUCTURAL_BREAK` | `StructuralBreakPayload` | `/payload/selection_policy_ref; /payload/break_predicate_policy_ref` | `PRESENT_STRUCTURAL` | RP-02 Break Reference | Policy refs exist and are distinct fields; policy registry must prove they resolve to the correct selector domains and immutable versions. |
| `RP02-BRK-002` | RP-02 D2 / Candidate Eligibility | `STRUCTURAL_BREAK` | `StructuralBreakPayload` | `/payload/{source_swing_id,source_level_id,source_level_type,source_level_price}; /envelope/{source_lineage_id,dataset_lineage_id}` | `PARTIAL` | RP-02 Break Reference | Exact selected source Swing/level and lineage are represented; RP-01 integrity, confirmation, cutoff availability and same stream need cross-record recomputation. |
| `RP02-BRK-003` | RP-02 D3 / Newest Candidate | `STRUCTURAL_BREAK` | `StructuralBreakPayload` | `/payload/selection_policy_ref; source Swing records in dataset` | `EVIDENCE_GAP` | RP-02 Break Reference | Selected candidate and policy are recorded, but candidate-set/query boundary and complete eligible candidate population are not serialized in the break payload. |
| `RP02-BRK-004` | RP-02 D3 / Ambiguity | `STRUCTURAL_BREAK` | `StructuralBreakPayload` | `/payload/source_swing_id; source Swing records` | `PARTIAL` | RP-02 Break Reference | Selected identity exists; maximal-pivot-time competing identities must be found from a complete source index; no arrival/ID tie-break. |
| `RP02-BRK-005` | RP-02 D4 / Consume After Select | `CONSUMPTION_RECORDED` | `ConsumptionRecordedPayload` | `/payload/{consumed_object_type,consumed_object_id,purpose,consuming_event_id,policy_ref}` | `PRESENT_STRUCTURAL` | RP-02 Break Reference | Purpose-scoped consumption is represented; event ordering and select-then-consume/no-fallback semantics require selector replay. |
| `RP02-BRK-006` | RP-02 D5 / Strict Break | `STRUCTURAL_BREAK` | `StructuralBreakPayload` | `/payload/{break_candle_revision_id,break_close_price,source_level_price,comparison_operator,evaluation_cutoff}` | `PARTIAL` | RP-02 Break Reference | Strict operator and compared values are explicit; closed candle source OHLC equality and cutoff eligibility require source revision resolution. |
| `RP02-BRK-007` | RP-02 D6 / Evidence Only | `STRUCTURAL_BREAK` | `StructuralBreakPayload` | `/payload/*; no transition authority field` | `PRESENT_STRUCTURAL` | RP-02 Break Reference | Raw break is a separate event family; semantic validator must reject implicit promotion to direction, BOS, MSS or trading permission. |
| `RP03-DIR-001` | RP-03 D1-D2 / Single Authority | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{instrument,timeframe,structural_direction,transition_policy_ref,source_break_event_ids}` | `PARTIAL` | RP-03 Directional Authority | Snapshot and policy references exist; uniqueness of controlling snapshot per stream/cutoff and full deterministic transition history require sequence validation. |
| `RP03-DIR-002` | RP-03 D2 / Direction Enum | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/structural_direction` | `PRESENT_STRUCTURAL` | RP-03 Directional Authority | Enum is explicitly UNKNOWN/NEUTRAL/BULLISH/BEARISH/CONFLICTED. |
| `RP03-DIR-003` | RP-03 D3 / Raw Break Not Authority | `STRUCTURAL_BREAK; STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralBreakPayload; StructuralTransitionSnapshotPayload` | `/payload/source_break_event_ids; /payload/controlling_break_event_id` | `PARTIAL` | RP-03 Directional Authority | Links exist; validator must prove only accepted transition policy can change direction and reject direct raw-break state mutation. |
| `RP03-DIR-004` | RP-03 D4 / Protected Reversal | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{active_protected_level_id,protection_epoch_id,controlling_break_event_id,transition_kind}` | `PARTIAL` | RP-03 Directional Authority | Required directional snapshot anchors exist; exact active protection breach and RP-04 completeness need independent recomputation. |
| `RP03-DIR-005` | RP-03 D5 / Same-Bar Conflict | `STRUCTURAL_BREAK; STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralBreakPayload; StructuralTransitionSnapshotPayload` | `/payload/{break_candle_revision_id,break_candle_close_time}; /payload/structural_direction` | `PARTIAL` | RP-03 Directional Authority | Break candle identity/time and CONFLICTED state exist; detecting opposing valid breaks on same OHLC candle requires full per-stream break set. |
| `RP03-DIR-006` | RP-03 D6 / H1-H4 Independence | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{instrument,timeframe,transition_snapshot_id}` | `PARTIAL` | RP-03 Directional Authority | Timeframe-scoped snapshots exist; H1/H4 independence and consumer-specific mandatory H1 gate need qualification-level cross-record evidence. |
| `RP03-DIR-007` | RP-03 D7 / Market Order | `STRUCTURAL_BREAK; STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralBreakPayload; StructuralTransitionSnapshotPayload` | `/payload/{break_candle_revision_id,break_candle_close_time,evaluation_cutoff}` | `PARTIAL` | RP-03 Directional Authority | Market times and source candle IDs exist; canonical sequence/calendar resolution must govern ordering, never arrival or event-ID order. |
| `RP04-PROT-001` | RP-04 D1-D2 / Independent Selector | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/transition_policy_ref; /payload/active_protected_level_id` | `PARTIAL` | RP-04 Protected Structure | Transition policy and selected protection identity exist; dedicated RP-04 selector policy and candidate population must be independently resolved. |
| `RP04-PROT-002` | RP-04 D1 / Strict Anchor Interval | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{controlling_break_event_id,active_protected_level_id}; linked Swing and break records` | `PARTIAL` | RP-04 Protected Structure | Endpoint references exist; strict pivot-after-source and pivot-before-break-open interval requires source Swing and break candle resolution. |
| `RP04-PROT-003` | RP-04 D2 / Newest + Ambiguity | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{active_protected_level_id,transition_policy_ref}; candidate Swing set` | `EVIDENCE_GAP` | RP-04 Protected Structure | No explicit candidate-set/query snapshot is carried; completeness and maximal-time ambiguity depend on an independently reproducible source universe. |
| `RP04-PROT-004` | RP-04 D3-D5 / Protection Complete | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{structural_direction,active_protected_level_id,protection_epoch_id}` | `PRESENT_STRUCTURAL` | RP-04 Protected Structure | Schema requires active protection for directional snapshots and prohibits it for UNKNOWN/NEUTRAL/CONFLICTED; exact cardinality and identity validity remain semantic. |
| `RP04-PROT-005` | RP-04 D5 / Missing Anchor -> UNKNOWN | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{structural_direction,reason_codes,transition_kind}` | `PARTIAL` | RP-04 Protected Structure | UNKNOWN and reason codes are available; explicit pending evaluation record/status is not a dedicated event family. |
| `RP04-PROT-006` | RP-04 D6 / Neutral Observability 2+2 | `STRUCTURAL_TRANSITION_SNAPSHOT` | `StructuralTransitionSnapshotPayload` | `/payload/{structural_direction,reason_codes}; source Swing set` | `EVIDENCE_GAP` | RP-04 Protected Structure | No explicit evidence list/cardinality proof for the 2 SwingHigh + 2 SwingLow observability floor; must reconstruct from eligible source set. |
| `RP05-CONT-001` | RP-05 D1 / Continuation Selector | `BOS_ROLE` | `BOSRolePayload` | `/payload/{continuation_swing_id,continuation_policy_ref,pre_transition_snapshot_id,evaluation_cutoff}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Selected Swing and policy exist; complete eligible candidate set, strict HH/LL extension and newest/ambiguity proof require replay. |
| `RP05-CONT-002` | RP-05 D1 / No Fallback | `CONSUMPTION_RECORDED` | `ConsumptionRecordedPayload` | `/payload/{consumed_object_id,purpose,directional_state_epoch_id}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Epoch-scoped consumption exists; proving consumed newest candidate does not fall back requires full selector candidate set and ordering. |
| `RP05-CONT-003` | RP-05 D2 / BOS Strict Break | `BOS_ROLE` | `BOSRolePayload` | `/payload/{source_structural_break_event_id,continuation_swing_id,break_candle_revision_id,accepted_transition_snapshot_id}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Exact role links exist; strict close-through and same-direction transition must be recomputed from source candle and snapshots. |
| `RP05-CONT-004` | RP-05 D3 / Protection Strengthening | `BOS_ROLE` | `BOSRolePayload` | `/payload/{protection_update_outcome,previous_protected_level_id,new_protected_level_id}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Outcome and old/new identities exist; eligible opposite Swing set, strict interval and strengthening comparison must be recomputed. |
| `RP05-CONT-005` | RP-05 D4 / MSS Candidate | `MSS_CANDIDATE` | `MSSCandidatePayload` | `/payload/{protected_level_id,protected_swing_id,protection_epoch_id,break_candle_revision_id}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Exact active protected identity and break candle are linked; strict closed-bar breach must be recomputed. |
| `RP05-CONT-006` | RP-05 D4 / MSS Acceptance | `MSS_ROLE_ACCEPTED` | `MSSRoleAcceptedPayload` | `/payload/{mss_candidate_id,pre_transition_snapshot_id,accepted_transition_snapshot_id,protection_epoch_id}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Candidate and accepted snapshot links exist; RP-04 opposite protection completeness and transition acceptance need specialist validation. |
| `RP05-CONT-007` | RP-05 D5 / Displacement Independent | `MSS_CANDIDATE; MSS_ROLE_ACCEPTED` | `MSSCandidatePayload; MSSRoleAcceptedPayload` | `No displacement field in MSS payloads` | `PRESENT_STRUCTURAL` | RP-05 Continuation/BOS/MSS | MSS payloads do not encode displacement as a prerequisite; validator must preserve separation and not import displacement gates. |
| `RP05-CONT-008` | RP-05 D6 / Purpose-Epoch Consumption | `CONSUMPTION_RECORDED` | `ConsumptionRecordedPayload` | `/payload/{consumed_object_type,consumed_object_id,purpose,directional_state_epoch_id,protection_epoch_id}` | `PRESENT_STRUCTURAL` | RP-05 Continuation/BOS/MSS | Conditional required fields and object types are schema-constrained; epoch identity changes and uniqueness require semantic history validation. |
| `RP05-CONT-009` | RP-05 D6 / No Re-Arm | `CONSUMPTION_RECORDED` | `ConsumptionRecordedPayload` | `/payload/{consumed_object_id,purpose,directional_state_epoch_id,protection_epoch_id}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Append-only consumption identity exists; no-rearm across repeated closes/retests and re-arm only by new Swing identity require complete event history. |
| `RP05-CONT-010` | RP-05 D8 / C1-C2 Qualification | `LEGACY ROOT (not DomainEventRecord)` | `ModelQualification` | `/$defs/ModelQualification/properties/{model_id,htf_bias_snapshot_id,mss_event_id,displacement_evidence_id,fvg_event_id,decision}` | `PARTIAL` | RP-05 Continuation/BOS/MSS | Legacy qualification schema has optional links but does not prove C1/C2 exact H1 gate, accepted direction-matched H1 MSS and cutoff eligibility. |
| `RP06-LIFE-001` | RP-06 D1 / Separate Dimensions | `LIFECYCLE_TRANSITION; FRESHNESS_ASSESSMENT; CONSUMER_ELIGIBILITY_DECISION` | `LifecycleTransitionPayload; FreshnessAssessmentPayload; ConsumerEligibilityDecisionPayload` | `/payload/{to_state}; /payload/freshness_state; /payload/decision` | `PRESENT_STRUCTURAL` | RP-06 Lifecycle/Replay | Three independent event families and enums exist; cross-record consistency and prohibit conflation. |
| `RP06-LIFE-002` | RP-06 D2 / Stale != Invalidated | `FRESHNESS_ASSESSMENT; INVALIDATION_RECORDED` | `FreshnessAssessmentPayload; InvalidationRecordedPayload` | `/payload/freshness_state; /payload/{target_ref,cause_ref,dependency_edge_ids}` | `PRESENT_STRUCTURAL` | RP-06 Lifecycle/Replay | Separate freshness and invalidation records exist; validator must reject implicit state conversion. |
| `RP06-LIFE-003` | RP-06 D3 / No Unapproved TTL | `FRESHNESS_ASSESSMENT` | `FreshnessAssessmentPayload` | `/payload/{freshness_state,policy_ref,evidence_event_ids,evaluation_cutoff}` | `PARTIAL` | RP-06 Lifecycle/Replay | Policy ref and evidence IDs exist; approved policy registry content and no invented numeric TTL must be enforced externally. |
| `RP06-LIFE-004` | RP-06 D4 / Availability Basis | `All DomainEventRecord types` | `EventEnvelope` | `/envelope/{availability_basis,availability_time,availability_assumption_ref,recorded_at}` | `PRESENT_STRUCTURAL` | RP-06 Lifecycle/Replay | Availability basis is typed with conditional fields; temporal ordering and UNKNOWN fail-closed semantics are Phase 4E/4G cross-record checks. |
| `RP06-LIFE-005` | RP-06 D5 / Late Evidence | `All DomainEventRecord types` | `EventEnvelope + payload cutoff fields` | `/envelope/{availability_time,recorded_at}; /payload/evaluation_cutoff` | `PARTIAL` | RP-06 Lifecycle/Replay | Relevant times exist; event eligibility at each historical cutoff must be recomputed, not inferred from current record set. |
| `RP06-LIFE-006` | RP-06 D6 / Dependency Closure | `DEPENDENCY_EDGE_RECORDED; INVALIDATION_RECORDED` | `DependencyEdgeRecordedPayload; InvalidationRecordedPayload` | `/payload/{upstream_ref,downstream_ref}; /payload/{target_ref,cause_ref,dependency_edge_ids}` | `PRESENT_STRUCTURAL` | RP-06 Lifecycle/Replay | Typed direct edges and ordered edge IDs exist; actual dependency completeness must be independently audited against domain-derived relationships. |
| `RP06-LIFE-007` | RP-06 D7 / Append-Only Reevaluation | `REEVALUATION_RECORDED` | `ReevaluationRecordedPayload` | `/payload/{trigger_event_id,target_refs,prior_result_refs,resulting_record_refs,evaluation_cutoff}` | `PRESENT_STRUCTURAL` | RP-06 Lifecycle/Replay | Prior and resulting refs are represented; append-only history and no backdating are semantic. |
| `RP06-LIFE-008` | RP-06 D8 / Replay Isolation | `REPLAY_MANIFEST` | `ReplayManifestPayload` | `/payload/{replay_mode,input_dataset_lineage_ids,output_dataset_lineage_id,correction_event_ids,source_revision_selection_policy_ref}` | `PRESENT_STRUCTURAL` | RP-06 Lifecycle/Replay | Replay mode and lineage/correction constraints are encoded; event membership and consumption-ledger isolation require semantic closure. |

## 4. Cross-cutting contract findings

### 4.1 Event envelope and lineage

Actual envelope definition: `/$defs/EventEnvelope`.

- Required: `event_id`, `event_type`, `identity_recipe_version`, `schema_version`, `semantic_contract_id`, `semantic_contract_version`, `producer_id`, `producer_version`, `recorded_at`, `availability_basis`.
- Optional but semantically significant: `availability_time`, `source_lineage_id`, `dataset_lineage_id`, `replay_manifest_id`, `causation_event_ids`, `policy_refs`, `availability_assumption_ref`.
- `SOURCE_CANDLE_REVISION` wrapper requires `source_lineage_id`; unlike Swing and structural wrappers, its current wrapper does not require `dataset_lineage_id`. This is a candidate lineage-completeness gap requiring reconciliation with RP-01 source dataset identity rules.
- `availability_basis` conditional schema constraints exist; actual point-in-time eligibility remains semantic.

### 4.2 Source and calendar artifacts

Actual source definitions:
- `SourceCandleRevisionPayload`: `/$defs/SourceCandleRevisionPayload`
- `SourceCandleOHLC`: `/$defs/SourceCandleOHLC`
- `SourceInstrumentSpecificationSnapshot`: `/$defs/SourceInstrumentSpecificationSnapshot`
- `SourceCalendarReference`: `/$defs/SourceCalendarReference`
- `SourceRevisionIdentity`: `/$defs/SourceRevisionIdentity`

The source payload carries a version string and tick size for the instrument specification, plus a calendar ID/version. It does not embed the full historical specification or calendar artifact, its effective interval, timezone/DST rules, holiday/session schedule, or a content hash for those artifacts. The validator must resolve immutable authoritative artifacts by exact ID/version; if such a registry does not exist, report an evidence gap and block the dependent proof.

### 4.3 Candidate-set completeness

RP-02, RP-04 and RP-05 all require deterministic newest-eligible selection, ambiguity rejection and no fallback after consumption. The event records persist the selected candidate and policy reference, but do not themselves persist a canonical candidate-set snapshot or query boundary. A specialist validator therefore needs either:
1. a deterministic complete source universe reconstructed from immutable source events plus exact cutoff/lineage/policy; or
2. a separately versioned immutable candidate-set/evaluation record.

The validator must not assume the persisted winner is correct merely because its referenced policy exists.

### 4.4 Structural pending/eligibility representation

The current event family contains immutable snapshots, candidates, accepted roles, lifecycle, freshness and consumer eligibility. It does not expose a dedicated generic selector-evaluation event for every RP-02/RP-04 pending/ambiguous/no-candidate outcome. Do not invent a new event type in this matrix; first determine whether a current typed record plus reason codes is sufficient or whether an additional evaluation contract is necessary.

### 4.5 Qualification boundary

The legacy `ModelQualification` definition contains optional fields for H1/H4 bias, displacement, FVG and MSS references, but Phase 5A must not treat this legacy shape as proof of the exact C1/C2 gates. Qualification evidence must resolve exact H1 snapshot, direction, cutoff, freshness/eligibility, and for C2 the accepted direction-matched H1 MSS linked to the exact accepted transition. H4 remains descriptive and cannot replace H1.

### 4.6 Source-ingestion and health boundary — confirmed by Phase 4B/4D

The Phase 4B contract explicitly defines `SOURCE_CANDLE_REVISION` as an admitted immutable revision and states that rejected/quarantined raw ingestion observations and their reason-code records are a separate ingestion/health concern. Phase 4D explicitly adds no source-health SLO. The current typed event union has no ingestion-rejection, feed-health, synchronization-window or missing-range event family.

This confirms an architectural boundary, not necessarily a demand to add new event types immediately. RP-01 cannot certify that a seven-bar window is complete merely because seven accepted revisions are present; the source-acquisition layer must also establish that no required bar is missing, rejected, quarantined, unsynchronized or unavailable. Until the authoritative adapter/health evidence is located, the specialist must block claims that depend on feed completeness.

Repository inspection on `assistant/direct-development` covered the root, `docs`, `docs/00_CONTROL_CENTER`, `docs/03_STRATEGY`, `docs/04_SCHEMAS`, `docs/08_VALIDATION`, and `tools/cisd-validation`. No dedicated `policies`, `config`, or source-health folder was present in the inspected tree. This does not exclude local workspace artifacts or external services not committed to this repository.

## 5. Required test families

Every invariant row must eventually have:
1. coherent positive fixture;
2. isolated negative fixture;
3. strict/equality and cutoff boundary fixture;
4. maximal-time ambiguity fixture where applicable;
5. no-fallback-after-consumption fixture where applicable;
6. late/unavailable evidence fixture;
7. correction and affected-vs-unaffected dependency fixture;
8. same-lineage vs cross-lineage fixture;
9. replay-mode isolation fixture;
10. permutation/metamorphic determinism fixture where input order is non-normative;
11. duplicate delivery idempotency and same-identity/different-content conflict fixture.

Tests must recompute from lowest authoritative evidence. A derived record must not be accepted merely because it agrees with another derived record sharing the same potentially incorrect upstream decision.

## 6. Initial gap register and disposition

| Gap ID | Area | Finding | Current disposition | Required next action |
|---|---|---|---|---|
| GAP-5A-001 | Historical instrument spec | Schema contains version label and tick size, not full immutable spec/effective interval | PARTIAL / RESOLUTION REQUIRED | Locate canonical instrument-spec registry; otherwise design immutable reference contract. |
| GAP-5A-002 | Calendar/session | Calendar ID/version is present, full calendar artifact and timezone/DST/session semantics are external | PARTIAL / RESOLUTION REQUIRED | Locate versioned calendar registry and prove historical resolution. |
| GAP-5A-003 | Source dataset lineage | Source candle wrapper requires source lineage but does not require dataset lineage | CANDIDATE SCHEMA GAP | Reconcile RP-01 source dataset lineage authority and Phase 4E lineage assumptions. |
| GAP-5A-004 | Source origin/admission | Phase 4B explicitly states rejected/quarantined raw ingestion observations and reason-code records are a separate ingestion/health concern; no such event family is present in the current 16-branch DomainEventRecord union | CONFIRMED CONTRACT BOUNDARY / EVIDENCE GAP FOR RP-01 ADMISSION | Locate an immutable ingestion-admission/health contract or define the required evidence before RP-01 validator can certify source completeness. |
| GAP-5A-005 | Candidate-set proof | Selected winner + policy refs do not persist candidate universe | PARTIAL / RESOLUTION REQUIRED | Prove deterministic reconstruction from complete immutable source universe or add evaluation snapshot. |
| GAP-5A-006 | Feed health/outage | Phase 4D explicitly says it adds no source-health SLO; current repository tree contains no `policies`, `config`, or dedicated source-health directory and no source-health event in the DomainEventRecord union | CONFIRMED ABSENCE IN CURRENT REPO CONTRACT TREE / EXTERNAL EVIDENCE UNKNOWN | Inspect the user's local acquisition adapter and any external feed-health registry; until proven, outage/unsynchronized intervals remain a blocking evidence dependency. |
| GAP-5A-007 | Pending/ambiguous outcomes | No dedicated selector evaluation record for all blocked/no-candidate/ambiguous states | DESIGN REVIEW REQUIRED | Check whether immutable snapshots + reason codes meet audit needs. |
| GAP-5A-008 | C1/C2 qualification | Legacy qualification refs are optional and insufficient to prove exact H1/C2 relationships | PARTIAL / DESIGN REVIEW | Define typed qualification evidence or specialist recomputation contract. |
| GAP-5A-009 | Dependency closure | Direct edges/invalidation paths exist; completeness of derived dependency edges not guaranteed by schema | PARTIAL | Independently derive expected edges from domain records and compare. |
| GAP-5A-010 | MT5 acquisition status | Accepted source payload does not encode partial/-1/not-ready/unsynchronized CopyRates response | CANDIDATE EVIDENCE GAP | Confirm adapter quarantines unavailable reads and records acquisition diagnostics separately. |

No gap is to be closed by assumption. Schema additions are not authorized until the authoritative contract and external registry checks are complete.

## 7. Phase 5A status

- Canonical RP-01 through RP-06 decision sources located: BASELINE CONFIRMED.
- Current Schema SHA and root/domain event structure inspected: BASELINE CONFIRMED.
- Initial invariant IDs and field-level JSON Pointers: DRAFTED.
- Evidence sufficiency classification: INITIAL / REQUIRES REVIEW.
- Exact full test mapping: PENDING.
- External instrument/calendar/source-health registry reconciliation: PENDING; no committed registry found in inspected repository tree.
- Phase 4B ingestion quarantine boundary and Phase 4D absence of source-health SLO reconciled: CONFIRMED.
- RP-01 through RP-06 specialist implementation: NOT STARTED.
- No invariant marked VERIFIED.
- `main`: UNCHANGED.
- Live trading authorization: NOT GRANTED.

## 8. Next work sequence

1. Locate and inspect the local source-acquisition adapter and any external immutable instrument-specification, calendar and feed-health registries; committed repository contracts alone do not supply those artifacts.
2. Expand the initial invariant list to cover every individual RP decision clause and map all applicable cross-record pointers.
3. Add explicit positive/negative/boundary/ambiguity/correction/replay test IDs per invariant.
4. Review this matrix against the canonical decision documents and Phase 5 architecture.
5. Only after Phase 5A exit criteria are met, begin Phase 5B RP-01 implementation.

