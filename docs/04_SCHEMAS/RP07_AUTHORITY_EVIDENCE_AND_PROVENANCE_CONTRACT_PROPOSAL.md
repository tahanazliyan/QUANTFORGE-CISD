# RP-07 Authority Evidence & Provenance — Contract Proposal

- Document ID: QF-RP07-AUTH-PROPOSAL-001
- Version: 0.4.0
- Status: PROPOSED / NON-NORMATIVE
- Date: 2026-11-23
- Scope: Authority Evidence and Provenance consumer semantics
- Baseline branch: `assistant/direct-development`
- Baseline commit for current source inspection: `eecdd08b73b7802f29fdeebd9e5767ffb6a9eb86`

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


## 9. Step 1.2 — Integrity, authenticity and proof-of-existence (PROPOSED)

سه محور مستقل‌اند و هیچ‌کدام جای دیگری را نمی‌گیرد:

1. **Content integrity:** تطبیق بایت/محتوای هدف با digest تحت hash recipe مشخص. نتیجه‌ی integrity به‌تنهایی ناشر، هویت، اختیار، زمان انتشار یا حقیقت ادعا را ثابت نمی‌کند.
2. **Authenticity / signature verification:** بررسی امضا و اتصال کلید به هویت ادعاشده. اعتبار رمزنگاری امضا به‌تنهایی اختیار issuer برای claim، artifact family یا scope موردنظر را ثابت نمی‌کند.
3. **Proof-of-existence:** اثبات اینکه digest/محتوای دقیق حداکثر تا زمان مشخص وجود داشته است. Timestamp به‌تنهایی زمان انتشار اصلی، ناشر، اختیار یا صحت محتوا را ثابت نمی‌کند.

خروجی‌های مستقل پیشنهادی و هنوز غیرنهایی:
- Integrity: `MATCHED / MISMATCHED / UNVERIFIABLE`
- Signature: `VALID / INVALID / UNAVAILABLE / UNSUPPORTED`
- Identity binding: `ESTABLISHED / NOT_ESTABLISHED / CONFLICTED`
- Issuer authorization: `AUTHORIZED / UNAUTHORIZED / INDETERMINATE`
- Proof-of-existence: `ESTABLISHED / NOT_ESTABLISHED / INDETERMINATE`

امضا باید محتوای دقیق یا digest دقیق را bind کند؛ تغییر محتوا پس از امضا verification را نامعتبر می‌کند. Timestamp نیز باید digest دقیق را bind کند. شکست یک محور نباید بدون دلیل محورهای مستقل را بازنویسی کند؛ اما مدرک ناموجود، مبهم، خارج از scope یا غیرقابل‌راستی‌آزمایی حق پشتیبانی از claim را ندارد.

## 10. Step 1.3 — Issuer authority, trust, role and scope (PROPOSED)

هویت حقوقی/سازمانی، واحد سازمانی، فرد/سرویس و کلید امضاکننده لایه‌های متمایزند. ناشر، امضاکننده، approver و trust anchor الزاماً یک موجودیت نیستند. `authority_name` صرفاً label توصیفی است و trust anchor محسوب نمی‌شود.

واژگان اولیه‌ی Role برای تحلیل: `PUBLISH`, `APPROVE`, `ATTEST`, `SIGN`, `TIMESTAMP`, `DISTRIBUTE`. این فهرست enum مصوب نیست. `SIGN` به‌تنهایی `PUBLISH` یا `APPROVE` نمی‌دهد و `TIMESTAMP` به معنای تأیید محتوای سند نیست.

Scope باید به‌صورت محدود و صریح به claim/subject و در صورت نیاز artifact family، policy family، source/feed، venue/market، instrument، timeframe، calendar، adapter و validity interval متصل شود. انتقال Role یا Scope میان familyها، wildcard گسترده، transitive trust و conflict resolution ضمنی مجاز فرض نمی‌شوند.

## 11. Step 1.4 — Delegation and key lifecycle (PROPOSED)

زنجیره‌ی مفهومی `Trust Anchor -> Issuer -> Delegated Unit -> Signing Service -> Exact Artifact` فقط وقتی قابل استفاده است که هر پیوند با evidence مستقل پشتیبانی شود. Delegation انتقال هویت نیست.

