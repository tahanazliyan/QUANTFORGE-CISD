# QUANTFORGE Arena Package Inbox

This directory is the Owner-controlled transport inbox for Arena-produced ZIP packages.

## Upload procedure

1. Upload one package ZIP per Git commit to this directory on assistant/direct-development.
2. Do not unpack, rename, or edit the Arena ZIP after upload. Preserve the original filename and bytes.
3. A push containing one root-level ZIP starts the QUANTFORGE Arena Package Bridge workflow automatically. Upload exactly one ZIP per commit; multiple ZIPs in one commit fail closed.
4. The workflow validates ZIP structure and CRCs, rejects unsafe paths, symlinks/special files, encrypted entries, unsupported compression, duplicate/case-colliding path components (including implicit parent directories), and packages exceeding configured size/count limits. It then extracts the files into a review bundle and publishes a 14-day GitHub Actions artifact.
5. The original ZIP remains in this inbox. The extracted artifact is a transport copy for Alice's inspection, not a canonical source tree or an approval boundary.

## Security and authority

- The bridge has contents: read permission only. Checkout credentials are not persisted.
- It treats every ZIP as untrusted data. No payload, script, test, installer, or executable is run by the bridge.
- The artifact report records the source commit and SHA-256. Alice must independently inspect package manifests, hashes, allowlists, code, tests, and scope before any integration decision.
- Extraction PASS means transport integrity and safe extraction only. It does not mean technical review PASS, mission acceptance, integration approval, or release authorization.
- Taha remains the Project Owner and final acceptance/release authority. The workflow does not modify main, commit extracted files, or integrate Arena payloads.
- One ZIP per commit is required so each bridge run has one unambiguous source package. If multiple ZIPs are uploaded in one commit, the workflow fails closed.

## Current package status

A workflow run and downloadable review artifact are required before a ZIP is marked available for Alice's review. The presence of a ZIP in this directory alone is not evidence that the bridge has completed.
