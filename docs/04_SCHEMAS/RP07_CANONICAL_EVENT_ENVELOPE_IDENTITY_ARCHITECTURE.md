# RP-07 — Canonical Event Envelope & Identity Architecture

- Record ID: QF-CISD-RP07-CANONICAL-ENVELOPE-IDENTITY-001
- Version: 0.1.0
- Status: ARCHITECTURE DECIDED / FIELD-LEVEL SCHEMA SPECIFICATION PENDING
- Package: RP-07 — Schema & Invariant Engineering
- Branch: assistant/direct-development
- Date: 2026-11-21
- Normative semantic dependencies: RP-01 through RP-06
- Parent audit: `docs/04_SCHEMAS/RP07_SCHEMA_GAP_ANALYSIS.md`

## 1. Purpose

Define one stable persistence envelope for immutable QUANTFORGE-CISD domain events while preserving distinct payload contracts for source evidence, structural evidence, semantic roles, state snapshots, lifecycle facts, freshness assessments, consumer decisions, corrections and replay records.

This architecture resolves the shared event identity, event discrimination, schema/contract version separation, provenance, availability and replay-lineage boundaries. It does not yet define every payload field or implement the JSON Schema.

## 2. Normative design decisions

### RP07-ENV-D1 — Envelope/payload separation

Every persisted domain event uses a two-part structure:

- `envelope`: common identity, type, serialization, producer, temporal availability and lineage metadata;
- `payload`: event-family-specific immutable content.

The envelope MUST NOT duplicate or reinterpret the domain predicate in the payload. A StructuralBreakEvent, BOS role, MSS role, StructuralTransitionSnapshot and FreshnessAssessment use the same envelope architecture but distinct payload definitions.

A payload MUST NOT be accepted under a different `event_type` merely because its fields happen to overlap.

### RP07-ENV-D2 — Stable identity versus serialization version

The following are independent:

- `event_id`: identity of one immutable semantic event occurrence;
- `event_type`: canonical event-family discriminator;
- `schema_version`: serialization contract version used for this persisted representation;
- `semantic_contract_version`: version of the semantic contract that defines the event predicate/meaning;
- `policy_refs`: exact versioned policies that materially participate in producing the event.

A schema-only compatible representation change MUST NOT, by itself, create a new semantic event identity. A change to semantic meaning, source revision, dependency identity, policy decision, or replay lineage that changes the event occurrence MUST produce a distinct identity under the identity recipe.

### RP07-ENV-D3 — Immutable event identity and deterministic idempotency

The producer MUST derive event identity from a versioned canonical identity projection, not from the entire serialized envelope and not from delivery-attempt metadata.

The identity projection MUST include, as applicable:

1. identity-recipe version and event type;
2. canonical instrument and timeframe/stream identity where relevant;
3. exact source observation/revision IDs and source lineage;
4. exact semantic role and domain object identities;
5. exact dependency identities that determine the event;
6. semantic contract version and materially relevant policy versions;
7. evaluation cutoff where the event is a cutoff-specific assessment;
8. replay/dataset lineage identity.

It MUST exclude non-semantic or retry-varying metadata, including recorded-at time, delivery attempt, transport message ID, processing host, retry count and schema serialization version.

The canonical identity projection is serialized using RFC 8785 JSON Canonicalization Scheme (JCS), encoded as UTF-8, and hashed with SHA-256. The persisted ID uses a family-specific readable prefix plus the full lowercase hexadecimal digest. The prefix is descriptive only; the digest is the identity material. Identity-recipe version is included in the canonical projection and is immutable for that recipe.

No implementation may silently change canonicalization or identity inputs. A new recipe version is required for a deliberate identity algorithm change, with migration/compatibility handling documented before adoption.

### RP07-ENV-D4 — Source identity is not derived event identity

Source observation/revision IDs are created by the source-evidence ingestion identity contract. Derived Swing, break, transition, role, lifecycle and qualification events reference those source IDs; they do not replace them.

A correction creates a new source revision/correction fact and affected derived events in the corrected lineage. It MUST NOT reuse the old derived event ID for changed semantic content or rewrite the original event.

### RP07-ENV-D5 — Explicit type discrimination

`event_type` is a required, stable, case-sensitive discriminator. It is not inferred from payload shape, file name, producer, or a free-form description.

