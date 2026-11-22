# RP-07 Phase 5A-2e — Evidence and Traceability Reconciliation

- Decision Record ID: \`QF-CISD-RP07-PHASE-5A2E-EVIDENCE-RECONCILIATION-001\`
- Version: 0.1.0
- Status: CONTRACT AUDIT RECONCILED / FOLLOW-ON DECISIONS RECORDED / IMPLEMENTATION GAPS REMAIN
- Branch: \`assistant/direct-development\`
- Date: 2026-11-22
- Dependencies: Phase 5A invariant traceability matrix; Phase 5A-2 audit; Phase 5A-2a through 5A-2d contracts; RP-01 through RP-06 canonical decision records

## 1. Purpose

This record closes the Phase 5A-2 contract-design audit by reconciling the original 12 evidence gaps against the immutable registry, dataset, source-admission and validation-context contracts.

It also repairs traceability-matrix identity defects found during review and records which questions are contractually decided, which are intentionally deferred, and which still block specialist implementation.

This is a documentation/contract reconciliation only. It does not claim that the new contracts have machine-readable schemas, runtime resolvers, specialist validators or Windows test evidence.

## 2. Contract package baseline

The following contracts now exist on \`assistant/direct-development\`:

| Subphase | Artifact | Contract boundary | Current implementation state |
|---|---|---|---|
| 5A-2a | \`RP07_PHASE_5A2A_IMMUTABLE_REGISTRY_ARTIFACT_CONTRACTS.md\` | Immutable Calendar, Instrument Specification and Policy registry artifacts; JCS/hash and exact resolution rules. | Contract proposed; schemas/resolver not implemented. |
| 5A-2b | \`RP07_PHASE_5A2B_DATASET_MANIFEST_AND_SOURCE_COVERAGE_CONTRACT.md\` | Dataset Manifest, exact coverage scopes, expected slots, revision index, coverage ledger, completeness and corrected lineage. | Contract proposed; schemas/generator/evaluator not implemented. |
| 5A-2c | \`RP07_PHASE_5A2C_SOURCE_ADMISSION_AND_FINALITY_CONTRACT.md\` | Raw observations, receipt provenance, bar closure, source finality, revision identity, synchronization and admission decisions. | Contract proposed; provider profiles/schemas/validator not implemented. |
| 5A-2d | \`RP07_PHASE_5A2D_VALIDATION_CONTEXT_RESOLVER_CONTRACT.md\` | Deterministic immutable context construction and exact registry/dataset/source/policy/cutoff/lineage resolution for specialists. | Contract proposed; schemas/resolver not implemented. |
| 5A-2e | This record plus corrected traceability matrix. | Reconcile evidence gaps, correct matrix identifiers/pointers and establish next implementation gates. | Documentation reconciliation only. |

These contracts are source-neutral. No broker, provider, calendar publisher, source trust ranking, storage backend, numeric finality delay, freshness TTL or execution property has been invented.

## 3. Reconciliation of the original 12 evidence gaps

| Gap | Original question | Reconciled disposition | Contract / remaining work |
|---|---|---|---|
| GAP-01 | How is a source candle authoritatively known to be closed/final? | CONTRACT DEFINED / SOURCE PROFILE EVIDENCE PENDING | 5A-2c separates market-bar closure from provider finality and defines evidence classes. Provider-specific capability profiles and tests remain pending. |
| GAP-02 | Can calendar ID/version resolve to immutable sessions, holidays and DST? | CONTRACT DEFINED / AUTHORITATIVE CALENDAR SOURCE PENDING | 5A-2a defines immutable Calendar artifact and pinned timezone rules; 5A-2b defines deterministic expected-slot use. Actual broker/feed calendar artifacts remain unavailable. |
| GAP-03 | Can historical instrument specifications resolve exact tick size/effective time? | CONTRACT DEFINED / AUTHORITATIVE SOURCE PENDING | 5A-2a defines immutable Instrument Specification artifact and historical resolution. Real source artifacts and resolver implementation remain pending. |
| GAP-04 | Does dataset prove complete source coverage for selector universe? | CONTRACT DEFINED / IMPLEMENTATION PENDING | 5A-2b defines exact manifest, scopes, revision index, expected slots and coverage ledger. Machine implementation and source evidence remain pending. |
| GAP-05 | Are policy references resolvable to immutable content/version/scope? | CONTRACT DEFINED / POLICY BODY SCHEMAS PENDING | 5A-2a defines Policy registry and family separation. Each policy family still needs a machine-executable body schema based only on approved RP decisions. |
| GAP-06 | Are selector candidate sets and typed outcomes auditable? | DETERMINISTIC RECOMPUTATION BASELINE / VALIDATOR PENDING | Recompute candidate sets from a proven-complete immutable dataset and exact policy/context. Do not add selector-result event types now. If later evidence shows an audit fact cannot be reproduced, propose the smallest typed extension separately. |
| GAP-07 | Is ProtectedLevel object resolvable from active_protected_level_id? | OPEN ARCHITECTURE DECISION / RP-04 BLOCKER | The current snapshot ID is not yet proven to resolve to a canonical immutable object. Decide derived deterministic object versus persisted typed record only after examining all RP-04 consumers and correction/epoch semantics. Do not add a new event now. |
| GAP-08 | Is pending protection evaluation persisted or deterministically reconstructable? | OPEN ARCHITECTURE DECISION / RP-04 BLOCKER | Must preserve exact candidates, cutoff, selector policy and incomplete reason without circular initialization. Compare deterministic reconstruction from complete evidence against a dedicated immutable evaluation record; no premature schema addition. |
| GAP-09 | How are C1/C2 qualifications serialized and linked? | PARTIAL / QUALIFICATION CONTRACT PENDING | Preserve legacy \`ModelQualification\` compatibility. Define a dedicated qualification contract only after confirming exact H1 transition, Model B evidence, displacement/FVG and accepted MSS linkage, cutoff, consumer and lineage requirements. |
| GAP-10 | Does replay pin complete dataset content and calendar/timezone scope? | CONTRACT DEFINED / INTEGRATION PENDING | 5A-2b binds exact Dataset Manifest/index/ledger and registry hashes; 5A-2d resolves them. Phase 4D \`ReplayManifest\` integration and schema-level exact references remain to be implemented. |
| GAP-11 | Is actual source receipt auditable beyond a timestamp value? | CONTRACT DEFINED / ADAPTER EVIDENCE PENDING | 5A-2c requires actual acquisition observation, receipt clock provenance and content binding. Existing Phase 4B payloads are not silently changed; new evidence wrappers/schema integration remain pending. |
| GAP-12 | Is source/feed health and synchronization coverage represented per interval? | CONTRACT DEFINED / ADAPTER EVIDENCE PENDING | 5A-2b requires synchronization evidence and per-slot coverage; 5A-2c defines scoped readiness/reconciliation. Actual adapter profiles and synchronization records remain pending. |

### 3.1 Interpretation

"Contract defined" means the required evidence boundary and fail-closed behavior have been decided at the design level. It does not mean the evidence exists for any actual broker/feed, nor that schemas or code can yet enforce the rule.

GAP-07 and GAP-08 remain explicit RP-04 blockers. GAP-09 remains a qualification serialization blocker. They must not be hidden by declaring the Phase 5A-2 audit complete.

## 4. Traceability matrix corrections

The prior matrix contained duplicate invariant identifiers and a malformed JSON Pointer display:

- Swing seven-candle-window row incorrectly reused \`RP01-SRC-007\`; corrected to \`RP01-SWG-006\`.
- Availability-basis row incorrectly reused \`RP01-SRC-007\`; corrected to \`RP01-AVAIL-001\`.
- Correction/dependency row incorrectly reused \`RP01-SRC-008\`; corrected to \`RP01-CORR-001\`.
- Root union pointer display \`# /oneOf\` corrected to the exact JSON Pointer \`#/oneOf\`.

The matrix was re-read after the update. The three corrected IDs are present, the old duplicate row patterns are absent, and a scan of table-row invariant IDs found no duplicates.

This correction changes traceability identifiers only; it does not change any RP-01 semantic rule or JSON Schema.

## 5. Evidence architecture and ownership boundaries

The contract package establishes the following separation:

1. **Registry artifacts (5A-2a):** immutable control-plane Calendar, Instrument Specification and Policy content.
2. **Dataset Manifest (5A-2b):** immutable data-universe statement with exact scope, revision index and coverage ledger.
3. **Source Admission (5A-2c):** immutable observation/receipt/finality/readiness/admission evidence.
4. **Validation Context (5A-2d):** deterministic sealed resolution of all exact inputs for a specialist.
5. **Specialist validators:** recompute RP-01 through RP-06 domain truth using the resolved context.
6. **RP-06:** remains authority for point-in-time eligibility, lifecycle/correction/dependency/replay admission and closure; the resolver does not replace it.

No layer can promote a blocked prerequisite. A valid manifest does not imply complete data; a complete dataset does not imply every candle is admitted; an admitted candle does not imply a Swing; a ready context does not imply a specialist pass.

## 6. Canonical implementation order after this audit

The next work is implementation planning and machine-readable contract integration, not immediate RP-01 coding.

### Gate A — Contract and identifier freeze

- Review the 5A-2a through 5A-2d property names and cross-references together.
- Freeze immutable artifact keys, scope keys, typed references and status vocabularies.
- Confirm no contract silently changes Phase 4B/4D payload semantics or RP-01..RP-06 decisions.
- Resolve exact ProtectedLevel and pending-protection representation (GAP-07/08) before the RP-04 schema is designed.

### Gate B — Canonical hash projections and schemas

Define separate, versioned JCS/SHA-256 projections and known-answer vectors for:
- registry artifacts;
- Dataset Manifest;
- source revision index;
- coverage ledger;
- raw source observations/admission/synchronization records;
- validation context.

Then define closed Draft 2020-12 schemas for these artifacts/records. Preserve the existing legacy root branches and 16-event DomainEventRecord union until a reviewed event-schema extension is explicitly approved.

### Gate C — Deterministic infrastructure

Implement in dependency order:
1. registry artifact validator/resolver;
2. calendar expected-slot generator;
3. source revision index and coverage-ledger verifier;
4. Source Admission and synchronization validator;
5. Dataset Manifest completeness evaluator;
6. Validation Context Resolver;
7. RP-06 admission preflight and closure integration.

All components are read-only during validation and deterministic over immutable inputs.

### Gate D — Specialist contracts and validators

Only after Gates A-C:
1. RP-01 Source & Swing validator and reference model;
2. RP-02 break-reference/structural-break validator;
3. RP-03 directional-authority validator;
4. RP-04 protected-structure validator after GAP-07/08 decisions;
5. RP-05 continuation/BOS/MSS/consumption validator;
6. RP-06 closure validator integration and full end-to-end replay tests.

No RP-01 candidate-universe result may claim completeness without \`DATASET_SCOPE_COMPLETE\` and a \`VALIDATION_CONTEXT_READY\` for the exact scope/cutoff.

## 7. Explicit non-decisions

This reconciliation does NOT:
- choose a specific broker/feed or authoritative source provider;
- create a calendar or instrument specification for a real symbol;
- approve a provider finality rule or numeric grace period;
- add a selector-result event type;
- decide ProtectedLevel derived versus persisted identity;
- decide pending protection event persistence;
- create a C1/C2 qualification schema;
- implement any schema, resolver, adapter or specialist validator;
- claim any new Windows validation result;
- modify \`main\`;
- authorize live trading or AutoTrading.

## 8. Current verified state

- Local Windows Phase 4E tests: 13/13 passed in the user's 2026-11-22 run.
- Local Windows Phase 4E semantic smoke bundle: 6 events, 0 findings, \`SEMANTIC_VALIDATION_PASSED\`.
- Local Windows Phase 4F tests: 21/21 passed in the user's 2026-11-22 run.
- Local Windows Phase 4F identity smoke bundle: 1 event, 0 findings, \`IDENTITY_VALIDATION_PASSED\`.
- Local development branch was clean at commit \`636ecde217481e772a8a6c3c7cc149ead39e2437\` before the subsequent 5A-2c/2d/2e GitHub commits in this work batch.
- 5A-2a through 5A-2d: design contracts authored and GitHub read-back verified; not locally synced as a batch yet.
- 5A-2e matrix correction: GitHub read-back verified; not locally synced as a batch yet.
- JSON Schema remains at 103 definitions and 16 domain event types until an explicit schema integration phase.
- Phase 4E/4F are the only specialist-adjacent runtime validators currently confirmed locally.
- RP-01..RP-06 specialist validators: NOT IMPLEMENTED.
- MQL5 EA compile/Strategy Tester: NOT ESTABLISHED.
- Broker execution/profitability: NOT ESTABLISHED.
- \`main\`: UNCHANGED.
- Live trading authorization: NOT GRANTED.

## 9. Next decision gate

The next work package is **Phase 5B — Contract Freeze and Machine-Readable Evidence Schemas**, preceded by a focused decision record for the unresolved ProtectedLevel and pending-protection representation (GAP-07/08) and a C1/C2 qualification serialization review (GAP-09).

The initial Phase 5B scope should not yet implement a broker-specific MT5 adapter. It should first produce schemas, canonical identity/hash vectors and fixtures that can be validated independently of a live broker connection.



## 10. Follow-on Phase 5B decisions

The initial 5A-2e reconciliation left GAP-07, GAP-08 and GAP-09 open at contract level. Those decisions have since been resolved by the following records on \`assistant/direct-development\`:

- **Phase 5B-1** — \`RP07_PHASE_5B1_PROTECTED_LEVEL_IDENTITY_AND_PENDING_EVALUATION_DECISIONS.md\`
  - GAP-07 resolved: ProtectedLevelId is a typed semantic alias whose value equals the exact source SwingId; the active role is established by the immutable StructuralTransitionSnapshot/protection epoch. No separate ProtectedLevel entity/event is added.
  - GAP-08 resolved: pending/incomplete protection is represented by an appended UNKNOWN StructuralTransitionSnapshot carrying exact break, prior snapshot where present, policy, cutoff and reason. Candidate outcomes are deterministically recomputed from complete immutable context; no new event family is added.
- **Phase 5B-2** — \`RP07_PHASE_5B2_MODEL_QUALIFICATION_AND_C1_C2_EVIDENCE_CONTRACT.md\`
  - GAP-09 resolved: preserve the existing root ModelQualification record; C2's \`mss_event_id\` must resolve to an accepted \`MSS_ROLE_ACCEPTED\` event linked to the exact H1 transition projected by the qualification's H1 bias snapshot.

These decisions close the corresponding architecture questions only. Their schema integration, cross-record semantic enforcement, identity/hash recipes, deterministic fixtures and local Windows execution remain pending. The earlier GAP table above is retained as the 5A-2e snapshot and must be read together with these superseding decision records.
