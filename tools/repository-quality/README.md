# QUANTFORGE Repository Quality Validator

## Scope

The standard-library validator checks:

- Markdown inline/reference links, bare HTTP(S) autolinks, and raw HTML `href` / `src` targets.
- Local Markdown heading fragments, including Unicode headings, duplicate heading suffixes and explicit HTML/Markdown IDs.
- JSON syntax for every tracked repository `.json` file (excluding common virtual-environment/cache folders).

It reports external HTTP(S) references, including bare autolinks, but does not fetch them. External URL reachability is an explicit separate audit task.

The companion `inventory_external_urls.py` tool uses the same Markdown/HTML extraction functions to print a deduplicated resource inventory, grouped by source file. URL fragments are removed for resource deduplication; paths and queries are preserved. It performs no network requests.

It does not validate JSON Schema semantics, application/runtime behavior, CISD market/strategy semantics, MQL5 compilation, SAST or dependency vulnerabilities.

## Run locally

```powershell
python tools/repository-quality/validate_repository.py --root .
$LASTEXITCODE
```

The same command runs in GitHub Actions.

## GitHub Actions

`.github/workflows/repository-quality.yml` runs on every push to `assistant/direct-development`. It also runs on PRs targeting `main`, reserved for owner-authorized release candidates under QF-GOV-002.

The workflow uses Python standard library only, an immutable `actions/checkout` commit SHA, `persist-credentials: false`, `contents: read`, one Ubuntu job and a five-minute timeout.

CI is a narrow automated check. Alice's internal technical review and Taha's explicit release authority remain separate controls.
