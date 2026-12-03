# QUANTFORGE-CISD Requirements Register

- Register ID: QF-CISD-REQ-REG-001
- Version: 0.1.0
- Status: DRAFT / PROPOSED
- Parent specification: `docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md`
- Provenance: Newly allocated project-local requirement identifiers derived from the reconstructed specification. These IDs are not recovered historical DEC/REQ identifiers.
- Approval: NOT APPROVED
- Branch: `assistant/direct-development`

## 1. Identifier and Status Policy

Identifiers in this register use the new namespace `QFC-REQ-####`. They are newly assigned traceability keys, not claims about the missing historical requirements registry.

Statuses:
- `PROPOSED`: captured from reconstructed project rules; not approved.
- `APPROVED`: explicitly approved by the product owner.
- `IMPLEMENTED`: implementation exists and is linked.
- `VERIFIED`: acceptance tests passed with evidence.
- `BLOCKED`: implementation or verification cannot proceed due to a named dependency.

No requirement is APPROVED, IMPLEMENTED, or VERIFIED by virtue of appearing in this register.

## 2. Functional Requirements

| ID | Requirement | Source | Priority | Status |
|---|---|---|---|---|
| QFC-REQ-0001 | The system shall classify each closed candle as bullish, bearish, or doji using symbol-appropriate price precision. | Spec §3.1 | Critical | PROPOSED |
| QFC-REQ-0002 | A doji shall terminate an active delivery run and shall not belong to either directional run. | Spec §3.1, §3.4 | Critical | PROPOSED |
| QFC-REQ-0003 | Bullish CISD shall use the Open of the earliest candle in the final unbroken bearish delivery run as Origin. | Spec §3.2 | Critical | PROPOSED |
| QFC-REQ-0004 | Bearish CISD shall use the Open of the earliest candle in the final unbroken bullish delivery run as Origin. | Spec §3.3 | Critical | PROPOSED |
| QFC-REQ-0005 | CISD confirmation shall require a closed candle Close strictly beyond Origin in the reversal direction; wick-only crossing shall not qualify. | Spec §3.2–3.3 | Critical | PROPOSED |
| QFC-REQ-0006 | A more-extreme price within the same delivery run shall update RunExtreme without changing Origin. | Spec §3.4 | Critical | PROPOSED |
| QFC-REQ-0007 | A new opposing run or doji shall terminate/supersede the prior unconfirmed run candidate according to the defined lifecycle. | Spec §3.4 | Critical | PROPOSED |
| QFC-REQ-0008 | Delivery-run scanning shall enforce a 200-candle processing bound and emit RUN_LIMIT_EXCEEDED when unresolved. | Spec §3.4 | High | PROPOSED |
| QFC-REQ-0009 | The system shall support Model A without a mandatory liquidity sweep. | Spec §4.1 | Critical | PROPOSED |
| QFC-REQ-0010 | Model B shall require a pre-existing known liquidity level, qualified penetration, close reclaim, and subsequent CISD linkage. | Spec §4.2, §5 | Critical | PROPOSED |
| QFC-REQ-0011 | Model C shall require Model B conditions plus displacement, FVG, and aligned HTF structural bias. | Spec §4.3 | Critical | PROPOSED |
| QFC-REQ-0012 | Model C1 shall treat MSS as optional evidence; Model C2 shall require MSS. | Spec §4.3, §8.2 | High | PROPOSED |
| QFC-REQ-0013 | The liquidity engine shall represent PDH/PDL, Equal High/Low, session highs/lows, and confirmed swing highs/lows as distinct level types. | Spec §5.1 | High | PROPOSED |
| QFC-REQ-0014 | Swing levels shall not become available until three right-side confirmation bars have closed. | Spec §5.2 | Critical | PROPOSED |
| QFC-REQ-0015 | Equal High/Low clustering shall use a proposed tolerance of 0.05 × point-in-time ATR(14). | Spec §5.2 | High | PROPOSED |
| QFC-REQ-0016 | A sweep shall require minimum penetration of 0.02 × ATR(14), a close reclaim inside the level, and reclaim within three detector-timeframe candles. | Spec §5.3 | Critical | PROPOSED |
| QFC-REQ-0017 | The system shall distinguish liquidity-level consumption from Parent Setup/episode consumption. | Spec §5.4 | High | PROPOSED |
| QFC-REQ-0018 | Model C displacement shall satisfy Body ≥ 0.8 × prior-available ATR(14), BodyRatio ≥ 0.60, and directional alignment. | Spec §6 | Critical | PROPOSED |
| QFC-REQ-0019 | Model C FVG detection shall use the specified three-candle bullish/bearish inequalities and minimum width of 0.05 × point-in-time ATR(14). | Spec §7 | Critical | PROPOSED |
| QFC-REQ-0020 | A qualifying FVG shall occur after the sweep and be confirmed no later than three closed candles after CISD. | Spec §7 | High | PROPOSED |
| QFC-REQ-0021 | HTF bias shall derive from confirmed market structure and close-based structural breaks, not the latest HTF CISD. | Spec §8.1 | Critical | PROPOSED |
| QFC-REQ-0022 | Model C shall reject Neutral, Unknown, Stale, Conflicted, or Invalidated HTF bias states. | Spec §8.1 | Critical | PROPOSED |
| QFC-REQ-0023 | MSS shall require a closed-candle close beyond the latest confirmed swing in the expected direction. | Spec §8.2 | High | PROPOSED |
| QFC-REQ-0024 | The primary timeframe configuration shall be H1 bias, M15 setup/sweep, and M5 CISD/signal/entry. | Spec §9 | High | PROPOSED |
| QFC-REQ-0025 | M1 shall remain research-only unless separately validated and approved. | Spec §9.2 | High | PROPOSED |
| QFC-REQ-0026 | Every event shall preserve bar timestamps and earliest availability time; no future bars or retrospective confirmation may be used. | Spec §9.3 | Critical | PROPOSED |
| QFC-REQ-0027 | Session filtering shall be disabled in the initial baseline while session tags are still recorded. | Spec §10 | High | PROPOSED |
| QFC-REQ-0028 | Session calculations shall use UTC and a versioned DST-aware calendar, not local PC time. | Spec §10 | Critical | PROPOSED |
| QFC-REQ-0029 | E1 shall execute at the first executable quote after qualification and final risk authorization; next-bar open shall not be treated as guaranteed fill. | Spec §11.1 | Critical | PROPOSED |
| QFC-REQ-0030 | E2 shall use the qualifying Origin as its limit reference; E3 shall use the confirmed FVG midpoint. | Spec §11.2–11.3 | High | PROPOSED |
| QFC-REQ-0031 | Sweep-based buy/sell stops shall use SweepLow − 0.1 × ATR and SweepHigh + 0.1 × ATR respectively. | Spec §12.1 | Critical | PROPOSED |
| QFC-REQ-0032 | Model A stops shall reference the corresponding delivery-run extreme. | Spec §12.1 | Critical | PROPOSED |
| QFC-REQ-0033 | Fixed 2R shall be the primary target baseline; 1R, 3R, and liquidity targets shall remain separate research configurations. | Spec §12.2 | High | PROPOSED |
| QFC-REQ-0034 | Initial Risk shall be immutable after entry; partial exits, BE, and trailing shall remain disabled in the initial baseline. | Spec §12.2 | High | PROPOSED |
| QFC-REQ-0035 | The initial system shall prohibit martingale, grid, averaging down, and hedge-based recovery. | Spec §13 | Critical | PROPOSED |
| QFC-REQ-0036 | Signal generation shall not bypass independent Risk Authorization and Execution controls. | Spec §14 | Critical | PROPOSED |
| QFC-REQ-0037 | Each Parent Setup shall preserve traceability from liquidity and delivery events through model qualification, signal, intent, order, and trade. | Spec §14 | Critical | PROPOSED |
| QFC-REQ-0038 | If OHLC-only data shows both SL and TP touched without intrabar ordering evidence, simulation shall apply SL-first conservative handling. | Spec §15 | Critical | PROPOSED |
| QFC-REQ-0039 | A gap through SL shall be modeled at the first executable price, not assumed to fill at the stop price. | Spec §15 | Critical | PROPOSED |
| QFC-REQ-0040 | Research comparisons shall preserve model/configuration/data/execution provenance and chronological IS/validation/OOS separation. | Spec §16 | Critical | PROPOSED |
| QFC-REQ-0041 | Every qualified or rejected opportunity shall preserve evidence and explicit qualification/rejection reasons. | Spec §17 | High | PROPOSED |
| QFC-REQ-0042 | Unresolved strategy semantics shall remain explicitly open; implementation assumptions must be isolated, labeled, and tested. | Spec §18–20 | Critical | PROPOSED |