قواعد پیشنهادی: delegator باید اختیار تفویض همان Role را داشته باشد؛ Role/Scope/validity فرزند نمی‌تواند از والد گسترده‌تر باشد؛ sub-delegation نیازمند اجازه‌ی صریح است؛ هر پیوند باید identity، signature، authority و time status مستقل داشته باشد؛ قطع یا ابهام هر پیوند لازم، زنجیره‌ی مورد استفاده را غیرقابل‌اعتماد می‌کند.

چرخه‌ی کلید شامل provisioning، binding، activation، rotation، suspension، revocation و retirement است. Rotation با revocation یکی نیست. زمان امضا، زمان مؤثر لغو و زمان آگاهی از لغو مستقل‌اند. لغو delegation، key binding، key، organizational identity و سند مشخص، رویدادهای جدا هستند. واژگان وضعیت پیشنهادی `PENDING / ACTIVE / SUSPENDED / REVOKED / RETIRED / UNKNOWN` هنوز enum مصوب نیستند.

## 12. Step 1.5 — Point-in-time semantics (PROPOSED)

زمان‌های issuance، effective validity، publication، acquisition، observation، availability، recording، revocation-effective، revocation-known، evaluation cutoff و assessment time مستقل‌اند. به‌ویژه:
- `published_at != acquired_at`
- `acquired_at != recorded_at`
- `revocation_effective_at != revocation_known_at`

Historical Knowledge View فقط evidence قابل دسترس تا cutoff را می‌پذیرد؛ Retrospective Validity View می‌تواند evidence بعدی را برای ارزیابی مجدد تاریخ به کار گیرد، اما نباید assessment تاریخی را بی‌صدا بازنویسی کند. شرط‌های دقیق، clock provenance، precision، uncertainty و boundary semantics هنوز باید در مراحل بعد freeze شوند.

## 13. Step 1.6 — Timezone publisher provenance (PROPOSED)

چهار نقش جدا نگه داشته می‌شوند: IANA upstream release، distribution/package publisher، acquisition/verification و runtime binding واقعی. ناشر tzdb مرجع ساعات بازار نیست و ناشر Calendar بازار مرجع قواعد civil timezone نیست.

Release ID، distribution artifact، downstream package و runtime TZif data هویت‌های معادل نیستند. Hash فایل اصلی، hash بسته‌ی downstream و هویت داده‌ی واقعاً مصرف‌شده توسط resolver ممکن است متفاوت باشند. نصب package pin‌شده به‌تنهایی اثبات نمی‌کند runtime همان package را مصرف کرده است. در صورت عدم اثبات runtime binding دقیق، تبدیل زمانی باید fail-closed شود. این بخش Source-Neutral باقی می‌ماند؛ هیچ publisher یا artifact format انتخاب نشده است.

## 14. Step 1.7 — Typed target and immutable identity (PROPOSED)

### 14.1 Verified schema inventory

بررسی مستقیم `RP07_EVIDENCE_ARTIFACTS.schema.json` در branch HEAD `eecdd08b73b7802f29fdeebd9e5767ffb6a9eb86` نشان می‌دهد:

- `$defs/Identifier` فقط string غیرخالی با `minLength: 1` است؛ grammar، family یا immutability را تضمین نمی‌کند.
- `RecordReference` فقط `record_type + record_id` دارد؛ version و content hash ندارد.
- `ContractReference` دارای contract ID، version و content hash است.
- `RegistryArtifactReference` دارای artifact family محدود، artifact ID، artifact version و content hash است.
- `SourceEvidenceReference` دارای record family محدود، record ID، hash recipe version و content hash است.
- چند reference اختصاصی دیگر، مانند Dataset Manifest، Coverage Ledger، Source Capability Profile، Validation Context و سایر familyها، projectionهای خاص خود را دارند؛ بنابراین یک tuple واحد را نمی‌توان بدون بررسی contract به همه تعمیم داد.
- `Provenance.authority_evidence_ref`، `CalendarClosure.provenance_ref`، `CalendarArtifactBody.exceptional_closure_evidence_refs[]` و `NonTradingInterval.closure_evidence_ref` همچنان opaque Identifier هستند.
- Schema فعلی standalone target definition برای `AuthorityEvidence`، `AuthorityTrustProfile`، `AuthorityVerificationAssessment` یا یک خانواده‌ی مستقل Delegation Evidence ندارد.
- `CalendarTimezone.tzdb_artifact_hash` یک SHA-256 string است، نه typed reference به artifact یا publisher evidence.

