# Changelog

## 0.1.1 - 2026-12-23

- Pin the official Kujo 1.11.0 runtime for host CI.

- Share operator defaults between approval and execution, bind approvals to the planned working directory and adapter environment, and pass Muzzle workflow arguments as literal data.

- Apply the Watchdog deadline to the full local request and response.

- Bind authenticated Watchdog calls to the operator’s loopback origin and keep its token out of Kujo subprocesses.

- Bind native approvals to the originating Hermes session and task and expire grants five minutes after preflight.
- Isolate Kujo imports from the invocation workspace and bound local catalog, receipt and artifact reads to regular files.
- Pin CI actions and verify Hermes source revisions before compatibility tests.

## 0.1.0

- Six native Hermes tools for discovery, inspection, execution, status, receipts and diagnostics.
- Canonical Ability schemas and profiles, direct CLI calls and dynamic bindings reviewed by the operator.
- Native human approvals, workspace trust, process limits, cancellation and verifiable receipt hashes.
- Source installation, real Kujo and Hermes tests, marketplace drafts and a reproducible demo script.

### Release hardening

- Include catalogs, Skills and the pinned source installer in non-editable Python packages.
- Redact configured secrets in JSON object keys as well as values, preserving colliding entries.
- Ship a deterministic native plugin archive and checksums; verify installed packages and archives in CI.