The root schema MUST validate the pairing of `envelope.event_type` and the corresponding payload schema using explicit discriminator branches (for example, `oneOf` branches with `const` values).

Unknown event types MUST fail closed in a validator version that does not recognize them. Forward compatibility is handled by schema/consumer version negotiation, not by accepting unknown semantic events as generic records.

### RP07-ENV-D6 — Availability and event time are distinct

The envelope contains an explicit availability object:

- `availability_time`: earliest defensible time this exact record became available to the relevant system;
- `availability_basis`: one of `OBSERVED_RECEIPT`, `SIMULATED_BAR_CLOSE`, `UNKNOWN`.

The payload owns event-family-specific market times such as event time, candle open/close, pivot time, confirmation time, correction time or evaluation cutoff. These must not be collapsed into a single generic timestamp.

`recorded_at` is system persistence time and MUST NOT be used as a substitute for source receipt or availability time.

Rules:
- `OBSERVED_RECEIPT` requires an observed receipt/availability timestamp and source provenance.
- `SIMULATED_BAR_CLOSE` is an explicitly declared research assumption, never proof of historical receipt.
- `UNKNOWN` cannot satisfy a point-in-time consumer gate.
- no repair or late arrival may backdate availability.

### RP07-ENV-D7 — Versioned contract and policy provenance

Each record MUST identify the semantic contract version used to interpret its payload. Where one event depends on multiple independently versioned policies, `policy_refs` MUST identify each relevant policy by stable policy ID and exact version.

A policy reference is provenance, not a policy copy. Validators must resolve and verify the referenced policy artifact in the selected execution/replay context. Missing or ambiguous required policy references fail closed.

### RP07-ENV-D8 — Replay lineage is first-class

Every derived or evaluated event MUST identify its replay/dataset lineage. Source-ingestion records may use an explicitly declared source-ingestion lineage class.

Replay lineage distinguishes at minimum:
- `AS_KNOWN_AT_TIME`;
- `CORRECTED_DATASET`;
- a separately declared live/forward lineage class.

The replay manifest ID and dataset lineage ID are exact immutable references. An event from one replay lineage cannot silently become an input to another lineage. Corrected replay receives a distinct lineage and consumption ledger.

### RP07-ENV-D9 — Causation and correlation are not dependency substitutes

The envelope may include:
- `causation_event_ids`: immediate causal event references;
- `correlation_id`: grouping identifier for a workflow or evaluation.

These fields are audit/navigation aids. They do not replace typed dependency edges, exact source references, or the RP-06 dependency graph. Cross-record existence, acyclicity and causal ordering remain semantic-validator responsibilities.

### RP07-ENV-D10 — No mutable status field in the envelope

The envelope MUST NOT contain a mutable universal `status` or overloaded `lifecycle_state`.

Lifecycle transitions, freshness assessments, consumer eligibility decisions and purpose-scoped consumption are independent append-only records under RP-06/RP-05. The event payload records the fact as originally emitted; later lifecycle facts do not mutate it.

## 3. Canonical envelope field contract

The following field inventory is the architecture baseline. Exact JSON Schema constraints and final field names are specified in the next RP-07 schema-design work package.

| Field | Required | Meaning |
|---|---:|---|
| `event_id` | Yes | Stable identity of immutable semantic event occurrence |
| `event_type` | Yes | Canonical event-family discriminator |
| `identity_recipe_version` | Yes | Version of canonical identity projection |
| `schema_version` | Yes | Exact serialization schema version |
| `semantic_contract_id` | Yes | Stable semantic contract identifier |
| `semantic_contract_version` | Yes | Exact semantic contract version |
| `policy_refs` | Conditional | Exact IDs/versions of materially used policies |
| `producer_id` | Yes | Stable producer component identity |
| `producer_version` | Yes | Exact producer build/version identity |
| `recorded_at` | Yes | System persistence timestamp |
| `availability_time` | Yes | Defensible availability timestamp or null only when basis is UNKNOWN |
| `availability_basis` | Yes | OBSERVED_RECEIPT / SIMULATED_BAR_CLOSE / UNKNOWN |
| `source_lineage_id` | Conditional | Exact source/feed lineage |
| `dataset_lineage_id` | Yes for derived records | Exact immutable dataset lineage |
| `replay_manifest_id` | Required for replay-derived records | Exact immutable replay manifest |
| `causation_event_ids` | Optional | Immediate causal event IDs |
| `correlation_id` | Optional | Workflow/evaluation correlation only |

