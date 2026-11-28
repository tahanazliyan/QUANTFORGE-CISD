# QF-REPO-001 — Canonical Document Ownership Matrix

- Evidence ID: QF-REPO-001-EV-02
- Historical snapshot: integration HEAD 1a81f83ec12429cda774a885d576e1d970342d3d (PR #30 merge, 2026-11-28)
- Historical repository-quality checkpoint: e20d0b2adb54833316b44fd24d565a8e2a08e910
- Latest second-pass audit source checkpoint before this documentation package: 2ee47170d6c67e00a86933dad3b20a864b3ceb2f
- Status: ACTIVE INTEGRATION OWNERSHIP BASELINE

## 1. Ownership rules

Exactly one canonical document owns each normative subject. A document may summarize another subject only by reference. README, Handoff, Knowledge Index and File Catalog are not independent policy sources.

## 2. Ownership matrix

| Domain | Canonical owner | Scope | Supporting documents |
|---|---|---|---|
| Product scope | QUANTFORGE_PRODUCT_MASTER_SPECIFICATION_FA.md | Product identity, outcomes, boundaries, approved product decisions | Workbench Charter, System Architecture |
| Workbench product | QUANTFORGE_WORKBENCH_PRODUCT_CHARTER_FA.md | Workbench identity, capability domains, product-level constraints | Product Master, System Architecture |
| System architecture | QUANTFORGE_SYSTEM_ARCHITECTURE_FA.md | Components, interfaces, deployment, trust zones, persistence, runtime boundaries | Workbench Charter, engineering roadmap |
| Company governance | QUANTFORGE_COMPANY_OPERATING_MODEL_AND_LOCAL_EVIDENCE_PIPELINE_FA.md | Roles, authority, responsibilities, company operating model | Decision Register, Development Governance |
| Decision authority | QUANTFORGE_DECISION_REGISTER_FA.md | Decision IDs, status, short normative statement and canonical rationale pointer | Canonical rationale documents |
| Arena exchange | QUANTFORGE_ARENA_OFFLINE_WORKSPACE_AND_ARTIFACT_EXCHANGE_PROTOCOL_FA.md | ZIP format, quarantine, validation, staging, promotion and Arena boundaries | Workbench Charter, Development Governance |
| Repository development/release governance | DEVELOPMENT_AND_VALIDATION_GOVERNANCE.md | QF-GOV-002 direct routine integration, QF-GOV-001 exceptional PRs, validation and owner-controlled main release | Arena Exchange Protocol, Company Model, Decision Register |
| CISD engineering | QUANTFORGE_CISD_ENGINEERING_ARCHITECTURE_AND_ROADMAP_FA.md | CISD dependency graph, specialist engineering sequence and domain work packages | Strategy specification, requirements, schemas |
| Strategy semantics | docs/03_STRATEGY/CISD_STRATEGY_SPECIFICATION.md | Normative CISD rules only after explicit approval | RP decision records and schemas |
| Requirements | docs/04_REQUIREMENTS/CISD_REQUIREMENTS_REGISTER.md | Requirement IDs and acceptance traceability | Product Master, Strategy Specification |
| Contracts and schemas | docs/04_SCHEMAS/ | Typed data/event contracts and schema definitions; one file per bounded contract | Validation tools and evidence |
| Validation evidence | docs/08_VALIDATION/ | Test scope, exact commit, environment, commands, results and limitations | tools/cisd-validation, tools/local-validation |
| Current state | QUANTFORGE_CISD_CURRENT_SESSION_HANDOFF_FA.md | Latest operational snapshot only | Decision Register, Knowledge Index |
| Knowledge navigation | QUANTFORGE_CISD_PROJECT_KNOWLEDGE_INDEX_FA.md | Where information belongs and how to navigate | All canonical owners |
| File inventory | QUANTFORGE_FILE_CATALOG_AND_SYSTEM_MAP_FA.md | Physical inventory, path family, file lifecycle and ownership pointers | Git Tree and canonical owners |
| Repository introduction | README.md | Short project summary and navigation only | All canonical owners |
| Room continuation | 00_QUANTFORGE_NEXT_ROOM_PROMPT_FA.md | Boot instructions and links to current canonical state | Handoff and Knowledge Index |

## 3. Ownership relationships adopted by PR #30

- Workbench is a new canonical product charter, not a duplicate Local Control Center specification. Existing LOC specifications become subsystem requirements and implementation history under Workbench.
- The System Architecture owns technical decomposition; Workbench Charter owns product capabilities and boundaries.
- Arena Exchange Protocol owns ZIP intake/quarantine/security; Development Governance owns direct integration, exceptional PRs and release lifecycle under QF-GOV-002.
- File Catalog and Knowledge Index do not create or approve technical decisions.
- Historical AI/Agent Runtime documents cannot override the selected Arena Workspace workflow.

## 4. Status

This matrix was included in PR #30, which GitHub confirms CLOSED / MERGED into assistant/direct-development at commit 1a81f83ec12429cda774a885d576e1d970342d3d on 2026-11-28. It is the active ownership and navigation baseline on that integration branch. It does not itself implement Workbench, authorize Arena execution, approve strategy semantics or authorize trading operations.

## 5. Current direct-integration ownership — 2026-11-28

- Canonical routine delivery decision: QF-GOV-002 in Development & Validation Governance section 18 and Company Operating Model section 12.
- assistant/direct-development is the single normal development/integration branch; routine task branches and PRs to the integration branch are not created.
- Alice owns technical review, scope/acceptance validation and eligible direct integration within delegated scope; Arena is an untrusted ZIP producer without GitHub write/approval/merge authority.
- main remains the owner-controlled release baseline; a PR to main requires explicit Taha release-candidate authorization, successful exact-SHA CI and owner release approval.
- The matrix is an ownership map, not evidence that Workbench or Arena ZIP importer is implemented.

## 6. Latest live source and second-pass ownership checkpoint — 2026-11-28

- Exact source commit read for the semantic/traceability second pass: 2ee47170d6c67e00a86933dad3b20a864b3ceb2f.
- Recursive Tree: 173 entries; 153 blobs/files; 20 directory entries; 3,152,424 blob bytes; truncated=false.
- The canonical owners in §2 were compared with the live Tree and current Workbench/Company/Arena/Governance documents. No duplicate normative owner was identified in the audited domains.
- The Local Control Center/LOC requirements are subsystem-level inputs to Workbench, not a separate product shell. Workbench Charter owns product capabilities; System Architecture owns technical decomposition; Arena Exchange Protocol owns ZIP intake/quarantine; Development Governance owns Git integration/release lifecycle.
- Current owner boundaries: Taha owns product/capital/account/release authority; Alice owns delegated architecture/technical review and direct integration; Arena is an untrusted ZIP producer without GitHub write/approval/merge authority.
- This ownership map does not prove server-side branch protection, application implementation, Arena ZIP importer implementation or trading readiness.