### 14.2 Identity dimensions

برای طراحی آینده، این ابعاد باید از هم جدا بمانند:
- **Target family/type:** تعیین می‌کند کدام قرارداد و resolver اختصاصی بر هدف حاکم است.
- **Stable target identity:** شناسه‌ی منطقی artifact/record در همان family.
- **Immutable version/revision:** نسخه‌ی دقیق هدف؛ هویت پایدار بدون version لزوماً محتوای یکتا را مشخص نمی‌کند.
- **Content digest:** تطبیق محتوای دقیق تحت recipe نسخه‌بندی‌شده؛ digest جایگزین family یا semantic identity نیست.
- **Hash recipe/canonicalization:** باید از قرارداد همان target family بیاید؛ از روی SHA-256 field یا family دیگر حدس زده نمی‌شود.
- **Lineage/provenance:** رابطه‌ی والد/فرزند، منبع و زنجیره‌ی تولید است؛ جایگزین identity نیست.
- **Location/URI:** محل دستیابی یا retrieval است؛ URI mutable یا redirectable هویت immutable محسوب نمی‌شود.
- **Semantic claim/scope:** ادعای مدرک و دامنه‌ی کاربرد آن است؛ با شناسه یا hash یکی نیست.

### 14.3 Candidate reference model (not frozen)

الگوی مفهومی پیشنهادی برای بررسی آتی یک typed reference است که حداقل target family را صریح کند و به قرارداد همان family اجازه دهد exact identity/version و integrity tuple لازم را مطالبه کند. این سند هنوز تصمیم نمی‌گیرد که همه‌ی referenceها باید یک object مشترک داشته باشند یا family-specific reference type حفظ شود؛ همچنین grammar، field names، case/normalization، canonicalization و hash recipe را freeze نمی‌کند.

قاعده‌ی انتخاب: identity key به‌تنهایی برای retrieval/lineage مفید است اما برای pinning immutable content کافی نیست؛ version بدون family مبهم است؛ hash بدون family/semantic target ممکن است بایت‌های یکسان را در دو نقش معنایی متفاوت نشان دهد. بنابراین resolution باید هم family و هم projection هویت مورد انتظار همان family را بررسی کند. هیچ تضمین عمومی وجود ندارد که تمام خانواده‌ها الزاماً دقیقاً یک tuple یکسان داشته باشند.

### 14.4 Resolver and fail-closed constraints

- dispatch باید بر اساس target family صریح و allowlist اختصاصی باشد.
- cross-family substitution، alias ambiguity و resolution با چند match ممنوع است.
- reference باید به target دقیق، immutable و مطابق version/hash contract همان family resolve شود.
- missing target، duplicate identity، mismatched version/digest، unsupported family، mutable-only URI، unresolved alias و cyclic reference باید fail-closed شوند.
- lineage باید جداگانه بررسی شود؛ identity match به‌تنهایی اثبات نمی‌کند target در lineage مجاز consumer قرار دارد.
- URI صرفاً retrieval locator است و نباید جای identity tuple را بگیرد.
- resolver عمومی جدید تا زمان freeze شدن grammar، target family، identity projection و hash recipeهای مجاز پیاده‌سازی نمی‌شود.
- هیچ hash recipe، canonicalization یا identity projection از روی الگوی family دیگر حدس زده نمی‌شود.

### 14.5 Calendar closure reference boundary

سه مسیر Calendar همچنان متمایزند و interchangeable نیستند:
1. `CalendarClosure.provenance_ref`: pointer لازم روی هر scheduled closure؛
2. `CalendarArtifactBody.exceptional_closure_evidence_refs[]`: فهرست اختیاری در سطح Calendar؛
3. `NonTradingInterval.closure_evidence_ref`: مدرک دقیق interval برای disposition برابر `EVIDENCED_EXCEPTIONAL_CLOSURE` و ممنوع برای `SCHEDULED_CLOSURE`.