## 3. Non-Functional Requirements

| ID | Requirement | Source | Priority | Status |
|---|---|---|---|---|
| QFC-NFR-0001 | Event processing shall be deterministic for identical ordered input data, configuration, and dependency versions. | Spec §9, §16 | Critical | PROPOSED |
| QFC-NFR-0002 | The system shall be fail-closed when required market data, timestamps, ATR, or structural evidence is missing or stale. | Spec §5–9 | Critical | PROPOSED |
| QFC-NFR-0003 | Confirmed events and audit records shall be immutable; corrections shall be appended rather than silently rewriting history. | Spec §14, §20 | Critical | PROPOSED |
| QFC-NFR-0004 | Historical replay and live event processing shall share the same strategy decision semantics. | Spec §15–16 | Critical | PROPOSED |
| QFC-NFR-0005 | Every test result shall be reproducible from recorded data identity, strategy version, configuration, execution profile, and applicable random seed. | Spec §16 | High | PROPOSED |
| QFC-NFR-0006 | Compile success shall not be represented as strategy validation, broker validation, or permission for live trading. | Spec §19 | Critical | PROPOSED |

## 4. Initial Acceptance-Test Inventory

These are test objectives, not yet executable test cases. Test IDs are newly allocated and provisional.

| Test ID | Requirement coverage | Test objective | Status |
|---|---|---|---|
| QFC-TST-0001 | REQ-0001..0002 | Candle classification boundaries, doji termination, precision behavior | NOT_CREATED |
| QFC-TST-0002 | REQ-0003..0008 | Origin invariance, run extreme update, supersession, scan limit | NOT_CREATED |
| QFC-TST-0003 | REQ-0009..0012 | Model A/B/C1/C2 qualification truth tables | NOT_CREATED |
| QFC-TST-0004 | REQ-0013..0017 | Liquidity types, swing availability, sweep penetration/reclaim, consumption | NOT_CREATED |
| QFC-TST-0005 | REQ-0018..0020 | ATR point-in-time, displacement thresholds, FVG boundaries and timing | NOT_CREATED |
| QFC-TST-0006 | REQ-0021..0023 | HTF bias states, confirmed swings, MSS close-only behavior | NOT_CREATED |
| QFC-TST-0007 | REQ-0024..0028 | MTF closed-bar availability, no-lookahead, UTC/DST/session tagging | NOT_CREATED |
| QFC-TST-0008 | REQ-0029..0034 | Entry price semantics, SL formulas, target separation, immutable initial risk | NOT_CREATED |
| QFC-TST-0009 | REQ-0035..0037 | Prohibited behaviors, risk boundary, Parent Setup lineage | NOT_CREATED |
| QFC-TST-0010 | REQ-0038..0039 | OHLC ambiguity and gap-through-stop execution simulation | NOT_CREATED |
| QFC-TST-0011 | REQ-0040..0042, NFR-0001..0006 | Research provenance, determinism, audit immutability, fail-closed behavior | NOT_CREATED |

## 5. Traceability State

- Specification sections mapped: 20.
- Functional requirements drafted: 42.
- Non-functional requirements drafted: 6.
- Initial test objectives drafted: 11.
- JSON Schemas: NOT_CREATED.
- Executable tests: NOT_CREATED.
- Evidence: NOT_CREATED.
- Approval gates: NOT_PASSED.

## 6. Open Decisions Blocking Finalization

This register does not resolve the open decisions listed in the parent specification, including FVG mitigation, equal-level clustering lifecycle, session/DST calendar, broker contract, news provider, slippage limits, Parent Setup expiry, and final live risk policy.

Any requirement depending on an unresolved decision must remain PROPOSED or be explicitly marked BLOCKED at implementation time.
