# RP-07 Phase 4D — Lifecycle, Freshness, Eligibility, Dependency, Invalidation and Replay Contracts

- Decision Record ID: `QF-CISD-RP07-PHASE-4D-LIFECYCLE-REPLAY-001`
- Version: 0.1.0
- Status: CONTRACT BASELINE DECIDED / JSON SCHEMA INTEGRATED / LOCAL DRAFT 2020-12 VALIDATION PASSED / CROSS-RECORD SEMANTIC VALIDATOR PENDING
- Package: RP-07 — Schema & Invariant Engineering
- Branch: `assistant/direct-development`
- Date: 2026-11-21
- Dependencies: RP-01 through RP-07 Phases 1–4C

## 1. Purpose and scope

Phase 4D defines append-only contracts for the temporal and point-in-time control plane that was deliberately excluded from the common EventEnvelope and the Phase 4B/4C domain payloads.

The baseline covers seven event families already reserved in the common EventType registry:

1. `LIFECYCLE_TRANSITION`
2. `FRESHNESS_ASSESSMENT`
3. `CONSUMER_ELIGIBILITY_DECISION`
4. `DEPENDENCY_EDGE_RECORDED`
5. `INVALIDATION_RECORDED`
6. `REEVALUATION_RECORDED`
7. `REPLAY_MANIFEST`

This phase adds no strategy predicate, no numeric freshness threshold, no source-health SLO, no new directional authority, and no trade authorization. It does not change RP-01 through RP-06.

## 2. Non-negotiable domain separation

The following are independent facts and must never be collapsed into one mutable status field:

- **Lifecycle:** what happened to the subject's domain lifecycle.
- **Freshness:** how current the evidence is under an explicitly versioned assessment policy.
- **Eligibility:** whether a named consumer may use an exact evidence set at a stated cutoff.
- **Dependency:** which exact upstream records causally support which downstream records.
- **Invalidation:** which previously emitted record is no longer valid for a specified projection because a proven dependency changed.
- **Reevaluation:** the append-only result of evaluating affected subjects again.
- **Replay lineage:** which immutable data/replay universe produced the record.

The EventEnvelope remains immutable metadata. It must not acquire `status`, `lifecycle_state`, `freshness_state`, or a universal eligibility flag.

## 3. Shared subject and policy references

Every subject-scoped Phase 4D record identifies its subject with the schema-defined `subject_ref` object:

- `record_type`: exact registered domain-record/entity family.
- `record_id`: stable identifier assigned by that family.

This is a typed reference, not a copied mutable object. The semantic validator resolves it to exactly one record in the declared dataset/replay lineage.

The pair is a reference, not a copied mutable object. The semantic validator must resolve it to exactly one record in the declared source/dataset/replay lineage. Unknown, ambiguous, cross-lineage, or conflicting resolution fails closed.

Every policy-dependent payload carries a `policy_ref` object with exact `policy_id` and `policy_version` fields. A policy reference is immutable for the record. A changed policy creates a new assessment/decision; it never mutates an earlier one.

Causation/correlation fields in EventEnvelope do not replace dependency-edge records.

## 4. LIFECYCLE_TRANSITION

The lifecycle payload records one append-only transition for one subject.

Required semantic content:

- unique `lifecycle_record_id`;
- `subject_ref` (record type and record ID);
- `to_state` from the existing LifecycleState enum only;
- `transition_time`;
- exact lifecycle policy reference;
- machine-readable reason code;
- optional `from_state` when a prior lifecycle fact exists;
- optional predecessor lifecycle record ID when the prior fact is known.

Rules:

1. LifecycleState remains exactly `CANDIDATE`, `CONFIRMED`, `REJECTED`, `SUPERSEDED`, `INVALIDATED`.
2. No `EXPIRED`, `CONSUMED`, `STALE`, `ELIGIBLE`, or `BLOCKED` value is added to lifecycle.
3. The first recorded state may omit `from_state` and predecessor; subsequent transitions must link to the exact preceding lifecycle fact.
4. A transition is append-only. Contradictory or corrected state history is represented by additional facts and explicit invalidation/re-evaluation, never overwrite.
5. This phase does not invent one universal transition graph for every event family. Allowed transitions are checked against the subject-family lifecycle contract and referenced policy.
6. `SUPERSEDED` means a replacement exists or is explicitly identified when known; it is not synonymous with deletion.
7. `INVALIDATED` requires a causal invalidation record; it cannot be assigned solely because a record is old.
8. Consumption remains the distinct RP-05 `CONSUMPTION_RECORDED` fact.

## 5. FRESHNESS_ASSESSMENT

The freshness payload records an assessment of one exact subject at a point-in-time cutoff.

