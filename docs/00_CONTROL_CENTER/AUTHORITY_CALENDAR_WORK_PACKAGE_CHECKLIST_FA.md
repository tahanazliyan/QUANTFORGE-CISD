# QUANTFORGE-CISD — Authority & Calendar Closure Work-Package Checklist

- Document ID: QF-CISD-WP-AUTH-CALENDAR-001
- Version: 1.4.0
- Status: ACTIVE EXECUTION CHECKLIST
- Updated: 2026-11-30
- Branch: `assistant/direct-development`
- Baseline HEAD before Step 1.9 documentation increment: `c7288cf5b0704a7d43d088f2e5dea9d7c3134dc9`

## 1. Purpose and status vocabulary

این سند تنها چک‌لیست اجرایی بسته‌ی Authority Evidence / Provenance و Calendar Closure است. هر مرحله فقط با مشاهده و بررسی خروجی معیار پذیرش تیک می‌خورد.

وضعیت‌ها:
- `NOT_STARTED`
- `IN_PROGRESS`
- `BLOCKED`
- `COMPLETE` — تکمیل فعالیت همین بسته؛ نه معادل تصویب normative، اجرای تست یا VALIDATED شدن Gate.

## 2. Stage 0 — Baseline and document control

- [x] **0.1 Repository identity:** مخزن و شاخه توسعه از GitHub شناسایی شد.
- [x] **0.2 Remote HEAD:** HEAD ریموت `8042d2d8332862c55cd65d22ec3baef5c9989f52` بررسی شد.
- [x] **0.3 Local sync evidence:** گزارش مالک، Fast-Forward تا همین HEAD و Working Tree پاک را ثبت کرده است.
- [x] **0.4 Source inventory:** Handoff، Knowledge Index، Roadmap، Governance، Schema و Typed-Reference Audit بررسی شدند.
- [x] **0.5 Ownership plan:** مالکیت چک‌لیست از Roadmap، Handoff و Index تفکیک شد.
- [x] **0.6 Control baseline:** چک‌لیست و ارجاعات کنترلی آن آماده و در مخزن ثبت شدند.

**Stage 0 acceptance:** نقطه شروع مستند، HEAD مشخص و مرجع واحد پیگیری.

## 3. Stage 1 — Authority Evidence & Provenance

- [x] **1.1 Consumer semantics:** معنای مستقل `RegistryArtifactBase.provenance`، `SourceCapabilityProfile.approval_provenance` و `DatasetManifest.provenance` تعریف شود.
- [x] **1.2 Integrity and authenticity:** content integrity، signature/authentication و proof-of-existence تفکیک شوند.
- [x] **1.3 Issuer authority:** issuer identity، trust basis، role، claim type، subject و scope تعریف شوند.
- [x] **1.4 Delegation and key lifecycle:** delegation chain، key binding، rotation، suspension، revocation و status semantics تعریف شوند.
- [x] **1.5 Point-in-time:** issued/effective/published/acquired/observed/available/evaluation-cutoff و زمان اطلاع از revocation تفکیک شوند.
- [x] **1.6 Timezone publisher:** provenance ناشر tzdb از ناشر تقویم بازار جدا شود.
- [x] **1.7 Typed target and identity:** target family، immutable identity/version، scope binding و hash/canonicalization requirements تعیین شوند؛ recipe بدون تصویب و known-answer vectors حدس زده نشود.
- [x] **1.8 Consumer integration:** اتصال سه مصرف‌کننده و migration/backward compatibility تحلیل شود.
- [x] **1.9 Failure model:** failure domains، orthogonal verification axes، candidate reason codes، scoped propagation و consumer-specific fail-closed dispositions تعریف شدند؛ هنوز PROPOSED / NON-NORMATIVE.
- [x] **1.10 Proposal review:** بازبینی انسجام و threat model انجام شد؛ ۱۲ تصمیم مسدودکننده و adversarial gaps ثبت شدند. Review complete؛ Contract Freeze و Implementation Readiness هنوز BLOCKED.

**Stage 1 exit:** پیشنهاد کامل و بدون تناقض؛ هنوز مجوز implementation نیست.

## 4. Stage 2 — Calendar Closure & Local-Time Semantics