Membership در فهرست Calendar به‌تنهایی interval دقیق ledger را bind نمی‌کند. رابطه‌ی این سه مسیر باید در قرارداد بعدی صریح شود؛ هیچ equality یا inference ضمنی مجاز نیست. Missing data هرگز closure نیست.

### 14.6 Golden-vector candidates for Stage 3

1. typed reference با target family اشتباه؛
2. یک ID با دو version متفاوت؛
3. یک digest با دو semantic target/family متفاوت؛
4. URI mutable یا redirect شده با محتوای جایگزین؛
5. target artifact مفقود؛
6. دو target با identity ادعایی یکسان؛
7. alias/case/normalization متفاوت برای یک رشته؛
8. target family خارج از allowlist resolver؛
9. چند resolution candidate و نتیجه‌ی ambiguous؛
10. content hash mismatch تحت recipe اعلام‌شده؛
11. orphan evidence بدون subject/target معتبر؛
12. reference cycle در graph وابستگی؛
13. target identity درست اما lineage نامجاز؛
14. target version درست با hash متعلق به نسخه‌ی دیگر؛
15. Calendar exceptional evidence در فهرست موجود است اما interval ledger را پوشش نمی‌دهد.

این‌ها candidate vector هستند؛ expected output و reason code در Stage 3 freeze خواهند شد.

## 15. Historical disposition after Step 1.7 (superseded by §19)

- Steps 1.1–1.8: COMPLETE as design/inventory work, all PROPOSED / NON-NORMATIVE.
- Step 1.9 Failure Model: NEXT.
- Step 1.10 Proposal Review: OPEN.
- No normative schema, resolver, hash recipe, canonicalization, cryptographic suite or trust anchor was changed or approved.
- Existing family-specific resolvers and hash recipes remain authoritative only within their already defined contracts.
- No tests were executed as part of this design increment.
- GAP-01 through GAP-12 remain OPEN.


## 16. Step 1.8 — Consumer integration and migration boundaries (PROPOSED)

### 16.1 Consumer-to-claim mapping

| Consumer / path | Exact claim subject | Authority role distinction | Integration boundary |
|---|---|---|---|
| `RegistryArtifactBase.provenance` | Registry artifact type/family + ID + version + content hash | `PUBLISH` versus distinct `APPROVE` | Artifact publisher authority is not automatically Policy approval, Calendar closure authority or tzdb publisher authority |
| `SourceCapabilityProfile.approval_provenance` | Exact profile ID + version + content hash under profile hash recipe, including feed/adapter/scope/capability declarations | `APPROVE` | Profile approval is not source finality; `APPROVED_ADAPTER_RULE` is a finality class, not an approver credential |
| `DatasetManifest.provenance` | Exact manifest ID + version + content hash | Manifest producer/publisher authority | Does not blanket-authenticate each upstream source, observation or referenced dependency |
| `CalendarClosure.provenance_ref` | Specific scheduled closure entry within a Calendar artifact | Calendar schedule publisher/issuer | Per-closure association; do not conflate with exceptional-closure interval evidence |
| `exceptional_closure_evidence_refs[]` | Calendar-level exceptional-evidence collection | Authority for declared exceptional event(s) | Collection membership alone does not prove a specific ledger interval |
| `NonTradingInterval.closure_evidence_ref` | Exact exceptional interval, UTC bounds, disposition and applicable calendar/feed scope | Authority for that exact closure claim | Required only for `EVIDENCED_EXCEPTIONAL_CLOSURE`; prohibited for `SCHEDULED_CLOSURE` |
| `CalendarTimezone` and timezone provenance | Exact upstream release, distribution artifact and runtime data binding | tzdb publisher versus market Calendar publisher | Release identity alone does not prove the runtime loaded the pinned data |

### 16.2 Registry Artifact provenance

The Registry Artifact has its own immutable identity: `artifact_type`, `artifact_id`, `artifact_version`, schema version and `content_hash` under the existing registry recipe. A future publisher-authority claim must bind to that exact subject. Policy approval is a separate claim from publication. For Calendar artifacts, market Calendar publisher authority does not authenticate the upstream tzdb distribution and does not automatically bind an exceptional closure to an exact Coverage Ledger interval.

