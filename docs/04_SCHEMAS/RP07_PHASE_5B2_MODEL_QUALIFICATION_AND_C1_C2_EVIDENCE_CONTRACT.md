# RP-07 Phase 5B-2 — Model Qualification and C1/C2 Evidence Contract

- Decision Record ID: \`QF-CISD-RP07-PHASE-5B2-MODEL-QUALIFICATION-001\`
- Version: 0.1.0
- Status: CONTRACT BASELINE PROPOSED / SCHEMA INTEGRATION PENDING
- Branch: \`assistant/direct-development\`
- Date: 2026-11-22
- Dependencies: CISD Strategy Specification; RP-03; RP-05; RP-06; HTF Structural Bias Contract; Phase 4D/4E; Phase 5A-2a..2e; Phase 5B-1

## 1. Purpose

Resolve GAP-09 by defining how the existing \`ModelQualification\` record represents reproducible model decisions, exact evidence lineage and the C1/C2 MSS gate.

This contract preserves the existing root-level \`ModelQualification\` record and its legacy fields. It does not add a new \`DomainEventRecord\` event type in this subphase. Schema integration will add the smallest compatible set of fields and semantic requirements after the Phase 5B contract freeze.

## 2. Normative model boundaries

The existing strategy/model decisions remain unchanged:

- Model A: CISD baseline; no mandatory sweep, displacement, FVG, HTF bias or MSS.
- Model B: valid liquidity sweep plus CISD.
- Model C1: all Model B evidence plus qualified Displacement, FVG and aligned canonical H1 structural bias; MSS is optional.
- Model C2: all C1 evidence plus one accepted, direction-matched H1 MSS role linked to the exact H1 transition/bias snapshot used by the qualification.
- H4 is secondary descriptive context and does not replace, override or veto H1 by default.
- Model A/B do not acquire an HTF directional gate.
- MSS is not a displacement/FVG predicate. Displacement and FVG remain independent Model C gates.
- A pending MSS candidate, raw break, non-protected Swing break or MSS from another stream cannot satisfy C2.
- The same source break may support both H1 transition and MSS role but is one source observation for evidence-independence/statistical aggregation.
- Model qualification is not trade signal authorization, risk approval, order permission or AutoTrading permission.

## 3. Existing ModelQualification compatibility baseline

The current schema defines a closed root \`ModelQualification\` object with:

Required existing fields:
- \`qualification_id\`
- \`parent_setup_id\`
- \`model_id\` (\`A\`, \`B\`, \`C1\`, \`C2\`)
- \`model_version\`
- \`direction\`
- \`evaluation_time\`
- \`availability_time\`
- \`decision\` (\`QUALIFIED\`, \`REJECTED\`, \`PENDING\`, \`INVALID\`)
- \`reason_codes\`

Existing optional evidence/configuration fields:
- \`cisd_event_id\`
- \`sweep_event_id\`
- \`displacement_evidence_id\`
- \`fvg_event_id\`
- \`htf_bias_snapshot_id\`
- \`mss_event_id\`
- \`configuration_hash\`

These names and legacy root-union compatibility are preserved. Existing records are not rewritten or retroactively assigned evidence/cutoff fields they did not originally capture.

## 4. Decision B2-D1 — Qualification is an immutable point-in-time evidence decision

Every new qualification assessment MUST bind:

- exact parent setup identity;
- exact model ID and immutable model version;
- exact setup direction;
- exact evaluation cutoff (knowledge-time boundary);
- actual evaluation time;
- qualification decision availability time;
- exact qualification policy ID/version/hash;
- exact configuration hash;
- exact Dataset Manifest ID/version/content hash;
- exact dataset lineage ID and replay mode;
- exact Validation Context identity/hash;
- exact evidence references required by the model;
- deterministic reason codes and validator version.

The evaluation cutoff is distinct from \`evaluation_time\` and \`availability_time\`:

- \`evaluation_cutoff\`: latest knowledge time that may be used as evidence input;
- \`evaluation_time\`: when the qualification calculation was performed;
- \`availability_time\`: earliest time the resulting qualification decision itself was available to a consumer.

The evaluation time cannot precede the availability of evidence used. The decision availability cannot precede the completed evaluation. All required evidence must be available no later than the declared cutoff under its exact RP-01/RP-06 AvailabilityBasis and resolved source provenance.

A later evaluation, changed cutoff, model version, policy, configuration, parent setup, evidence set, dataset lineage or validation context creates a new immutable qualification record. No existing decision is overwritten or upgraded in place.

## 5. Decision B2-D2 — Exact model evidence matrix

| Model | Mandatory evidence | Prohibited inferred gates |
|---|---|---|
| A | Exact qualifying CISD event and parent setup/direction lineage. | No mandatory sweep, Displacement, FVG, HTF bias or MSS. |
| B | Exact qualifying sweep event and exact CISD event, linked to the same compatible parent setup and direction. | No mandatory HTF bias, Displacement or FVG unless a separately approved model version explicitly defines it. |
| C1 | All Model B evidence; qualified Displacement evidence; qualified FVG event; aligned, eligible canonical H1 HTF Bias snapshot. | MSS is not mandatory. H4 cannot replace or veto H1 by default. |
| C2 | All C1 evidence plus one accepted, direction-matched H1 MSS role linked to the exact accepted H1 transition and the H1 bias snapshot used by this qualification. | Raw break, MSS candidate, pending protection, non-protected Swing break, H4 MSS or unrelated H1 transition cannot satisfy the gate. |

A qualified decision must resolve every mandatory evidence reference and independently verify the model's predicates. Merely including a non-empty ID is not evidence that the referenced record qualifies.

A rejected or invalid decision must include at least one stable reason code. A pending decision must identify genuinely unresolved prerequisites; it must not hide a known failed predicate.

## 6. Decision B2-D3 — C1/C2 H1 bias and MSS linkage

### 6.1 H1 bias binding

For C1 and C2:
- \`htf_bias_snapshot_id\` resolves to exactly one immutable H1 HTF Bias snapshot.
- The H1 snapshot projects exactly one immutable H1 StructuralTransitionSnapshot under RP-03.
- The projected structural direction must equal the ModelQualification direction.
- The snapshot and every required dependency must be eligible at the qualification cutoff under RP-06.
- H4 may be retained as descriptive context in a future separately typed context field, but cannot replace the required H1 snapshot.

### 6.2 C2 accepted MSS binding

For C2, \`mss_event_id\` is defined to reference the exact EventEnvelope \`event_id\` of one \`MSS_ROLE_ACCEPTED\` event. It MUST NOT reference:
- an \`MSS_CANDIDATE\`;
- a raw \`STRUCTURAL_BREAK\`;
- a \`BOS_ROLE\`;
- a generic StructuralTransitionSnapshot;
- an H4 event;
- a legacy free-text or mutable "current MSS" value.

The resolved \`MSS_ROLE_ACCEPTED\` payload must satisfy all of:

1. MSS role direction equals ModelQualification direction.
2. MSS event, candidate, source break, protected Swing, pre-transition snapshot and accepted transition belong to the same H1 instrument/timeframe/source/replay lineage required by the setup.
3. Its \`accepted_transition_snapshot_id\` resolves to the exact H1 StructuralTransitionSnapshot projected by the \`htf_bias_snapshot_id\` used in this qualification.
4. Its \`pre_transition_snapshot_id\` resolves to the exact prior H1 snapshot from which the protected-level breach was evaluated.
5. Its \`protected_level_id\` equals \`protected_swing_id\` and the exact active ProtectedLevelId in the pre-transition snapshot.
6. The MSS candidate was accepted only after RP-04 opposite protection completeness passed.
7. The accepted transition and all MSS/source dependencies were available no later than the qualification cutoff.
8. The MSS role is not invalidated, superseded or ineligible in the declared replay lineage at the cutoff.

A C2 qualification cannot be \`QUALIFIED\` if any of these conditions fails or remains unresolved. The exact same H1 accepted transition must underpin both the bias gate and MSS gate; two unrelated H1 snapshots are not interchangeable.

### 6.3 C1 optional MSS

C1 may omit \`mss_event_id\`. If it is supplied as optional positive evidence, it must resolve to an accepted MSS role and pass the same direction, H1 stream, lineage, cutoff and exact transition/bias linkage checks as above. A pending candidate is never represented as qualifying MSS evidence.

## 7. Decision B2-D4 — ModelQualification remains a root record

The existing \`ModelQualification\` root record is retained for compatibility and remains the authoritative immutable model-decision record in this baseline.

- Do not add a duplicate \`MODEL_QUALIFICATION_RECORDED\` DomainEventRecord in parallel by default.
- Register \`ModelQualification\` as a resolvable typed record family for Phase 4E/5A-2d reference resolution and RP-06 dependency tracking.
- Its \`qualification_id\` is the stable typed record identity.
- Dependencies from qualification to sweep, CISD, displacement, FVG, H1 bias and accepted MSS evidence must be explicitly resolvable through the RP-06 dependency graph or a deterministic qualification evidence index.
- Corrections invalidate/re-evaluate only qualification records that actually depend on the changed evidence.
- A corrected replay creates a new qualification identity in the corrected lineage; it never mutates the as-known qualification.
- Existing legacy records without new context fields remain readable as legacy records, but they cannot be promoted to new point-in-time verified evidence when the required context was never captured.

This avoids two competing qualification authorities while preserving the established root record shape.

## 8. Schema integration requirements

The next schema integration should preserve all existing properties and add a versioned, closed extension for new records, at minimum covering:

- \`evaluation_cutoff\`;
- exact \`qualification_policy_ref\`;
- exact \`dataset_manifest_ref\` or equivalent immutable manifest identity/hash reference;
- \`dataset_lineage_id\`;
- \`replay_mode\`;
- exact \`validation_context_id\` and context hash;
- typed references for existing evidence IDs where the event/record families are already defined.

The implementation must decide whether to add an explicit qualification schema version or rely on the existing \`model_version\` plus a separately versioned qualification contract. It must not overload \`model_version\` to mean schema version.

Conditional schema/semantic requirements:
- Model A requires CISD but not sweep/Displacement/FVG/HTF/MSS.
- Model B requires sweep and CISD.
- C1 requires sweep, CISD, Displacement, FVG and H1 HTF Bias; MSS optional.
- C2 requires all C1 evidence plus accepted MSS role.
- C1/C2 H1 bias direction must match qualification direction.
- C2 accepted MSS direction and accepted transition must match the exact H1 bias projection.
- \`mss_event_id\` must resolve to \`MSS_ROLE_ACCEPTED\`, not candidate.
- QUALIFIED decisions require all mandatory refs and no unresolved eligibility blocker.
- REJECTED/INVALID decisions require reason codes.
- PENDING requires explicit unresolved prerequisites and cannot conceal a known failure.
- evaluation/cutoff/availability times obey the point-in-time ordering rules.
- all evidence shares compatible parent setup, instrument, direction, timeframe role, source and replay lineage.

Schema additions must not mutate old record semantics or break the existing root \`oneOf\` branch.

## 9. Required deterministic tests

### Model evidence matrix
- Model A qualified without sweep/Displacement/FVG/HTF/MSS.
- Model A does not gain an HTF requirement.
- Model B requires sweep+CISD but no H1 gate.
- C1 requires Model B evidence, Displacement, FVG and aligned H1 bias.
- C1 succeeds without MSS.
- C2 fails without accepted MSS.
- C2 fails with MSS candidate only.
- C2 fails with raw break or non-protected Swing break.
- C2 fails with H4 MSS or mismatched timeframe/source lineage.
- C2 fails when MSS direction differs from setup.
- C2 fails when MSS accepted transition differs from the H1 bias projection.
- C2 succeeds only with exact accepted H1 MSS and transition/bias linkage.
- C1 optional MSS, when supplied, must be accepted and correctly linked.

### Point-in-time and immutability
- Evidence available exactly at cutoff and just after cutoff.
- Qualification evaluation time before evidence availability rejected.
- Decision availability before evaluation completion rejected.
- Later H1 update cannot rewrite earlier C1/C2 decision.
- Late MSS cannot retroactively qualify C2.
- Corrected source revision invalidates only actual dependent qualification.
- Corrected replay creates distinct qualification identity and lineage.
- Same qualification ID with changed content is immutable-key conflict.
- Same inputs/cutoff/policy/model/config produce deterministic decision and identity.
- Legacy ModelQualification records remain schema-readable without invented fields.

## 10. Explicit exclusions

This contract does NOT:
- change the Model A/B/C1/C2 predicates already decided;
- make MSS mandatory for C1;
- allow C2 to use MSS candidate or H4 MSS;
- add HTF gates to Model A/B;
- introduce H4 veto or synthetic MTF voting;
- decide FVG mitigation semantics or open strategy thresholds;
- define numeric freshness TTLs;
- add a duplicate qualification event family;
- authorize risk, entries, orders, live trading or AutoTrading;
- change \`main\`.

## 11. Acceptance status

- GAP-09: RESOLVED AT CONTRACT LEVEL — existing ModelQualification root record retained; C1/C2 evidence and H1/MSS linkage defined.
- Existing root record compatibility: PRESERVED BY DESIGN / SCHEMA TEST PENDING.
- Exact schema extension: NOT IMPLEMENTED.
- Qualification identity/hash recipe: REQUIREMENTS DEFINED / NOT IMPLEMENTED.
- ModelQualification typed-reference registry and dependency integration: NOT IMPLEMENTED.
- C1/C2 semantic validator: NOT IMPLEMENTED.
- Deterministic fixtures: NOT IMPLEMENTED.
- Local Windows execution: NOT PERFORMED.
- \`main\`: UNCHANGED.
- Live trading authorization: NOT GRANTED.
