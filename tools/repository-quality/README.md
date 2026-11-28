# QUANTFORGE Repository Quality Validator

This standard-library-only validator provides a deterministic baseline for repository documentation and JSON files.

## Run locally

From the repository root:

```powershell
python tools/repository-quality/validate_repository.py --root .
$env:PYTHONPATH = "tools/repository-quality"
python -m unittest discover -s tools/repository-quality/tests -v
```

On POSIX shells, set `PYTHONPATH=tools/repository-quality` for the unit-test command.

## What it checks

- UTF-8 Markdown files are readable.
- Relative targets in simple inline Markdown links and reference definitions resolve to files or directories with `README.md` / `index.md`.
- Relative targets cannot escape the repository root.
- Every repository `.json` file parses as JSON.
- Unit tests cover link extraction, code-block exclusions, path traversal, directory targets, missing files and malformed JSON.

## Explicit non-goals

This baseline does not validate heading anchors, raw HTML `href` / `src` attributes, external URL availability, JSON Schema semantics, Python/MQL5 runtime behavior, trading rules, secrets, dependency vulnerabilities or security configuration. Passing this check is not a product acceptance decision or trading authorization.

## GitHub Actions

`.github/workflows/repository-quality.yml` runs the validator on pull requests targeting `assistant/direct-development` and on pushes to `assistant/direct-development`. This avoids a duplicate `push` run for feature-branch PR commits. The workflow uses a full commit SHA for `actions/checkout` and grants only `contents: read`.