The common Provenance object is not presumed to encode an arbitrary number of independent issuers/claims. Whether multiple evidence claims require a collection or a separate claim envelope remains open.

### 16.3 Source Capability Profile approval

The approval subject is the exact immutable profile and its declared feed, adapter/version, applicability scope and capabilities. The schema requires an outer `approval_provenance` object, but the inner `authority_evidence_ref` is optional and opaque; object presence is not authenticated approval. Source finality labels and profile approval must remain independent axes.

### 16.4 Dataset Manifest producer authority

The producer/publisher claim applies to the exact manifest snapshot. It does not assert that the producer is the publisher of every nested source feed or that every source observation is authentic. Manifest dependencies—Calendar and Instrument Specification artifacts, policies, Source Revision Index, Coverage Ledger, synchronization assessments and correction records—retain their own exact identity, integrity, authority and point-in-time eligibility checks. One manifest-level evidence pointer must not be interpreted as blanket authorization for the entire dependency graph.

### 16.5 Calendar and timezone evidence edges

The three Calendar closure paths remain semantically separate:
- scheduled closure's per-entry provenance pointer;
- Calendar-level exceptional evidence collection;
- exact interval evidence pointer for an exceptional Coverage Ledger interval.

The future contract must explicitly define how, if at all, these references connect. It must not infer equivalence, interval coverage or authority from list membership. Timezone provenance separately distinguishes upstream IANA release, downstream distribution publisher, acquired artifact, runtime data actually loaded and market Calendar publisher.

### 16.6 Migration and backward compatibility

1. Preserve old records and their original schema/hash recipe interpretation; no historical in-place rewrite.
2. Never infer target family, immutable version, issuer, approval role or exact subject from an opaque Identifier, `authority_name` or `source_reference`.
3. Records without exact authority proof remain semantically unverified even if structurally valid. A future assessment may use explicit states such as `UNVERIFIED` or `LEGACY_UNRESOLVED`; these are candidate labels, not approved enums.
4. No global accept/reject rule is inferred. Each consumer's eligibility policy must decide whether a legacy record may be used in a bounded context, quarantined or blocked. Missing proof is never silently promoted to proof.
5. Future typed fields require explicit schema/contract versioning. A dual-read/dual-write bridge is only a candidate and requires deterministic conflict rules. An invalid typed reference must not fall back to a legacy alias.
6. Registry, Dataset Manifest and Source Capability Profile use distinct hash recipes. Changes to hashed provenance projections require independently versioned recipes and known-answer vectors. Old records continue to be checked under their original recipe; no old digest is recalculated under a new recipe.
7. Preserve family-specific resolvers and dependency lineage. No generic resolver, implicit latest-version lookup or cross-family fallback is authorized.

### 16.7 Proposed acceptance constraints

- Each authority claim resolves to exactly one allowed target family and immutable subject.
- Role, scope, validity interval and point-in-time availability are evaluated separately from content integrity.
- Manifest producer authority cannot substitute for upstream source authority.
- Source finality cannot substitute for Source Capability Profile approval.
- Calendar-level exceptional evidence cannot substitute for exact interval binding.
- tzdb release/package identity cannot substitute for proof of runtime data binding.
- Historical records remain unchanged and deterministic under their original schema and hash recipe.
- Failure states and reason codes are deferred to Step 1.9; adversarial expected outputs remain for Stage 3.

## 17. Historical disposition after Step 1.8 (superseded by §19)

- Steps 1.1–1.8: COMPLETE as PROPOSED / NON-NORMATIVE design work.
- Step 1.9 Failure Model: NEXT.
- Step 1.10 Proposal Review: OPEN.
- No Schema, Resolver, migration code, hash recipe, canonicalization or cryptographic suite was changed or approved.
- No tests were executed. GAP-01 through GAP-12 remain OPEN.


## 18. Step 1.9 — Failure Model (PROPOSED / NON-NORMATIVE)

### Failure taxonomy (candidate, non-normative)

