# RP-07 Phase 5B-4C — Strategy Evidence Lineage and H1 Transition Projection

- Decision Record ID: QF-CISD-RP07-PHASE-5B4C-MODEL-EVIDENCE-LINEAGE-001
- Version: 0.1.0
- Status: ADDITIVE SCHEMA CONTRACT FROZEN
- Branch: assistant/direct-development
- Date: 2026-11-22
- Dependencies: Phase 5B-2 ModelQualification contract; Phase 5B-4A resolver design; Phase 5B-4B source-event bundle contract

## 1. Problem

The legacy CISDEvent, SweepEvent, DisplacementEvidence, FVGEvent and HTFBiasSnapshot roots expose strategy evidence IDs and some symbol/timeframe/availability fields, but do not consistently identify the Dataset Manifest lineage and canonical instrument. HTFBiasSnapshot also has no explicit link to the immutable StructuralTransitionSnapshot it projects.

Consequently, an ID can resolve while its dataset lineage/instrument scope remains unprovable. C1/C2 cannot safely treat an H1 bias snapshot as an exact projection of a structural transition without an explicit link.

## 2. Additive root evidence fields

The following optional fields are added to the existing root record definitions. Existing legacy records remain schema-valid.

- CISDEvent: dataset_lineage_id, instrument_id.
- SweepEvent: dataset_lineage_id, instrument_id.
- DisplacementEvidence: dataset_lineage_id, instrument_id, timeframe.
- FVGEvent: dataset_lineage_id, instrument_id.
- HTFBiasSnapshot: dataset_lineage_id, instrument_id, structural_transition_snapshot_id.

These fields are descriptive identity/provenance links. They do not create new DomainEventRecord branches and do not change the Phase 4F event identity recipe.

A new ModelQualification decision of QUALIFIED MUST NOT rely on a legacy evidence record missing dataset_lineage_id or instrument_id. Such a record remains readable but is LINEAGE_UNVERIFIED for cross-record qualification.

For every required evidence record:
- dataset_lineage_id must equal the ModelQualification and Dataset Manifest lineage;
- instrument_id must equal the canonical instrument selected by the exact manifest scope;
- any existing timeframe must match the exact Validation Context requested scope;
- CISD, Sweep, Displacement and FVG evidence used by one qualification must share one compatible LTF setup timeframe; H1 Bias/MSS is a separate structural role;
- CISD confirmation_time and both Sweep penetration_time/reclaim_time must lie inside the exact requested scope's half-open market-time interval;
- availability_time must be known and no later than both the qualification cutoff and evaluation_time;
- parent_setup_id, where present, must equal the qualification parent_setup_id;
- direction must match the qualification direction under the explicit SweepDirection mapping.

No symbol string is promoted to canonical instrument identity. A symbol is descriptive only.

## 3. H1 bias projection link

HTFBiasSnapshot.structural_transition_snapshot_id identifies the exact StructuralTransitionSnapshot payload transition_snapshot_id projected by the bias record.

For C1:
- the H1 bias snapshot must have timeframe H1 and be covered by both the Dataset Manifest and one explicit, unambiguous H1 requested scope in the Validation Context;
- its as_of_time must lie inside that requested H1 scope's half-open market-time interval;
- state must be BULLISH or BEARISH and equal the qualification direction;
- the linked StructuralTransitionSnapshot must be exact, same dataset lineage and canonical instrument, timeframe H1, same structural direction, and available by both cutoff and evaluation_time;
- UNKNOWN, NEUTRAL, STALE, CONFLICTED or INVALIDATED bias cannot satisfy C1.

For C2:
- all C1 conditions apply;
- mss_event_id must resolve to the exact EventEnvelope.event_id of one MSS_ROLE_ACCEPTED event;
- the MSS accepted event must have the qualification direction and H1 pre/post transition snapshots;
- HTFBiasSnapshot.structural_transition_snapshot_id must equal the accepted_transition_snapshot_id of that exact MSS event;
- accepted MSS, bias snapshot and qualification must share dataset lineage, instrument and cutoff eligibility;
- the accepted MSS event must be available no later than evaluation_time as well as cutoff.
- raw breaks, MSS candidates, BOS roles, H4 MSS or unrelated H1 snapshots cannot satisfy C2.

For C1 with optional MSS, the same exact accepted-role linkage applies; a supplied but unresolved or mismatched MSS cannot be ignored.

## 4. Bundle integrity and compatibility

The five strategy root record arrays are included in the Phase 5B-4B SOURCE_EVENT_BUNDLE JCS/SHA-256 projection. This binds their exact content transitively through the Validation Context request's source_event_bundle_refs.

No individual root evidence hash recipe is introduced. The eleven Phase 5B-3 evidence hash recipes remain frozen.

Legacy root records without the new optional fields continue to pass their existing schema. The resolver reports LINEAGE_UNVERIFIED and blocks a QUALIFIED decision that depends on them.

## 5. Required tests

- New fields accept valid IDs and reject malformed types/empty identifiers.
- Existing legacy fixtures remain schema-valid.
- A QUALIFIED A/B/C1/C2 record with missing evidence lineage/instrument is rejected.
- Wrong dataset_lineage_id or instrument_id is rejected.
- Wrong evidence timeframe is rejected.
- H1 bias without structural_transition_snapshot_id cannot satisfy C1/C2.
- H1 bias linked to missing, wrong-lineage, wrong-instrument or non-H1 transition snapshot is rejected.
- C2 MSS event_id must resolve exactly to MSS_ROLE_ACCEPTED; candidate/BOS/wrong event type is rejected.
- C2 bias snapshot must link to the exact accepted_transition_snapshot_id.
- C1 optional MSS mismatch is rejected rather than ignored.
- Evidence availability after cutoff or evaluation_time is rejected.
- evaluation_time may be later than evaluation_cutoff; ModelQualification decision availability_time may be later than both, but must not precede completed evaluation_time.
- Mixed LTF evidence timeframes, evidence outside requested scope, out-of-window CISD/Sweep market times, and H1 bias without an explicit requested H1 scope are rejected.
- Detailed temporal and requested-scope rules are recorded in RP07_PHASE_5B4F_QUALIFICATION_TIME_AND_SCOPE_CONFORMANCE.md.
- Source Event Bundle hash changes when any root record's new provenance field changes.

## 6. Disposition

This additive schema contract is frozen for Phase 5B-4 implementation. Existing RP-01..RP-06 normative logic remains unchanged. The resolver checks cross-record identity and eligibility prerequisites only; specialist validators retain domain authority.