- [x] **2.1 Existing path semantics:** سه مسیر به‌صورت مستقل inventory و از نظر claim granularity، مسئولیت producer/consumer، عدم‌هم‌ارزی، orphan/missing/conflict، audit trace و vector families تحلیل شدند؛ فقط PROPOSED / NON-NORMATIVE.
- [x] **2.2 Evidence binding:** اتصال معنایی مدرک به Calendar artifact/version/hash، closure ID/type و interval دقیق در §14 بررسی شد؛ PROPOSED / NON-NORMATIVE.
- [x] **2.3 Closure lifecycle:** تفکیک revision/correction، cancellation، withdrawal، revocation و temporary hold در §15 بررسی شد؛ PROPOSED / NON-NORMATIVE.
- [x] **2.4 Scope applicability:** تطبیق دقیق feed/venue/market/instrument/class/timeframe و جداسازی effective-time و knowledge-time در Calendar Proposal §16 به‌صورت PROPOSED / NON-NORMATIVE بررسی شد.
- [x] **2.5 Local-time grammar:** جداسازی recurring `HH:mm`، date-aware local closure endpoint و canonical UTC؛ precision و representation در Calendar Proposal §17 به‌صورت PROPOSED / NON-NORMATIVE تعریف شد.
- [x] **2.6 Timezone binding:** IANA key، release دقیق، SHA-256 artifact مصرف‌شده، resolver identity/version و منع system fallback در Calendar Proposal §18 به‌صورت PROPOSED / NON-NORMATIVE تعریف شد.
- [ ] **2.7 DST fold/gap:** رفتار زمان ambiguous و nonexistent صریح شود.
- [ ] **2.8 Interval semantics:** boundary، start-before-end، full-day و overnight closure تعریف شوند؛ `[start,end)` فقط در محدوده‌ای اعمال شود که قرارداد موجود اجازه می‌دهد.
- [ ] **2.9 UTC derivation:** تبدیل deterministic local-to-UTC مستقل از host timezone تعریف شود.
- [ ] **2.10 Point-in-time:** publication، receipt، availability، cutoff، correction و revocation semantics تعریف شوند.
- [ ] **2.11 Missing-data distinction:** source gap هرگز closure محسوب نشود.
- [ ] **2.12 Proposal review:** تطبیق با Phase 5A-2a/2b/2c و پیش‌نویس نهایی انجام شود.

**Stage 2 exit:** Calendar، scope، authority و بازه UTC قطعی و بازتولیدپذیر.

## 5. Stage 3 — Golden Vectors and Adversarial Review

- [ ] **3.1 Authority positive vectors:** issuer مجاز، delegation معتبر، scope منطبق و evidence قابل دسترس در cutoff.
- [ ] **3.2 Authority negative vectors:** امضای معتبر با issuer غیرمجاز، scope اشتباه، delegation منقضی، key revoked و evidence دیررس.
- [ ] **3.3 Point-in-time vectors:** effective/publication/acquisition/availability و knowledge time برای revocation.
- [ ] **3.4 Regular calendar vectors:** daily، multi-day، overnight و interval boundaries.
- [ ] **3.5 DST vectors:** ambiguous/fold، nonexistent/gap و timezone mismatch.
- [ ] **3.6 Closure evidence vectors:** wrong calendar/version/closure ID/type/interval/scope، late evidence و contradictory notice.
- [ ] **3.7 Missing-data vectors:** source outage نباید به scheduled یا exceptional closure تبدیل شود.
- [ ] **3.8 Cross-contract vectors:** Authority assessment، Calendar evidence، CoverageLedger و cutoff.
- [ ] **3.9 Determinism vectors:** نتیجه‌ی یکسان با ورودی و tzdb version یکسان در محیط‌های متفاوت.
- [ ] **3.10 Adversarial review:** ثبت severity، counterexample، file/contract path و disposition.

**Stage 3 exit:** انتظار دقیق و reason code برای تمام positive/negative/boundary vectors.

## 6. Stage 4 — Contract Freeze and Implementation Readiness