| Domain | Candidate reason codes | Meaning |
|---|---|---|
| Reference / identity | `REF_TARGET_MISSING`, `REF_FAMILY_UNSUPPORTED`, `REF_AMBIGUOUS`, `REF_IDENTITY_MISMATCH`, `REF_VERSION_MISMATCH`, `REF_HASH_MISMATCH`, `REF_MUTABLE_LOCATOR`, `REF_DUPLICATE_IDENTITY` | Target absent, unsupported, non-unique, or not the exact immutable subject |
| Integrity / signature | `INTEGRITY_UNVERIFIABLE`, `INTEGRITY_MISMATCH`, `HASH_RECIPE_UNSUPPORTED`, `SIGNATURE_INVALID`, `SIGNATURE_UNAVAILABLE`, `KEY_BINDING_UNESTABLISHED` | Byte/content integrity or cryptographic verification failure |
| Authority / delegation | `ISSUER_UNTRUSTED`, `ISSUER_NOT_AUTHORIZED`, `ROLE_MISMATCH`, `SCOPE_MISMATCH`, `DELEGATION_MISSING`, `DELEGATION_INVALID`, `DELEGATION_EXPIRED`, `SUBDELEGATION_NOT_ALLOWED`, `KEY_REVOKED`, `TRUST_STATUS_CONFLICTED` | Identity may be known, but authority chain/role/scope is absent, invalid or conflicting |
| Time / knowledge | `EVIDENCE_AFTER_CUTOFF`, `EFFECTIVE_INTERVAL_MISMATCH`, `REVOCATION_TIME_UNRESOLVED`, `TIMESTAMP_AUTHORITY_UNTRUSTED`, `CLOCK_PROVENANCE_UNRESOLVED` | Evidence is late, temporally inapplicable or cannot be ordered reliably |
| Graph / lineage | `LINEAGE_MISMATCH`, `EVIDENCE_ORPHANED`, `REFERENCE_CYCLE`, `DEPENDENCY_UNAVAILABLE` | Exact identity may resolve, but required dependency graph is invalid or incomplete |
| Consumer semantics | `CLAIM_SUBJECT_MISMATCH`, `CLAIM_TYPE_UNSUPPORTED`, `REQUIRED_EVIDENCE_ABSENT`, `CALENDAR_INTERVAL_NOT_BOUND`, `SOURCE_GAP_NOT_CLOSURE` | Evidence does not prove the precise consumer claim |

Reason-code strings are candidates only. Their namespace, stability, payload schema and versioning must be reviewed in Step 1.10 / Stage 3 before normative adoption.

### Proposed result axes (must remain orthogonal)

- Integrity: `MATCHED / MISMATCHED / UNVERIFIABLE`.
- Signature: `VALID / INVALID / UNAVAILABLE / UNSUPPORTED`.
- Identity binding: `ESTABLISHED / NOT_ESTABLISHED / CONFLICTED`.
- Issuer authorization: `AUTHORIZED / UNAUTHORIZED / INDETERMINATE`.
- Temporal eligibility: `ELIGIBLE / INELIGIBLE / INDETERMINATE`.
- Reference resolution: `RESOLVED / MISSING / AMBIGUOUS / UNSUPPORTED / MISMATCHED`.
- Claim assessment: candidate `VERIFIED / REJECTED / INDETERMINATE / UNVERIFIABLE`.

A valid signature must not mask an unauthorized issuer; a failed signature check must not be reported as a content-hash mismatch; and a missing artifact must not be reported as proof that the artifact is invalid. The final claim result is derived from required axes, not by collapsing them into one Boolean.

### Failure handling and propagation rules

