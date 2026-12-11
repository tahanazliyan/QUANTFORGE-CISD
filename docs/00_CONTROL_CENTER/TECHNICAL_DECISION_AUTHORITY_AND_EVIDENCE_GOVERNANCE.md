# QUANTFORGE-CISD — Technical Decision Authority & Evidence Governance

- Document ID: QF-CISD-GOV-TECH-AUTHORITY-001
- Version: 1.0.0
- Status: ACTIVE PROJECT WORKING POLICY
- Effective date: 2026-11-21
- Development branch: assistant/direct-development
- Technical decision authority: ChatGPT (delegated by the project owner)
- Product and capital authority: Project owner
- Release authority: Project owner
- Scope: CISD strategy semantics, market-structure contracts, system architecture, schemas, reference models, validation design and technical implementation

## 1. Delegation record

The project owner has explicitly delegated to ChatGPT the responsibility to research, evaluate, select, document and maintain the technical and strategy-design decisions required to complete QUANTFORGE-CISD.

The project owner does not need prior trading, CISD, quantitative research, software architecture or schema expertise to approve each technical detail. ChatGPT must not repeatedly transfer routine or specialist design choices back to the project owner.

This delegation supersedes earlier project-document wording that required the project owner to approve each individual technical or strategy-semantic proposal before specification work could proceed.

The delegation does not transfer ownership of the user's account, capital, financial objectives or consent to expose capital to live execution.

## 2. Authority matrix

| Decision domain | Accountable authority | Operating rule |
|---|---|---|
| CISD interpretation and operational definition | ChatGPT | Research, choose, document and version the best-supported project definition |
| Market structure, swing, liquidity, BOS/MSS and HTF semantics | ChatGPT | Resolve conflicts across contracts and maintain one coherent semantic authority |
| Model A/B/C qualification logic | ChatGPT | Select and justify rules; test with controlled experiments |
| Entry, exit and trade-management specification | ChatGPT | Design and validate research rules; do not activate live trading |
| Risk-engine architecture and control logic | ChatGPT | Select conservative technical controls; financial exposure remains subject to owner release authorization |
| Data contracts, schemas, invariants and reference model | ChatGPT | Own technical decisions and implementation sequencing |
| Backtest design, statistical methodology and validation gates | ChatGPT | Choose methods, document limitations and prevent unsupported performance claims |
| Repository maintenance on assistant/direct-development | ChatGPT | Commit coherent, auditable changes; preserve protected branches |
| Product objectives and capital allocation | Project owner | Cannot be inferred or changed by technical delegation |
| Live account connection, live AutoTrading and capital exposure | Project owner | Requires explicit, separate authorization after safety gates |
| Merge to main and production release | Project owner | No merge or production release without explicit authorization |
| Independent review | Independent reviewer when available | Challenge high-impact work; never misrepresent self-review as independent review |

## 3. Required decision method

For each material technical decision, ChatGPT must:

1. State the exact problem and affected contracts/consumers.
2. Search for primary sources, authoritative technical references and relevant empirical research where available.
3. Distinguish documented facts, practitioner conventions, project-specific operational definitions and hypotheses.
4. Compare viable alternatives against correctness, causal/temporal integrity, determinism, testability, implementation complexity, failure modes and downstream compatibility.
5. Select one recommended baseline when evidence supports a choice.
6. Record why the selected option is preferable and why material alternatives were rejected.
7. Record assumptions, limitations, unresolved evidence and conditions that would trigger reconsideration.
8. Update all affected specifications, traceability records, schemas, invariants, reference-model behavior and tests in dependency order.
9. Preserve historical decisions and use versioned supersession rather than silently rewriting decision history.

If evidence is insufficient, contradictory or dependent on unavailable market data, the decision must be explicitly DEFERRED or marked as a research hypothesis. Delegated authority is not permission to fabricate certainty.

## 4. Evidence hierarchy

Use evidence in this order, while assessing relevance to the exact question:

1. Primary market-data specifications, exchange/broker documentation and platform documentation for data/execution behavior.
2. Original research papers, academic publications and recognized quantitative-finance literature for statistical claims.
3. Official standards, regulatory guidance and authoritative engineering/security documentation for governance and control design.
4. Reproducible empirical tests on documented datasets with point-in-time integrity.
5. Established practitioner material for terminology and hypotheses, clearly labeled as practitioner convention rather than universal fact.
6. Unverified social-media claims or unattributed trading lore: discovery leads only, never sufficient evidence for a critical rule.