- [ ] **4.1 Decision register:** PROPOSED/DECIDED/OPEN/REJECTED تفکیک شوند.
- [ ] **4.2 Identity/hash freeze:** target family، identity projection، canonicalization و hash recipe با known-answer vectors تصویب شوند.
- [ ] **4.3 Scope/time freeze:** scope، effective-time، availability، cutoff و DST semantics قطعی شوند.
- [ ] **4.4 Schema impact:** تغییرات Schema و compatibility مشخص شوند.
- [ ] **4.5 Resolver impact:** ضرورت resolver جدید اثبات و resolverهای lineage-specific حفظ شوند.
- [ ] **4.6 Migration:** رفتار داده قدیمی و version transition تعریف شود.
- [ ] **4.7 Acceptance package:** test inventory، expected outputs، failure codes و runner requirements آماده شوند.
- [ ] **4.8 Freeze review:** هیچ تصمیم مسدودکننده‌ی identity/authority/hash/scope/time باقی نماند.

**Stage 4 exit:** قراردادهای مصوب و قابل پیاده‌سازی.

## 7. Stage 5 — Implementation and Regression

- [ ] **5.1 Schema:** فقط تغییرات مصوب پیاده‌سازی شوند.
- [ ] **5.2 Typed references:** target immutable و resolver اختصاصی، فقط در صورت نیاز اثبات‌شده.
- [ ] **5.3 Fail-closed:** unsupported، ambiguous، late، mismatched و revoked evidence رد شوند.
- [ ] **5.4 Consumer integration:** سه Provenance consumer و مسیرهای Calendar با semantics مجزا متصل شوند.
- [ ] **5.5 Regression:** RP-01، Phase 5B4 و مسیرهای وابسته حفظ شوند.
- [ ] **5.6 Static/schema validation:** lint، schema، hash known-answer و deterministic vectors اجرا شوند.
- [ ] **5.7 Diff review:** scope، امنیت، compatibility و coverage بازبینی شوند.

**Stage 5 exit:** implementation کامل در scope مصوب و regression موفق.

## 8. Stage 6 — Aggregated Commit and Windows Local Validation

- [ ] **6.1 Pre-commit audit:** branch/HEAD، working tree، diff، generated files و secrets بررسی شوند.
- [ ] **6.2 Aggregated commit:** یک Commit منسجم روی `assistant/direct-development`؛ بدون force-push و بدون تغییر main.
- [ ] **6.3 Safe sync:** Windows fast-forward و branch/HEAD/CLEAN verification.
- [ ] **6.4 Local validation:** اجرای runner همان بسته روی همان Commit.
- [ ] **6.5 Report verification:** SHA، زمان، محیط، command، exit code، تعداد تست، marker، scope و limitation.
- [ ] **6.6 Final checkpoint:** Handoff، Checklist و Index با نتیجه واقعی همگام شوند.

**Stage 6 exit:** گزارش محلی قابل بازتولید، روی SHA دقیق، Exit Code موفق و Marker مورد انتظار.

## 9. Permanent guardrails

- [ ] main دست‌نخورده بماند.
- [ ] force-push، destructive reset و history rewrite انجام نشود.
- [ ] Provider/Feed/Broker بدون معیار و شواهد انتخاب نشود.
- [ ] GAP-01 تا GAP-12 فقط با evidence و acceptance criteria خود بسته شوند.
- [ ] PROJECT_PROGRESS_MODEL فقط با Gateهای VALIDATED و evidence دقیق تغییر کند.
- [ ] موفقیت تست به معنی سودآوری، EA readiness یا مجوز live trading نیست.
- [ ] Hermes خارج از پروژه فعال باقی بماند.

## 10. Current checkpoint

- Stage 0 — Baseline and document control: COMPLETE.
- Stage 1 — Authority proposal: REVIEWED / EXIT BLOCKED (Steps 1.1–1.10 design/review complete as PROPOSED / NON-NORMATIVE; 12 blocking decisions remain OPEN).
- Stage 2 — Calendar proposal: IN_PROGRESS (Steps 2.1–2.6 design review complete as PROPOSED / NON-NORMATIVE; Step 2.7 onward remains open; no implementation).
- Stage 3 — Golden vectors/adversarial review: NOT_STARTED.
- Stage 4 — Contract freeze: NOT_STARTED.
- Stage 5 — Implementation/regression: NOT_STARTED.
- Stage 6 — Aggregated commit/Windows validation: NOT_STARTED.

**Next action:** Stage 2 / Step 2.5 — Local-time grammar: date-aware endpoints, precision and representation. Continue design-only; no Schema/Resolver implementation. AUTH-OPEN-01..12 remain open for the later contract-freeze gate.

## 11. Step 1.9 — Failure Model checkpoint

