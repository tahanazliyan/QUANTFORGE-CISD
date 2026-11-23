# RP-07 Authority Evidence & Provenance — Contract Proposal

- Document ID: QF-RP07-AUTH-PROPOSAL-001
- Version: 0.1.0
- Status: PROPOSED / NON-NORMATIVE
- Date: 2026-11-23
- Scope: Authority Evidence and Provenance consumer semantics
- Baseline branch: `assistant/direct-development`
- Baseline commit: `634ad0f863a3cfd0b205c6fc302fd1dcbd7b7d85`

## 1. Purpose and status

این سند یک پیشنهاد طراحی است، نه قرارداد مصوب، نه Schema normative و نه مجوز پیاده‌سازی Resolver. هدف این نسخه فقط تثبیت inventory و معنای مستقل سه مصرف‌کننده‌ی فعلی `$defs/Provenance` است. تصمیم‌های رمزنگاری، trust model، identity/hash recipe، scope grammar و resolver در گام‌های بعدی بررسی می‌شوند.

## 2. Verified current schema shape

در `RP07_EVIDENCE_ARTIFACTS.schema.json`، تعریف `$defs/Provenance` این فیلدها را دارد:

- required: `authority_name`, `source_reference`
- optional: `authority_evidence_ref`, `publication_time`, `acquired_at`, `publisher_version`
- `authority_evidence_ref` فعلاً فقط `Identifier` است؛ target family، immutable identity tuple، hash recipe یا verification semantics ندارد.
- `additionalProperties: false`.

همین object در سه محل مصرف می‌شود. اشتراک ساختار JSON به معنی یکسان بودن معنای authority در سه کاربرد نیست.

## 3. Consumer-by-consumer semantics inventory

### 3.1 RegistryArtifactBase.provenance

**Verified structural consumer:** `RegistryArtifactBase.provenance` در artifactهای Registry شامل Calendar، Instrument Specification و Policy.

**Proposed semantic distinction:**
- برای Calendar: شواهد provenance باید ناشر/منبع schedule بازار و مرجعیت آن را پوشش دهد. این authority درباره‌ی ادعای ساعت بازار، session، holiday و exception در scope تقویم است.
- برای Instrument Specification: provenance باید ناشر/منبع specification و اختیار انتشار مشخصات فنی در scope ابزار/venue/feed را پوشش دهد.
- برای Policy: قرارداد Phase 5A-2a صریحاً authority/approval provenance می‌خواهد. نقش approver/authority برای تصویب policy با نقش نویسنده یا منبع محتوای policy یکی فرض نمی‌شود.

**Unresolved:** آیا یک object مشترک با role discriminator کافی است یا consumer-specific provenance subtype لازم است؟ Schema فعلی role discriminator ندارد. این تصمیم باز است.

### 3.2 SourceCapabilityProfile.approval_provenance

**Verified structural consumer:** فیلد `approval_provenance` در `SourceCapabilityProfile` اجباری است و از همان `$defs/Provenance` استفاده می‌کند.

**Proposed semantic meaning:** این Provenance باید مرجع تصویب‌کننده‌ی profile و اختیار او برای approve کردن ادعاهای capability در محدوده‌ی profile را مشخص کند؛ از جمله source feed، adapter/version، applicability scope، timeframeها و capability claims همان نسخه‌ی immutable profile.

**Critical boundary:**
- approval profile، خودش اثبات provider finality نیست.
- finality class مانند `PROVIDER_EXPLICIT_FINALITY` یا `APPROVED_ADAPTER_RULE`، هویت/اختیار approver را اثبات نمی‌کند.
- project-internal technical decision delegation به‌تنهایی credential یا trust proof برای publisher خارجی نیست.

**Unresolved:** Phase 5A-2c هنوز grammar کامل immutable profile و semantics approval provenance را در implementation sequence به‌عنوان کار لازم فهرست می‌کند. نقش approver، مجاز بودن delegation، approval validity interval و revocation هنوز باید formalize شوند.

### 3.3 DatasetManifest.provenance

**Verified structural consumer:** `DatasetManifest.provenance` اجباری است و به همان `$defs/Provenance` اشاره می‌کند. Manifest همچنین دارای `source_feed_id`, `source_adapter_id/version`, `evaluation_cutoff`, registry references، lineage و `content_hash` مستقل است.