1. **Fail closed at the claim boundary.** A required proof that is missing, unsupported, ambiguous, mismatched, late or outside scope cannot support the claim.
2. **Do not globally fail unrelated claims.** Propagate a failure only along explicit required dependency edges. A failure in one optional or independent claim does not automatically invalidate another consumer.
3. **Required dependency failure blocks the affected scope.** If a required authority/evidence dependency is unresolved, block the exact artifact, interval, feed, instrument or evaluation scope that depends on it; do not silently widen the block to unrelated scopes.
4. **Quarantine is not acceptance.** Quarantine preserves the artifact for investigation while preventing it from satisfying a required proof. It must not be treated as a successful resolution.
5. **No fallback by guess.** No alias, latest-version lookup, URI redirect, family substitution, legacy opaque-ID fallback or alternate hash recipe may repair a failed typed reference unless a future explicit migration contract authorizes it.
6. **Preserve independent outcomes.** Record integrity, signature, identity, authorization, temporal eligibility and lineage separately, including when one axis is not evaluated.
7. **Historical versus retrospective evaluation.** Evidence unavailable at the historical cutoff cannot satisfy an AS-KNOWN view. A later assessment may use later evidence only as a separately identified retrospective assessment; it must not rewrite the historical result.
8. **Revocation is bitemporal.** Evaluate revocation effective time and revocation knowledge/availability time separately. If either is unresolved and changes the result, return indeterminate rather than guessing.
9. **Cycles and orphan evidence.** Reject prohibited reference cycles and orphaned required evidence. Do not recursively resolve indefinitely.
10. **Missing source data is not closure.** A data gap remains a data/coverage failure; it cannot be converted into scheduled or exceptional closure.

### Consumer-specific impact

- Registry Artifact: a failed publisher claim blocks reliance on that artifact only where publisher authority is required; it does not automatically invalidate unrelated Registry artifacts.
- Source Capability Profile: failed approval proof prevents treating the profile as approved. It does not by itself prove the source data false or non-final; those are separate assessments.
- Dataset Manifest: failed producer authority blocks acceptance of the manifest as an authenticated producer claim. It does not automatically falsify every nested observation; dependencies retain their own assessments.
- Calendar scheduled closure: failure of its exact per-entry provenance blocks reliance on that scheduled closure where proof is required.
- Exceptional closure list: list membership alone is not interval proof. An unbound or conflicting entry cannot authorize a specific ledger interval.
- Coverage Ledger exceptional interval: missing/invalid exact interval evidence blocks that interval/scope; it must not be reclassified as scheduled closure.
- Timezone data: inability to prove the exact pinned runtime data source blocks deterministic local-to-UTC resolution for the affected evaluation; no host/system/latest fallback.

### Operational disposition model (candidate, not enum)

- `REJECT_CLAIM`: affirmative contradiction such as invalid signature, hash mismatch, unauthorized issuer or scope mismatch.
- `BLOCK_SCOPE`: required proof unavailable, unresolved or temporally ineligible for the affected scope.
- `QUARANTINE`: preserve conflicting/suspicious evidence for review without allowing it to satisfy the claim.
- `ALLOW_WITH_LIMITATION`: only where the consumer contract explicitly permits a bounded legacy/unverified mode; never inferred globally.
- `NO_ACTION`: failure is unrelated to the evaluated claim and no dependency edge propagates it.

These dispositions are not final enums or a universal policy. Step 1.10 must define precedence, required-vs-optional evidence, severity, audit payload and consumer policy ownership.


### 18.1 Required invariants

- Fail closed for the exact claim that requires failed evidence; never convert missing or unsupported proof into success.
- Keep independent verification axes separate. A signature failure is not automatically an integrity failure; an unavailable target is not affirmative evidence of tampering.
- Propagate failure only through explicit required dependency edges and only to the affected scope.
- Preserve historical knowledge-cutoff results; later evidence creates a distinct retrospective assessment.
- Do not treat source-data gaps as calendar closures.
- Do not add a generic resolver or fallback path as a failure-recovery mechanism.

### 18.2 Step 1.9 disposition

Step 1.9 is COMPLETE as a proposed failure taxonomy and consumer-impact model only. Reason-code strings and result/disposition labels remain candidates pending Step 1.10 review and Stage 3 golden vectors. No Schema, resolver, cryptographic implementation, migration code or tests changed. No normative enum or universal accept/reject policy is approved.


## 19. Step 1.10 — Proposal Review and blocking decision register

### Review findings and blocking decisions