- [x] Candidate failure domains and reason-code families documented.
- [x] Integrity, signature, identity, authorization, time, resolution and lineage outcomes kept orthogonal.
- [x] Fail-closed behavior bounded to the affected claim and explicit required dependency scope.
- [x] Consumer-specific consequences mapped for Registry, Source Capability Profile, Dataset Manifest, Calendar closures and timezone runtime data.
- [x] Step 1.10 review completed; reason-code stability, precedence, required/optional evidence and threat-model blockers recorded in AUTH-OPEN-01..12.

All labels remain PROPOSED / NON-NORMATIVE; no implementation or tests were performed.


## 12. Step 1.10 — Proposal Review checkpoint

- [x] Cross-step consistency review completed for Steps 1.1–1.9.
- [x] Current Schema and Phase 5A-2a/2b/2c contract boundaries reviewed.
- [x] Threat-model attack surfaces recorded.
- [x] Twelve blocking decisions AUTH-OPEN-01 through AUTH-OPEN-12 registered in the Proposal.
- [x] Stale proposal disposition summaries identified for reconciliation.
- [ ] Contract Freeze: NOT AUTHORIZED; all applicable blockers must be resolved with evidence and acceptance vectors.
- [ ] Implementation Readiness: BLOCKED.

Step 1.10 is complete as review only. Stage 1 is REVIEWED but not contract-frozen; no normative schema or implementation authority is granted.


## 13. Step 2.1 — Existing Calendar closure path semantics

**Disposition:** [x] Design review complete — `PROPOSED / NON-NORMATIVE`.
**Not performed:** Schema edits, resolver changes, hash/canonicalization changes, executable implementation or local tests.

- [x] Read the three schema paths and relevant Phase 5A-2a/2b/2c contract boundaries.
- [x] Keep scheduled-closure provenance, Calendar-level exceptional evidence membership and exact Coverage Ledger interval evidence distinct.
- [x] Record the different claim granularities and producer/consumer ownership.
- [x] Define proposed treatment for unbound Calendar-list entries, unindexed Ledger evidence, duplicate/reused evidence and Calendar/Ledger conflicts.
- [x] Preserve the distinction between scheduled closure, evidenced exceptional closure and unresolved non-trading interval.
- [x] Require exact evidence/interval/scope/temporal audit trace before a closure can support coverage.
- [x] Define Stage 3 positive, negative, boundary, conflict, cutoff and determinism vector families.
- [x] Record dependencies on later Stage 2 work: immutable evidence identity, exact interval binding, lifecycle/correction/revocation, publisher authority, local-time grammar, timezone/DST and UTC derivation.
- [ ] Step 2.1 normative approval / contract freeze — NOT AUTHORIZED.
- [ ] Schema or resolver implementation — NOT AUTHORIZED.
- [ ] Local validation — NOT RUN.

**Step 2.1 conclusion:** the three current references are not interchangeable. An evidence reference by itself does not establish authority, exact interval, Calendar/feed applicability, timezone applicability or point-in-time eligibility. A source-data gap must never be reclassified as a closure.


## 14. Step 2.2 — Evidence identity and exact interval binding

**Disposition:** [x] Design review complete — `PROPOSED / NON-NORMATIVE`.
**Not performed:** Schema edits, resolver changes, hash/canonicalization changes, cryptographic implementation or local tests.

- [x] Re-read current Registry Artifact, Calendar, CoverageScopeIdentity, CoverageLedger and NonTradingInterval schema definitions.
- [x] Separate evidence-object identity, closure-claim subject identity and consumer-side Ledger interval binding.
- [x] Define the minimum semantic identity dimensions without selecting a target family or field grammar.
- [x] Bind the exceptional-closure subject conceptually to exact Calendar type/ID/version/hash, closure/event identity/type, scope and interval.
- [x] Preserve original local endpoints and defer deterministic UTC interpretation to later timezone/DST steps.
- [x] Define exact scope comparison for market/feed/venue/instrument/timeframe and prohibit implicit wildcard inference.
- [x] Record candidate exact interval equality as the safe default; defer any broader partition/containment rule to Step 2.5.
- [x] Identify and prohibit circular hash dependencies between evidence and the Ledger that references it.
- [x] Separate point-in-time facts, cutoff, lineage, audit context and duplicate-evidence handling.
- [x] Add Stage 3 golden-vector families for identity, subject, interval, scope, cutoff, duplication and acyclic hashes.
- [ ] Normative identity grammar / target family / hash recipe approval — NOT AUTHORIZED.
- [ ] Step 2.2 normative approval / contract freeze — NOT AUTHORIZED.
- [ ] Schema or resolver implementation — NOT AUTHORIZED.
- [ ] Local validation — NOT RUN.

