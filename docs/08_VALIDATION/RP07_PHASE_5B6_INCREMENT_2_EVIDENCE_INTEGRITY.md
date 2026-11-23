# RP-07 Phase 5B6 Increment 2 — Evidence Integrity & Typed Linking

- Status: REVIEW FIX APPLIED / TARGET-WINDOWS REVALIDATION PASSED
- Previous local baseline: 41/41 tests passed on commit 70f26ba3570b3cada311721eca36e5883aa79fbc; this baseline predates the review fix.
- Post-review-fix Windows validation: PASSED, 43/43 tests on repository commit `68dde4aa7bd074a6bb9fa1e9a835bf8c59034004`, generated `2026-11-23T06:50:20.7288415Z`.
- Environment: Windows PowerShell 7.7.0; Python 3.14.7; official local runner; Safe Repository Sync `SYNCED`; working tree `CLEAN`.
- Suite results: `test_rp01_source_swing.py` 27/27 (exit 0); `test_rp01_evidence_integrity.py` 16/16 (exit 0); aggregate `43/43`.
- Final marker: `RP01_EVIDENCE_INTEGRITY_REVIEW_FIX_LOCAL_VALIDATION_PASSED`.
- Review correction: SynchronizationRecordReference is identifier-only in the approved schema; the resolver now performs typed ID resolution without requiring an undeclared content_hash.
- Added regression tests: 2; expected combined suite count after correction: 43 (27 Swing + 16 evidence-integrity).
- Branch: assistant/direct-development
- Baseline commit: 540459e390b49211cba41c7f5407a2affe7dce95
- Scope: RP-01 evidence integrity preflight; no source admission or trading authorization.

## Purpose

Increment 1 established source-admission evidence preflight and deterministic seven-candle Swing geometry. Increment 2 adds a separate integrity layer so the preflight can distinguish a well-formed record from evidence whose exact bytes, content hash, or typed links have not been verified.

## Implemented boundary

The module tools/cisd-validation/rp01_evidence_integrity.py:

1. Accepts typed record envelopes and an explicit raw-payload byte map.
2. Recomputes SHA-256 from the exact bytes for each SourceObservation.raw_payload_ref and compares it with raw_payload_hash. Decoded text is not accepted as a substitute for bytes.
3. Reuses tools/cisd-validation/evidence_hash_contract.py for the existing RFC 8785 JCS / SHA-256 recipes. No second canonicalization implementation is introduced.
4. Verifies content hashes for record types that already have approved recipes.
5. Resolves typed references by record family, identifier, version where present, and content hash where the schema defines one.
6. Checks selected cross-record feed, adapter, instrument, timeframe, bar-key, lineage, and capability-profile scope relationships.
7. Returns deterministic, fail-closed findings for missing, ambiguous, mismatched, malformed, or tampered evidence.

## Important limitations

- This is an integrity and typed-link preflight, not the SOURCE_ADMISSION policy interpreter.
- Policy-body grammar is intentionally not invented. The current schema does not define a closed SOURCE_ADMISSION policy-body grammar.
- Registry artifact content hashes are verified, but this increment does not establish external issuer signatures, authority provenance, or cryptographic registry trust.
- Source-candle revision records are typed linkage targets only; the current hash recipe catalog does not define a SOURCE_CANDLE_REVISION record recipe here.
- JSON Schema validation remains a separate validation layer.
- ValidationContext and DatasetManifest links are checked for the implemented reference families, but this is not the complete Validation Context resolver contract or exhaustive requested-range reconciliation.
- No provider/feed is selected. No provider-specific finality grammar, calendar/timezone resolver, acquisition adapter, MT5 adapter, EA, Strategy Tester, AutoTrading, or live trading authorization is added.
- GAP-01 through GAP-12 remain OPEN until their own evidence requirements are independently closed.

## Test coverage authored

The new unit suite covers valid exact-byte payload hashing, raw-payload tampering, missing and wrong-type payloads, record content-hash tampering and malformed hashes, profile reference resolution, missing/ambiguous references, reference-hash mismatch, scope mismatch, unsupported record types, malformed envelopes, and deterministic finding order.

The original 14 evidence-integrity tests and 27 Swing tests passed on the pre-review-fix baseline (41/41). Two regression tests now cover successful resolution of a schema-conformant identifier-only synchronization reference and fail-closed behavior when its target is absent. The corrected code has now passed the official Windows local runner: 27/27 Swing + 16/16 Evidence Integrity = 43/43, with both suite exit codes 0 and the final review-fix marker. The report was generated at `2026-11-23T06:50:20.7288415Z` on commit `68dde4aa7bd074a6bb9fa1e9a835bf8c59034004`.

## Next

The post-fix Windows gate is complete (43/43). Next, continue the schema-to-implementation inventory for remaining typed references and add coverage only where the approved contracts specify exact semantics. SOURCE_ADMISSION policy-body formalization remains a separate subsequent increment.