| ID | Decision / gap | Current disposition | Blocks |
|---|---|---|---|
| AUTH-OPEN-01 | Trust-anchor governance, bootstrap, rotation and emergency compromise procedure | OPEN | Authority verification |
| AUTH-OPEN-02 | Normative issuer identity and key-binding model, including organization/person/service separation | OPEN | Identity authentication |
| AUTH-OPEN-03 | Final role/action vocabulary and claim-type taxonomy; role inheritance is not implicit | OPEN | Authorization |
| AUTH-OPEN-04 | Exact subject identity projection and typed-reference grammar per target family | OPEN | Reference resolution |
| AUTH-OPEN-05 | Hash/canonicalization recipe for each newly introduced evidence family and exact projection boundaries | OPEN | Integrity implementation |
| AUTH-OPEN-06 | Signature formats/algorithms, critical-header policy, algorithm-agility and downgrade resistance | OPEN | Signature verification |
| AUTH-OPEN-07 | Timestamp authority trust, clock provenance, precision/uncertainty and ordering policy | OPEN | Proof-of-existence and point-in-time |
| AUTH-OPEN-08 | Revocation/status source, freshness, effective/known time and key-compromise historical semantics | OPEN | Historical authorization |
| AUTH-OPEN-09 | Multiple independent claims/evidence cardinality and conflict resolution for shared Provenance consumers | OPEN | Consumer integration |
| AUTH-OPEN-10 | Required versus optional evidence and per-consumer legacy acceptance/quarantine/block policy | OPEN | Migration and runtime disposition |
| AUTH-OPEN-11 | Stable reason-code namespace, payload schema, severity, precedence and versioning | OPEN | Deterministic findings |
| AUTH-OPEN-12 | Audit record for verification assessment, reproducibility, evaluator version and trust-profile snapshot identity | OPEN | Auditability |

### Cross-contract review findings

1. The current JSON Schema keeps `Provenance.authority_evidence_ref` optional and typed only as `Identifier`. The outer `SourceCapabilityProfile.approval_provenance` object is required, but its inner authority evidence pointer is not. Therefore structural presence is not proof of authenticated approval.
2. The schema has stronger reference patterns (`RegistryArtifactReference`, `ContractReference`, `SourceEvidenceReference`) alongside bare `Identifier` and `RecordReference`. A universal replacement type or resolver would erase family-specific semantics and is not justified.
3. Registry Artifact and Dataset Manifest contracts already use distinct, versioned JCS/SHA-256 projections. Any new Authority Evidence, Trust Profile or Assessment family needs its own explicitly reviewed identity/hash contract; reusing a nearby recipe by resemblance is prohibited.
4. Existing RP-01 outcomes such as `ADMITTED / REJECTED / PENDING / QUARANTINED` are source-admission-specific. RP-07 candidate claim dispositions must not silently extend or overload those enums.
5. The current failure proposal needs explicit distinction between `NOT_EVALUATED` (not applicable/not attempted) and `UNAVAILABLE` or `UNSUPPORTED`; this is a design question, not an approved new status.
6. A verification assessment must pin the exact Trust Profile/version/hash and evaluation cutoff used. Otherwise later trust-profile edits could change the apparent result of a historical assessment.
7. Parser/canonicalization differential, duplicate JSON keys, Unicode normalization, algorithm downgrade, compromised trust anchors, recursive/cyclic evidence graphs and resource-exhaustion attacks require adversarial vectors.
8. The current Proposal has stale historical disposition text in earlier sections (including §15 and §17) that does not consistently reflect Steps 1.8–1.9. This review increment must reconcile those summaries before treating the proposal as internally consistent.

### Threat-model review

Threat actors/cases to cover in Stage 3 include: malicious or compromised issuer; stolen/rotated/revoked signing key; malicious delegated signer; forged or replayed timestamp; substituted artifact behind mutable URI; cross-family reference confusion; duplicate/ambiguous identities; parser disagreement over canonical bytes; algorithm downgrade; late/backdated revocation; trust-profile rollback; orphan/cyclic dependency graph; and resource exhaustion through oversized or deeply nested evidence.

### Review disposition

Step 1.10 is COMPLETE as a review activity only. The proposal is internally reviewed and its blocking decisions and adversarial gaps are registered, but it is NOT contract-frozen and NOT implementation-ready. Stage 1 exit remains BLOCKED until the applicable decisions are resolved in the later contract-freeze process with exact schemas, threat vectors and known-answer tests. No normative trust anchor, cryptographic suite, identity projection, hash recipe, resolver behavior or universal legacy policy is approved.