**Step 2.2 conclusion:** evidence-object identity, closure-claim identity and Ledger consumer binding are separate layers. The Ledger's hash must not be embedded in the evidence subject when the Ledger itself references that evidence. No hash recipe or target family is selected.

**Next:** Stage 2 / Step 2.3 — Closure evidence lifecycle, correction, cancellation and revocation semantics.


## 15. Step 2.3 — Closure evidence lifecycle, correction, cancellation and revocation semantics

**Disposition:** [x] Design review complete — `PROPOSED / NON-NORMATIVE`.
**Not performed:** Schema edits, Resolver changes, new lifecycle enums/fields, hash/canonicalization changes, migration code, executable implementation or local tests.

- [x] Separate immutable evidence-object lifecycle from closure-claim lifecycle.
- [x] Separate event/claim cancellation and issuer withdrawal from evidence/credential/authority revocation.
- [x] Preserve original objects and append-only correction/amendment/withdrawal/cancellation/revocation lineage.
- [x] Define candidate acyclic lineage, exact-predecessor and fork/conflict handling; prohibit implicit latest-wins by timestamp.
- [x] Preserve effective time, publication/issuance time, observed receipt, availability/knowledge time, evaluation cutoff and local recorded time as distinct facts.
- [x] Define prospective cancellation versus retrospective correction as distinct semantic cases; preserve earlier AS-KNOWN assessments.
- [x] Bound re-assessment/replay to the exact affected closure claim, Ledger interval and true dependency descendants; prohibit in-place Ledger/evidence rewriting.
- [x] Preserve the rule that cancelled/revoked closure proof does not itself prove market openness or create source data.
- [x] Review RFC 5545, W3C VC Data Model 2.0, W3C Bitstring Status List v1.0 and RFC 3161 as non-adopted design references.
- [x] Record Stage 3 positive, negative, boundary, temporal, lineage-fork, revocation and deterministic-replay vector families.
- [ ] Normative lifecycle action/status vocabulary — NOT AUTHORIZED.
- [ ] AUTH-OPEN-08 revocation and historical key-compromise semantics — OPEN.
- [ ] AUTH-OPEN-09 multi-issuer/evidence cardinality and conflict policy — OPEN.
- [ ] Contract Freeze, Schema/Resolver implementation and local validation — NOT AUTHORIZED / NOT RUN.

**Step 2.3 conclusion:** lifecycle semantics are proposed at the design boundary only. An evidence correction is not a claim cancellation; a claim cancellation is not issuer withdrawal; and none of these is equivalent to authority revocation. No project validation Gate or progress percentage advances from this design work.

**Next:** Stage 2 / Step 2.4 — Scope applicability.


## 16. Step 2.4 — Calendar scope applicability and exact matching

**Disposition:** [x] Design review complete — `PROPOSED / NON-NORMATIVE`.
**Not performed:** Schema edits, new identifiers/fields, Resolver changes, provider selection, effective-range precedence implementation, migration code or local tests.

- [x] Inventory existing `RegistryScope`, Calendar body, `CoverageScope` and Instrument Specification structures.
- [x] Separate applicability identity, artifact effective interval and point-in-time knowledge/availability.
- [x] Define candidate exact-match behavior for feed, venue/market, instrument/class and timeframe.
- [x] Preserve timezone as Calendar interpretation context; prohibit host timezone inference.
- [x] Record missing Market dimension, opaque `domain`, single/plural scope ambiguity and unresolved class-membership mapping as explicit gaps.
- [x] Define candidate gap/overlap/ambiguity handling and local failure propagation.
- [x] Review ISO 10383 MIC and ISO 10962 CFI as comparison references only; no identifier adoption.
- [x] Record Stage 3 exact-match, mismatch, class-membership, version-range, cutoff and host-timezone vector families.
- [ ] Market/domain/venue identifier contract and any schema extension — NOT AUTHORIZED.
- [ ] RegistryScope single/plural and instrument-ID/class combination semantics — NOT FROZEN.
- [ ] Calendar absent-`effective_to` future-applicability semantics — OPEN.
- [ ] Contract Freeze, Schema/Resolver implementation and local validation — NOT AUTHORIZED / NOT RUN.