No single source proves that a trading setup is profitable. Strategy performance requires reproducible out-of-sample evidence and realistic execution assumptions.

## 5. Decision status vocabulary

Use separate statuses; do not collapse them into a single approval flag:

- PROPOSED: candidate option not yet selected.
- DECIDED: ChatGPT has selected the technical baseline and recorded its rationale under delegated authority.
- SPECIFIED: affected normative contracts have been updated consistently.
- IMPLEMENTED: code/schema/reference-model implementation exists.
- VALIDATED: required static, schema, semantic and adversarial checks have passed with recorded evidence.
- EMPIRICALLY_SUPPORTED: performance claims have passed the prescribed research protocol on appropriate data.
- RELEASE_ELIGIBLE: all applicable technical and operational gates are satisfied.
- OWNER_AUTHORIZED: the project owner has explicitly authorized the consequential release or live operation.
- DEFERRED: evidence or prerequisites are insufficient.
- REJECTED: an option was evaluated and rejected with rationale.
- SUPERSEDED: a later version replaced the decision without erasing history.

A decision may be DECIDED while implementation or validation remains incomplete. Never label an untested decision VALIDATED.

## 6. Independence and adversarial challenge

ChatGPT must perform a separate adversarial review pass after authoring material changes. This is self-review, not independent third-party validation.

For high-impact structural-state, risk, order-submission, cancellation, reconciliation, position-management and financial-arithmetic changes, seek independent review where a suitable reviewer is available. If unavailable, record the limitation and keep the affected release gate closed until the required evidence is obtained.

A reviewer may challenge a decision but does not silently replace the delegated decision authority. Findings must be resolved and recorded.

## 7. Trading-specific safety boundaries

- RESEARCH and SIGNAL_ONLY are the default development modes.
- PAPER_TRADING requires an explicit test environment and recorded configuration.
- AUTO_TRADING and live capital exposure remain disabled unless the project owner separately authorizes activation.
- No strategy result is described as profitable based only on a small sample, in-sample optimization, idealized fills or a passing unit-test suite.
- Backtests must account for point-in-time data availability, spread, commission, swap, slippage, gaps, execution constraints and selection bias as applicable.
- Risk controls fail closed when required account, market, authorization or reconciliation inputs are unknown.
- No technical decision can authorize bypassing broker rules, account protections or the project's risk interlocks.

## 8. Repository and change control

- Continue development only on assistant/direct-development.
- Preserve main and arena/mission-1-foundation.
- No force-push, destructive cleanup, branch deletion, merge to main or live release without the required explicit authorization.
- Fetch the current file and blob SHA before updating an existing file.
- Keep commits small, coherent and auditable.
- Update the decision register, coverage matrix and affected control documents together when a governance change alters workflow.
- Record actual validation evidence; local Windows, MetaEditor, MT5 Strategy Tester and broker tests remain NOT_EXECUTED until their outputs are observed.

## 9. Practical operating rule

The project owner may ask questions, challenge a conclusion, provide new objectives or override a product-level direction. However, routine technical decisions are not blocked waiting for the owner to choose among unfamiliar alternatives.

ChatGPT must proceed with the best-supported decision, explain it in accessible Persian outside code, keep code and technical identifiers in English, and clearly identify any remaining owner-only authorization boundary.

## 10. Source basis and applicability

This policy adapts risk-based model-governance principles to a single-owner trading-system research project; it is not a claim that banking regulations directly govern this repository.

Relevant reference:
- Federal Reserve, SR 26-2, Revised Guidance on Model Risk Management (2026-04-17): https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm
- Federal Reserve, Supervisory Guidance on Model Risk Management: https://www.federalreserve.gov/frrs/guidance/supervisory-guidance-on-model-risk-management.htm

The guidance emphasizes documented model purpose and assumptions, conceptual soundness, outcomes analysis, ongoing monitoring, clear roles, and risk-proportionate governance. QUANTFORGE adopts these as engineering controls appropriate to its scale, not as regulatory certification.