**Proposed semantic meaning:** provenance باید producer/creator و منشأ داده/انتشار را برای همان manifest و dataset lineage روشن کند؛ authority evidence باید هر ادعای مشخص درباره‌ی publisher/producer را در scope مرتبط پشتیبانی کند.

**Critical boundary:**
- Manifest content hash فقط identity/integrity محتوای تحت recipe را ثابت می‌کند.
- hash به‌تنهایی publisher authority، حقیقت coverage، source finality یا observed receipt را ثابت نمی‌کند.
- provenance manifest نباید جایگزین source observation، receipt evidence، source capability approval یا registry artifact provenance شود.

**Unresolved:** آیا producer authority و upstream source publisher authority در یک Provenance record یا دو رابطه‌ی جداگانه مدل شوند؟ Schema فعلی فقط یک object مشترک و عمومی را نشان می‌دهد و این تفکیک را روشن نمی‌کند.

## 4. Related but distinct provenance domain: timezone database publisher

Phase 5A-2a الزام می‌کند Calendar، IANA timezone، tzdb release، exact tzdb artifact/hash و resolver version را pin کند. همچنین تصریح می‌کند که timezone database مرجع civil timezone/DST rules است، نه مرجع trading sessions یا holidayهای بازار.

بنابراین پیشنهاد می‌شود:
- provenance ناشر tzdb به artifact/package دقیق timezone data متصل باشد؛
- provenance ناشر تقویم بازار مستقل بماند؛
- hash tzdb فقط byte identity را اثبات کند، نه publisher authenticity؛
- trust و acquisition evidence هر دو domain جداگانه قابل ارزیابی باشند.

این بخش فعلاً inventory وابستگی است و مصرف‌کننده‌ی چهارم `$defs/Provenance` در Schema فعلی تلقی نمی‌شود.

## 5. Cross-consumer invariants proposed

1. `authority_name` یک label توصیفی است، نه trust anchor.
2. `source_reference` به‌تنهایی authenticity یا authorization را اثبات نمی‌کند.
3. یک authority proof فقط در role و scope ارزیابی‌شده قابل استفاده است؛ cross-role reuse ضمنی ممنوع.
4. Signature validity، issuer authorization، delegation validity و claim applicability چهار پرسش جدا هستند.
5. Effective validity با publication/acquisition/availability/knowledge time یکی نیست.
6. هر assessment باید trust basis/version و evaluation cutoff خود را مشخص کند.
7. نامعلوم، مبهم، دیررس، خارج از scope یا revoked باید fail-closed شود.
8. هیچ existing reference family نباید بدون قرارداد صریح به AuthorityEvidence target تبدیل شود.

## 6. Decisions deliberately left open

- AuthorityEvidence target family و immutable identity.
- Canonicalization/hash recipe و known-answer vectors.
- Signature envelope/cryptographic suite؛ W3C VC، JWS و RFC 3161 صرفاً candidate references هستند، نه adoption.
- Trust anchor distribution and governance.
- Role/claim vocabulary و scope grammar.
- Delegation, key rotation, suspension, revocation/status model.
- Exact point-in-time fields and knowledge-time reconstruction.
- Shared Provenance versus consumer-specific subtypes.
- Producer versus upstream publisher provenance for DatasetManifest.
- Timezone-data publisher evidence representation.
- Backward compatibility/migration for existing opaque identifiers.

## 7. Evidence basis

- `RP07_EVIDENCE_ARTIFACTS.schema.json`: `$defs/Provenance`, `RegistryArtifactBase`, `SourceCapabilityProfile`, `DatasetManifest`, `CalendarTimezone`.
- `RP07_PHASE_5A2A_IMMUTABLE_REGISTRY_ARTIFACT_CONTRACTS.md`: §§4.1–4.4, 6.1 and policy provenance.
- `RP07_PHASE_5A2B_DATASET_MANIFEST_AND_SOURCE_COVERAGE_CONTRACT.md`: manifest provenance, hash boundary and coverage evidence.
- `RP07_PHASE_5A2C_SOURCE_ADMISSION_AND_FINALITY_CONTRACT.md`: §§13–15, especially immutable Source Capability Profile approval provenance.

## 8. Current disposition

- Step 1.1 consumer semantics inventory: COMPLETE as a source-level inventory and proposed semantic separation.
- This does not freeze the Authority contract or approve a target family.
- Steps 1.2–1.10 remain OPEN.
- No Schema, resolver, hash recipe or cryptographic implementation changed.
- GAP-01 through GAP-12 remain OPEN.