Required semantic content:

- unique `freshness_assessment_id`;
- `subject_ref` (record type and record ID);
- `freshness_state` from the existing FreshnessState enum;
- `assessed_at` and `evaluation_cutoff`;
- exact freshness policy reference;
- required `evidence_event_ids` and optional `source_revision_ids` considered;
- machine-readable reason codes.

Rules:

1. FreshnessState remains exactly `FRESH`, `STALE`, `UNKNOWN`, `NOT_APPLICABLE`.
2. No numeric TTL, bar-count expiry, heartbeat interval, latency SLO, or per-timeframe threshold is approved by this contract.
3. A `FRESH` or `STALE` conclusion must resolve to a versioned policy whose numeric/configuration terms are explicit; this payload does not invent them.
4. Missing policy, missing required evidence, unresolved availability, or unknown freshness cannot be promoted to `FRESH`.
5. `UNKNOWN` is distinct from `STALE`; `NOT_APPLICABLE` is permitted only with an explicit reason.
6. Freshness is assessed as of the declared cutoff. A later observation cannot rewrite an earlier assessment.
7. A new source observation, correction, policy version, or cutoff creates a new assessment ID.
8. Lifecycle state does not imply freshness, and freshness does not change lifecycle.

## 6. CONSUMER_ELIGIBILITY_DECISION

The eligibility payload is a decision for one named consumer over one exact subject/evidence set at one cutoff.

Required semantic content:

- unique `eligibility_decision_id`;
- `subject_ref` (record type and record ID);
- stable `consumer_id` or exact consumer-profile reference;
- `decision` from the existing EligibilityDecision enum;
- `decision_time` and `evaluation_cutoff`;
- exact eligibility policy reference;
- required `evidence_event_ids` (plus optional `source_revision_ids` on the freshness assessment);
- exact freshness assessment IDs used;
- machine-readable reason codes.

Rules:

1. EligibilityDecision remains exactly `ELIGIBLE`, `INELIGIBLE`, `PENDING`.
2. An eligibility decision is not a trade signal, risk approval, order authorization, or permission to enable AutoTrading.
3. Every evidence item used must resolve and have been available no later than the decision's point-in-time cutoff under its declared AvailabilityBasis.
4. `UNKNOWN` availability, unresolved lineage, missing required freshness assessment, or ambiguous dependency fails closed; it cannot produce `ELIGIBLE`.
5. `PENDING` means a required prerequisite is genuinely unresolved/not yet available; it must not be used to hide a known invalid or failed condition.
6. `INELIGIBLE` requires one or more reason codes.
7. A decision must bind the exact H1 snapshot/evidence IDs when evaluating C1/C2 directional eligibility. C2 additionally binds the exact accepted H1 MSS role and the H1 transition used by the bias projection. H4 remains secondary context and does not become a default veto.
8. Model A/B must not acquire a new mandatory HTF directional gate through this generic eligibility record.
9. A changed evidence set, cutoff, consumer profile, policy version, or freshness assessment creates a new decision record; historical decisions remain immutable.

## 7. DEPENDENCY_EDGE_RECORDED

A dependency edge records one direct causal input relationship between two exact records/entities.

Required semantic content:

- unique `dependency_edge_id`;
- `upstream_ref` (record type and record ID);
- `downstream_ref` (record type and record ID);
- exact dependency policy/contract reference;
- `edge_recorded_at`;
- machine-readable dependency role/reason.

Rules:

1. Edges are direct dependencies only; transitive closure is computed from the graph and is not fabricated as additional direct edges.
2. The graph must be acyclic within one dataset/replay lineage.
3. Both endpoints must resolve uniquely and be compatible in instrument, timeframe, source/dataset lineage and replay context where applicable.
4. The upstream evidence must be causally available before the downstream record's evaluation cutoff.
5. A self-edge, duplicate conflicting edge, unresolved endpoint, cross-replay edge, or cycle is rejected/quarantined.
6. A dependency edge is append-only. Removal/correction is represented through explicit invalidation or a replacement graph projection, not destructive deletion.
7. Envelope causation/correlation metadata is supplementary and does not satisfy this contract.

## 8. INVALIDATION_RECORDED

An invalidation record identifies the exact derived record whose validity is affected and the causal path that proves the impact.

Required semantic content:

- unique `invalidation_record_id`;
- `target_ref` (record type and record ID);
- `cause_ref` (record type and record ID) (for example, a source correction);
- `dependency_edge_ids` establishing the affected path;
- `invalidation_time` and evaluation cutoff;
- reason code and affected projection boundary.

Rules:

1. Invalidation is causal and dependency-scoped, never based only on a broad time range or symbol/timeframe proximity.
2. Directly affected records are identified from exact dependency membership. Descendant propagation follows only proven dependency edges and only when the changed predicate inputs can affect that descendant.
3. Unrelated descendants remain unchanged.
4. The original target record is never deleted or rewritten.
5. Invalidation time/availability cannot be backdated to the original market event or source bar time.
6. Missing, cyclic, ambiguous, or incomplete dependency paths fail closed for the affected projection boundary; they do not authorize global invalidation.
7. A record being `STALE` does not by itself mean it is `INVALIDATED`.
8. A source correction does not automatically invalidate every later record in the same instrument/timeframe.

## 9. REEVALUATION_RECORDED

Reevaluation is a separate append-only fact after a correction, invalidation, policy change, or other explicit reevaluation trigger.

Required semantic content:

- unique reevaluation record ID;
- exact trigger record/event ID;
- exact target subject/record references;
- exact invalidation record IDs, where applicable;
- optional `prior_result_refs` and `resulting_record_refs` identifying the prior and new results;
- evaluation cutoff and reevaluation policy reference;
- reason codes.

Rules:

1. Reevaluation never overwrites or deletes the earlier result.
2. A reevaluation result must use the correct dataset/replay lineage and cannot backdate availability.
3. Unaffected descendants are not reevaluated merely because they are later in time.
4. A new result may supersede an earlier result only through explicit linked lifecycle/decision records.
5. Duplicate delivery is idempotent; conflicting results under the same immutable identity are quarantined.
6. A reevaluation event does not itself assert that the new result is eligible or correct; consumers resolve and validate the resulting records.

## 10. REPLAY_MANIFEST

The replay manifest declares the immutable data universe and replay semantics for a deterministic run.

Required semantic content:

- unique `replay_manifest_id`;
- `replay_mode` from the existing ReplayMode enum;
- `input_dataset_lineage_ids` and `output_dataset_lineage_id`;
- output dataset lineage ID;
- point-in-time cutoff/window boundaries;
- exact strategy/semantic contract and policy versions used;
- exact source snapshot/revision selection rule;
- optional parent/correction manifest reference and exact correction event IDs;
- manifest creation/availability metadata.

Rules:

1. ReplayMode remains exactly `AS_KNOWN_AT_TIME` or `CORRECTED_DATASET`. `LIVE_FORWARD` is not a ReplayMode.
2. `AS_KNOWN_AT_TIME` reproduces only information available by its declared historical cutoff and cannot use a correction/repair that was not available then.
3. `CORRECTED_DATASET` uses an explicitly distinct dataset lineage and declares the correction/revision basis. It never rewrites or reuses as-known event identity, decision history, or consumption lineage.
4. A corrected dataset may be compared with an as-known replay, but the two outputs remain separate and immutable.
5. Replay manifests are immutable. Changing a cutoff, input revision set, policy version, or correction set creates a new manifest ID.
6. Replay-derived events must reference the exact manifest and output dataset lineage. Source ingestion events must not fabricate a replay manifest.
7. `recorded_at` is persistence time, not historical availability.
8. Simulated bar-close availability remains explicitly marked as an assumption; it is not proof of historical receipt.
9. Replay is deterministic for identical manifest inputs, contract versions and canonical source revisions.

## 11. Cross-family temporal and consistency invariants

The semantic validator must enforce:

- lifecycle, freshness, eligibility, dependency, invalidation, reevaluation and replay records are immutable append-only facts;
- event time, source availability, assessment cutoff, decision time, and persistence time remain distinct;
- no consumer uses evidence before its declared availability;
- every reference resolves in the exact declared lineage;
- graph acyclicity and causal ordering are checked across direct dependency edges;
- lifecycle/freshness/eligibility are independent dimensions;
- `STALE` is not `INVALIDATED`; `CONSUMED` is not a lifecycle state;
- invalidation propagates only over proven causal dependency edges;
- reevaluation does not rewrite as-known history;
- corrected-dataset outputs have distinct dataset/replay lineage;
- unknown or ambiguous evidence fails closed at the relevant eligibility boundary;
- reason codes are machine-readable and stable within a versioned contract;
- schema validity alone never proves cross-record semantic validity.

## 12. JSON Schema versus semantic validator

### JSON Schema responsibilities

- strict event discriminator and typed wrapper mapping;
- closed envelope/payload object boundaries;
- required fields, primitive types, existing enums and typed ID aliases;
- array uniqueness and non-empty bounds;
- conditional requirements expressible without cross-record lookup;
- explicit distinction among lifecycle, freshness, eligibility and replay enum domains.

### Semantic validator responsibilities

