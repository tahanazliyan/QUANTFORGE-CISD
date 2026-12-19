# RP-07 Phase 5B-4B — Source Event Bundle and Contract Artifact Resolution Decisions

- Decision Record ID: QF-CISD-RP07-PHASE-5B4B-BUNDLE-CONTRACT-RESOLUTION-001
- Version: 0.1.0
- Status: ADDITIVE TRANSPORT CONTRACT FROZEN
- Branch: assistant/direct-development
- Date: 2026-11-22
- Dependency: Phase 5B-3A cross-contract freeze; Phase 5B-4A resolver design

## 1. Problem statement

Phase 5B-3 already defines two references that cannot be independently resolved from the Phase 5B-3 evidence schema alone:

1. ValidationContextRequest.source_event_bundle_refs identifies a bundle by bundle_id, bundle_version and content_hash, but no immutable bundle envelope or hash recipe was supplied.
2. ContractReference identifies contract_id, contract_version and content_hash, but no immutable contract artifact family or resolved component representation was supplied.

Without resolving these references, a Validation Context must not claim READY. This addendum closes the transport-level evidence gap without adding DomainEventRecord families or changing the eleven Phase 5B-3 record hash recipes.

## 2. Decision B4B-D1 — Source Event Bundle is a transport-level immutable envelope

The version-1.0.0 Cross-Record input bundle itself is the single Source Event Bundle addressed by source_event_bundle_refs.

The bundle's source-event content projection includes exactly these top-level arrays:
- domain_events
- cisd_events
- sweep_events
- displacement_evidence
- fvg_events
- htf_bias_snapshots

The arrays are sorted independently by their canonical stable identity before hashing:
- DomainEventRecord: envelope.event_id;
- CISDEvent: event_id;
- SweepEvent: sweep_id;
- DisplacementEvidence: evidence_id;
- FVGEvent: fvg_id;
- HTFBiasSnapshot: snapshot_id.

The source-event bundle hash projection is:
- hash_recipe_version: 1.0.0
- record_type: SOURCE_EVENT_BUNDLE
- bundle: object containing bundle_id, bundle_version and the six canonical arrays above.

The digest is SHA-256 over RFC 8785/JCS bytes from the existing pinned rfc8785 implementation. The projection excludes generated_at, all non-event evidence collections, local paths, machine identity and transport order. It does not alter Phase 4F event identity or any Phase 5B-3 evidence content hash.

For this resolver bundle version, exactly one source_event_bundle_ref is supported. It must match the top-level bundle_id, bundle_version and recomputed source-event bundle content hash. Zero references is allowed only for a request that explicitly declares no source event bundle dependency; more than one is UNSUPPORTED_BUNDLE_COMPOSITION and blocks readiness. Future multi-bundle composition requires a separately versioned transport contract.

The six source-event arrays are closed, required top-level collections. Their records are individually validated against the existing primary event schema. The resolver must not infer a source-event bundle from arbitrary arrays if the declared reference is absent or mismatched.

## 3. Decision B4B-D2 — Strategy root records remain separate from DomainEventRecord

CISDEvent, SweepEvent, DisplacementEvidence, FVGEvent and HTFBiasSnapshot remain their existing root-level record families in CISD_EVENT_CONTRACTS.schema.json. They are not converted into DomainEventRecord events, and no new event union branch is added.

The resolver indexes each root family by its exact family and stable identifier. A referenced root record must resolve uniquely. Because these legacy root families do not currently carry their own content_hash, their exact bytes are transitively bound by the Source Event Bundle JCS/SHA-256 digest. They are not individually represented as Phase 5B-3 evidence-hash records.

## 4. Decision B4B-D3 — ContractArtifact is a transport control-plane artifact

The input bundle adds a closed contract_artifacts array. Each ContractArtifact contains:
- contract_id
- contract_version
- content_format (MARKDOWN, JSON or TEXT)
- content_utf8
- content_hash

content_hash is SHA-256 over the exact UTF-8 bytes of content_utf8. No newline conversion, Unicode normalization, whitespace rewriting or Markdown reformatting is allowed. The resolver strictly validates UTF-8 and recomputes the digest. For JSON content_format, duplicate JSON object members and non-finite numbers are rejected.

The immutable key is (contract_id, contract_version). Repeated identical records are idempotent; different content/hash under the same key is IMMUTABLE_KEY_CONFLICT. A ContractReference resolves only when ID, version and content_hash all match exactly.

ContractArtifact is transport/control-plane evidence. It is not a market DomainEvent, RegistryArtifact, PolicyArtifact or Phase 5B-3 hashed evidence family. It does not change the existing event union or the eleven frozen evidence recipes.

## 5. Decision B4B-D4 — Context component resolution supports ContractReference

The existing RP07_EVIDENCE_ARTIFACTS.schema.json ContractReference definition is added as an allowed alternative under ContextComponentReference.

For every required_contract_ref in ValidationContextRequest:
- exactly one ContractArtifact must resolve by contract_id/version/hash;
- the sealed ValidationContext must include a RESOLVED ComponentResolution whose resolved_ref is the exact ContractReference;
- duplicate component IDs, missing artifacts, hash mismatch or unsupported content format block context readiness.

The resolver does not interpret the meaning of contract text. It verifies exact artifact identity and content integrity. Contract semantic approval/version governance remains outside this resolver.

## 6. Hash and schema compatibility

- Phase 4F event identity remains unchanged.
- The eleven Phase 5B-3 evidence hash recipes remain unchanged.
- Source Event Bundle uses a separate transport recipe named SOURCE_EVENT_BUNDLE version 1.0.0.
- ContractArtifact uses exact raw UTF-8 SHA-256, not JCS object projection.
- Existing legacy root records remain schema-compatible.
- The evidence schema change is additive: ContextComponentReference gains ContractReference as one additional oneOf alternative.

## 7. Required adversarial tests

- Source Event Bundle hash known-answer vector.
- Shuffled source-event collection order yields the same bundle hash.
- Changed event/root record content changes the bundle hash.
- Changed generated_at or unrelated evidence collection does not change the source-event bundle hash.
- Wrong bundle ID/version/hash blocks context readiness.
- More than one declared source-event bundle reference is blocked in transport v1.
- ContractArtifact exact ID/version/hash resolves.
- Same contract key with conflicting content is rejected.
- Unicode content is hashed as exact UTF-8; no normalization is performed.
- Invalid UTF-8, duplicate JSON members for JSON format and non-finite JSON values are rejected.
- Required ContractReference without a matching artifact cannot be marked RESOLVED.
- A context claiming READY while either bundle or contract resolution is blocked fails closed.

## 8. Disposition

This additive transport contract is frozen for Phase 5B-4 implementation. It introduces no live trading authority and no specialist pass. Implementation remains on assistant/direct-development; main remains untouched.