**Step 2.4 conclusion:** scope is not a display-symbol filter. An exact Calendar reference must match every required, resolvable applicability dimension and effective-time segment, with knowledge-time assessed independently. Missing dimensions are unknown, not implicit wildcards.

**Next:** Stage 2 / Step 2.5 — Local-time grammar.


## 17. Step 2.5 — Local-time grammar, precision and representation

**Disposition:** [x] Design review complete — `PROPOSED / NON-NORMATIVE`.
**Not performed:** Schema edits, new value types/fields, Resolver changes, UTC conversion, DST policy, interval implementation or local tests.

- [x] Separate recurring session wall time, date-aware local closure endpoint and canonical UTC instant.
- [x] Retain the existing `HH:mm` recurring session grammar at exact minute precision.
- [x] Define a candidate whole-second Gregorian local closure endpoint grammar: `YYYY-MM-DDTHH:mm:ss`, without offset or `Z`.
- [x] Bind local values to the exact immutable parent Calendar and its CalendarTimezone; they are not floating local values.
- [x] Separate local civil representations from `CanonicalUtcTimestamp` and UTC effective/Coverage Ledger values.
- [x] Record source-precision, fraction/leap-second and host-timezone limitations; prohibit silent rounding or inferred offsets.
- [x] Review RFC 5545, RFC 3339 and RFC 9557 as non-adopted comparison references.
- [ ] Timezone/tzdb identity, artifact pinning and resolver binding — Step 2.6.
- [ ] DST fold/gap behavior — Step 2.7; RFC 5545 defaults are not adopted.
- [ ] Start-before-end, overnight, full-day and boundary semantics — Step 2.8.
- [ ] Deterministic local-to-UTC derivation — Step 2.9.
- [ ] Schema/Resolver implementation, validation and Contract Freeze — NOT AUTHORIZED / NOT RUN.

**Step 2.5 conclusion:** recurring wall time, date-aware local civil time and UTC instant are distinct types of meaning. Local endpoints carry no offset or timezone suffix; their timezone comes from the exact parent Calendar. No Schema or implementation Gate advances from this design review.

**Next:** Stage 2 / Step 2.6 — Timezone binding.


## 18. Step 2.6 — Exact Calendar timezone, tzdb artifact and resolver binding

**Disposition:** [x] Design review complete — `PROPOSED / NON-NORMATIVE`.
**Not performed:** Schema edits, tzdb package selection, resolver/runtime selection, system timezone configuration, DST behavior, UTC conversion or local tests.

- [x] Inventory existing `CalendarTimezone` fields and exact `Sha256` type for the tzdb artifact digest.
- [x] Separate IANA timezone key, upstream release label, consumed data-artifact hash, resolver identity/version and TimeRule references.
- [x] Require exact key membership and Zone/Link resolution within the pinned release; preserve alias identity and versioned target resolution.
- [x] Define the digest as identifying the exact immutable timezone-data artifact consumed by the resolver; a release label or download URL alone is insufficient.
- [x] Require deterministic packaging/manifest and derivation provenance for transformed/compiled data artifacts.
- [x] Prohibit silent fallback to Windows/system timezone data or whichever tzdata package is installed.
- [x] Record that resolver ID/version has no executable build hash in the current schema; exact runtime build identity remains a future execution-evidence requirement.
- [x] Review IANA 2026f release, IANA tz database theory and Python zoneinfo data-source behavior as external references only.
- [ ] Mandatory universal tzdb release — NOT SELECTED.
- [ ] Final timezone-data package/artifact format and resolver runtime — NOT SELECTED.
- [ ] AUTH-OPEN-01..12, source authenticity, TimeRule semantics and DST policy — remain open where applicable.
- [ ] Contract Freeze, Schema/Resolver implementation and local validation — NOT AUTHORIZED / NOT RUN.

**Step 2.6 conclusion:** release identity, exact consumed bytes and resolver identity are separate bindings. No host database or latest installed package may substitute for a missing/mismatched pin. No project validation Gate advances from this design review.

**Next:** Stage 2 / Step 2.7 — DST fold/gap semantics.