- subject and endpoint resolution;
- lifecycle predecessor/state-machine validation under subject-family policy;
- timestamp parsing, ordering and point-in-time availability;
- policy/contract version resolution;
- freshness policy evaluation without invented thresholds;
- exact eligibility evidence-set validation and fail-closed decisions;
- dependency graph acyclicity, endpoint compatibility and causal order;
- correction-specific descendant invalidation;
- reevaluation lineage and idempotency;
- replay manifest/source revision determinism and as-known/corrected isolation;
- identity projection recomputation and conflicting-ID quarantine.

## 13. Required fixture and semantic test families

Positive schema fixtures must cover each of the seven event families and all legitimate conditional branches. Negative schema probes must cover missing IDs, unknown enum values, undeclared properties, discriminator mismatch, missing required references, malformed timestamps, and invalid conditional combinations.

Semantic tests must include:

- first lifecycle state and linked subsequent transition;
- invalid lifecycle transition for a subject-family policy;
- STALE versus INVALIDATED separation;
- UNKNOWN freshness and UNKNOWN availability fail-closed behavior;
- NOT_APPLICABLE with/without explicit reason;
- ELIGIBLE with complete evidence versus missing/stale/unknown evidence;
- PENDING versus INELIGIBLE distinction;
- exact H1 C1/C2 evidence binding and no default H4 veto;
- dependency self-edge, duplicate conflict, cycle and cross-lineage rejection;
- correction invalidates exact direct descendants but not unrelated records;
- missing/ambiguous dependency path blocks affected projection only;
- reevaluation preserves original event/decision IDs;
- AS_KNOWN_AT_TIME excludes late corrections;
- CORRECTED_DATASET uses distinct lineage and exact correction set;
- replay determinism and idempotent duplicate delivery.

## 14. Explicitly deferred decisions

This phase does not decide:

- numeric freshness TTLs, heartbeat periods, latency SLOs or per-timeframe expiry thresholds;
- provider trust ranking or conflict arbitration;
- source-health/recovery event payloads and operational outage policy;
- retention, archive, compaction or storage technology;
- exact lifecycle transition graphs for every legacy/domain family;
- production consumer-profile registry;
- live position/order remediation after a source correction;
- MQL5 execution semantics, risk authorization, or live trading.

These require separate evidence and versioned decisions. No default values may be silently introduced.

## 15. Phase 4D status and next implementation gates

- Contract baseline: DECIDED in this record.
- Common primitive/enums/typed identifiers: already present in Phase 3 schema.
- Seven typed payload definitions and strict wrappers: INTEGRATED in `CISD_EVENT_CONTRACTS.schema.json`.
- DomainEventRecord union: expanded from 9 to 16 strict event wrappers; root `oneOf` remains 10 branches total (the original nine legacy branches plus one tagged DomainEventRecord branch).
- Schema definitions: 103 total; unresolved internal `$ref` scan: none.
- Positive schema fixtures: 31 total (7 Phase 4D additions).
- Negative schema probes: 39 total (8 Phase 4D additions).
- Executable semantic validator: NOT IMPLEMENTED.
- Reference-model integration: NOT IMPLEMENTED.
- Local Windows validation: PASSED — Draft 2020-12 validator accepted 31/31 positive fixtures and rejected 39/39 negative probes; validator exit code 0 (user-provided execution report, 2026-11-21).
- Independent review: NOT COMPLETED.
- MQL5 implementation: NOT STARTED.
- Empirical validation: NOT PERFORMED.
- Live authorization: NOT GRANTED.

Next order: implement the cross-record semantic validator against the exact schema fields and immutable lineage rules; create coherent multi-event semantic fixtures and adversarial negative cases; execute the validator locally; integrate deterministic reference-model tests; update traceability/coverage evidence. Do not begin MQL5 strategy implementation on the assumption that schema acceptance proves semantic correctness.


## 16. Verified Phase 4D schema execution evidence

The user executed `tools/cisd-validation/validate_schema.py` with the isolated Windows Python environment on 2026-11-21.

- Schema definitions: 103.
- Positive fixtures accepted: 31/31.
- Negative probes rejected: 39/39.
- Validator exit code: 0.
- Terminal result: `SCHEMA_VALIDATION_PASSED`.

This evidence establishes Draft 2020-12 schema meta-validation and the current schema fixture suite only. It does not establish cross-record semantic validity, identity projection recomputation, reference-model correctness, MetaEditor compilation, Strategy Tester correctness, or trading performance.

The schema uses `subject_ref`, `upstream_ref`, `downstream_ref`, `target_ref`, and `cause_ref` objects with `record_type` / `record_id`; policy objects use `policy_ref` (or the event-family-specific policy-ref field). The semantic validator must consume these exact serialized field names.
