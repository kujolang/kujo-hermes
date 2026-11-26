# Repository hardening, November 26, 2026

Baseline `bfa94ad` on `main` passed 64 tests on Python 3.11.16. This pass covers the native approval hooks, catalog, child execution and evidence interfaces, source trust, and distribution checks.

| Priority | Finding and correction |
|---|---|
| P0 | The approval cache previously matched requests by their digest alone. It now also requires the originating native session and task, keeps the original five-minute lifetime, rejects duplicate outstanding requests in that scope, and consumes grants once. Native fixture drivers now send the host identifiers through the hook and registry like Hermes does. |
| P0 | A child Kujo command could resolve a module from the invocation workspace ahead of the selected tool source. The environment now enables Kujo's isolated imports and clears the caller's module path. The working directory still supplies operation inputs and outputs. |
| P0 | Receipt reads could open a special file, including a FIFO that would block waiting for a writer. Catalogs, evidence files, and receipts now use bounded reads tied to a regular open file descriptor. |
| P1 | Artifact hashing held each whole file in memory, and receipt listings sorted the full history. Hashing now streams through 64 KiB reads. Listings retain only the requested recent entries and resolve timestamp ties by receipt name. |
| P1 | Hosted CI resolved action tags and Hermes release tags at execution time. Actions use exact revisions with read-only repository permissions, and each Hermes tag is checked against its exact commit before use. |

## Coverage

- Repository and baseline review covered the plugin and both native hook paths, entry-point schemas, config and source setup, command planning, Watchdog, packaging, docs, and both verification workflows.
- Complexity and resources were reviewed across the approval cache, four active jobs, POSIX child cleanup, redaction, bounded input/output, artifact hashing, and receipting. The plugin now serializes each final redacted receipt once. Receipts still require operator-managed retention.
- The six native tools, compact discovery and paged output retain their schemas and receipt format. Error tests cover missing sources, malformed input and output, cancellation, timeout, failed writes, unexpected output depth, trust failures, and approval rejection. Host callers of approval-required operations must provide a session identity through the native dispatcher.
- Source trust, root checks, isolated module resolution, configurable secret scope, fixed telemetry transport, atomic receipts, and package permissions were reviewed. The POSIX plugin still executes operator-selected trusted code on the host.
- Dependency and release review retained the bounded Python dependency, exact companion source lock, and owning Hermes interfaces. Distribution checks cover an installed wheel and a reproducible native archive. Existing demo media serve linked documentation and release evidence. Host fixtures now omit that media and build output from the temporary runtime copy.

## Verification

- `python -m unittest discover -s tests -v` passed all 67 tests on Python 3.11.16 and 3.14.9. Added regressions check scoping, expiry and duplicate approval handling, strict artifact budgets and digests, and regular-file receipt reads and listings.
- `tests/hermes_e2e.py --isolation host` passed on the official Hermes v0.22.7 and v0.23.0 sources using official Kujo 1.8.0 and six exact companion source revisions from `catalog/sources.lock.json`. Isolated host checks covered approval and denial, six canonical operations, receipts, failure, and unload. In-process `demo/checkout/run.py --test-decisions` also passed against both hosts, with two passes and one failure before the correction and three passes after.
- `python -m build`, `scripts/check-wheel.py`, `scripts/package-release.py`, and `scripts/check-release.py` passed. The installed wheel loads all 51 Abilities and runtime resources. The native archive passes the size and reproducibility checks. `git diff --check` passed.
- On Intel macOS with Python 3.11.16, nine warmed samples on an 8 MiB fixture returned identical artifact hashes and sizes. Median elapsed time was 25.608 → 25.313 ms and peak traced Python allocation was 8,394,788 → 138,628 bytes. Listing the latest 20 of 5,000 receipts with distinct timestamps returned identical IDs, with median elapsed time 47.241 → 30.765 ms and peak traced allocation 2,591,698 → 5,824 bytes.

The native tests used deterministic operator decision fixtures and did not call a model. Existing installation, platform, and external-service limits continue to apply.