The envelope deliberately does not require a generic `event_time`: market/event time semantics vary by event family and belong in the typed payload. Each payload contract declares its own required temporal fields.

## 4. Canonical structural shape

Illustrative shape only; this is not a finalized JSON Schema or a valid production event fixture.

```json
{
  "envelope": {
    "event_id": "structural-break:sha256:<full-digest>",
    "event_type": "STRUCTURAL_BREAK",
    "identity_recipe_version": "1.0.0",
    "schema_version": "1.0.0",
    "semantic_contract_id": "QF-CISD-STRUCTURAL-BREAK-001",
    "semantic_contract_version": "0.3.0",
    "policy_refs": [
      {
        "policy_id": "break_reference_selection_policy",
        "policy_version": "1.0.0"
      }
    ],
    "producer_id": "quantforge.structural_engine",
    "producer_version": "0.1.0",
    "recorded_at": "2026-11-21T00:00:00Z",
    "availability_time": "2026-11-21T00:00:00Z",
    "availability_basis": "OBSERVED_RECEIPT",
    "source_lineage_id": "source-lineage:<immutable-id>",
    "dataset_lineage_id": "dataset-lineage:<immutable-id>",
    "replay_manifest_id": "replay:<immutable-id>",
    "causation_event_ids": [],
    "correlation_id": "evaluation:<immutable-id>"
  },
  "payload": {
    "structural_break_event_id": "structural-break:sha256:<full-digest>",
    "source_candle_revision_id": "candle-revision:<immutable-id>",
    "selected_swing_id": "swing:<immutable-id>"
  }
}
```

The example omits domain-required payload fields intentionally. It demonstrates only the wrapper boundary and must not be treated as an accepted StructuralBreakEvent instance.

## 5. Event-family discriminator registry

The following names are the proposed canonical discriminator registry. Names are stable identifiers, not a claim that each payload schema has already been implemented.

| Event family | Canonical `event_type` |
|---|---|
| Source candle revision | `SOURCE_CANDLE_REVISION` |
| Source correction | `SOURCE_CORRECTION` |
| Swing confirmation | `SWING_CONFIRMATION` |
| Structural break | `STRUCTURAL_BREAK` |
| Structural transition snapshot | `STRUCTURAL_TRANSITION_SNAPSHOT` |
| BOS role | `BOS_ROLE` |
| MSS candidate | `MSS_CANDIDATE` |
| Accepted MSS role | `MSS_ROLE_ACCEPTED` |
| Consumption | `CONSUMPTION_RECORDED` |
| Lifecycle transition | `LIFECYCLE_TRANSITION` |
| Freshness assessment | `FRESHNESS_ASSESSMENT` |
| Consumer eligibility | `CONSUMER_ELIGIBILITY_DECISION` |
| Dependency edge | `DEPENDENCY_EDGE_RECORDED` |
| Invalidation | `INVALIDATION_RECORDED` |
| Re-evaluation | `REEVALUATION_RECORDED` |
| Replay manifest | `REPLAY_MANIFEST` |
| Source health | `SOURCE_HEALTH_ASSESSMENT` |
| Source recovery | `SOURCE_RECOVERY_RECONCILIATION` |

Existing CISD event families retain their own established type identifiers during the compatibility mapping. Their discriminator names must be inventoried from the current schema before the root union is changed; no guessed rename is permitted.

## 6. Identity construction and collision controls

### 6.1 Identity projection

The implementation constructs a purpose-specific canonical object containing only the fields that determine the semantic occurrence. It MUST NOT hash the full envelope because recorded-at, schema version and delivery metadata may change without changing the event itself.

### 6.2 Canonicalization

- Use RFC 8785 JCS for deterministic JSON canonicalization.
- Reject duplicate JSON object member names before canonicalization.
- Reject non-finite numeric values.
- Represent exact price/tick identity using the canonical decimal/tick representation defined by the source/instrument contract; do not depend on platform-specific binary floating-point stringification.
- Hash UTF-8 canonical bytes with SHA-256.
- Persist the full 256-bit digest; truncated digests are not accepted as the canonical identity.

### 6.3 Collision and duplicate handling

A repeated delivery with the same identity projection yields the same event ID and is idempotent. If the same ID is observed with a different canonical identity projection or materially different immutable payload, the record is quarantined as an identity conflict; last-write-wins is prohibited.

A cryptographic hash collision is not treated as impossible. Persist enough canonical identity material or its independently verifiable digest to detect a same-ID/different-projection conflict.

### 6.4 Identity recipe evolution

A new identity recipe version cannot be introduced by silently changing an implementation. It requires:
- a new recipe version;
- documented old/new projection differences;
- compatibility behavior for stored events;
- replay determinism tests;
- no mutation of historical IDs.

## 7. Schema composition and compatibility rules

1. Keep JSON Schema Draft 2020-12.
2. Define a reusable `EventEnvelope` and a root discriminated union of typed event wrappers.
3. Each union branch binds one `event_type` constant to exactly one payload definition.
4. Apply object closure at the final composed boundary. Use Draft 2020-12 composition correctly; test `unevaluatedProperties` behavior where `$ref`/`allOf` composition is used.
5. Do not widen the existing setup `Direction` enum to represent structural `UNKNOWN`, `NEUTRAL` or `CONFLICTED`. Introduce separate domain types.
6. Preserve existing CISD payload definitions through an explicit adapter or versioned legacy branch. Do not wrap old persisted records and claim they were originally emitted with metadata that was never observed.
7. Schema version identifies serialization shape only. Semantic contract and policy versions remain explicit.
8. Unknown event types fail closed; a consumer may accept a newer schema only through an explicit compatibility declaration.

## 8. Validation responsibility split

### JSON Schema layer

Validate:
- required envelope and payload fields;
- primitive types, enums, patterns and local bounds;
- exact event-type/payload branch pairing;
- required/forbidden local fields;
- basic array uniqueness and object shape;
- schema dialect and references.

### Semantic invariant validator

Validate:
- event ID recomputation and identity conflict detection;
- source/policy/contract/replay reference existence and exact version resolution;
- timestamp parsing, UTC normalization and temporal ordering;
- availability-basis rules and cutoff eligibility;
- symbol/timeframe/source/replay lineage consistency;
- dependency graph existence, acyclicity and affected-descendant closure;
- exact StructuralTransitionSnapshot references in HTF projections;
- BOS/MSS role predicates and source-break deduplication;
- purpose/epoch consumption uniqueness;
- correction immutability and as-known/corrected replay isolation;
- deterministic replay and retry idempotency.

Schema validity is necessary but never sufficient for semantic validity or consumer eligibility.

## 9. Migration sequence

1. Freeze the current legacy schema and inventory all existing root event branches and consumers.
2. Add common primitive definitions and domain-specific enums without altering existing definitions.
3. Add EventEnvelope and wrapper definitions.
4. Add one typed event family at a time, starting with source evidence and Swing.
5. Add structural records and roles under RP-02 through RP-05.
6. Add lifecycle/freshness/eligibility/correction/replay records under RP-06.
7. Add the new root union and explicit legacy compatibility branch.
8. Add invariant IDs and positive/negative fixtures.
9. Validate against the Draft 2020-12 meta-schema and run semantic validator tests.
10. Publish a migration matrix for stored events and downstream consumers before any production adoption.

## 10. Acceptance and status

- Envelope/payload boundary: DECIDED.
- Event type versus event identity: DECIDED.
- Schema version versus semantic contract/policy version: DECIDED.
- Deterministic identity approach: DECIDED as architecture; exact recipe 1.0.0 projection specified in RP-07 Phase 4F; implementation pending.
- Availability basis and replay lineage placement: DECIDED.
- Causation/correlation versus dependency graph: DECIDED.
- Mutable universal status prohibited: DECIDED.
- Exact field-level JSON Schema: NOT_IMPLEMENTED.
- Existing CISD discriminator compatibility inventory: PENDING.
- Identity implementation and collision fixtures: NOT_IMPLEMENTED.
- JSON Schema validation: NOT_EXECUTED.
- Semantic validator: NOT_IMPLEMENTED.
- Independent review: NOT_COMPLETED.
- Local Windows execution: NOT_EXECUTED.
- Strategy approval: NOT_GRANTED.
- Live authorization: NOT_GRANTED.
