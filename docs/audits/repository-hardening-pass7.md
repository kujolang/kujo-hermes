# kujo-hermes security hardening, November 29, 2026

The `main` review starts at `ee45d2e13642034f67a2cff74c53a67e56f698ea` and ends at code commit `3bee67027828e325aaa1bd9a94d9f065d821867b`. Kujo Hermes exposes a profile of local canonical Kujo Abilities through the Hermes plugin registry and native approval gate.

## Findings

| ID | Priority | Area | Finding | Evidence | Correction | Status |
|---|---|---|---|---|---|---|
| HERMES-1 | P0 | Watchdog credentials | Both the local Ability input and the ambient subprocess secret set could influence where the Watchdog credential traveled. | `kujo_hermes/config.py`, `kujo_hermes/network.py`, `kujo_hermes/service.py`, `plugin.yaml` | Add an operator-owned `watchdog_url` setting, use it as the default, and bind the transport token to its origin. Keep that token out of Kujo child environments. | Fixed |

## Coverage and compatibility

Reviewed the catalog and input schemas, native approval identity and one-use grants, workspace confinement, isolated child execution, secret providers, receipt bounds and redaction, and package provenance. The new setting defaults to `http://127.0.0.1:7700`. Existing Ability and receipt schemas and unauthenticated loopback calls are preserved.

The security-only scope covered input and path admission, process and filesystem resource bounds, failure handling, state and concurrency, public contracts, dependencies, tests, CI, and documentation where they intersect these boundaries. Reviewed discovery, schema registration, retries, handoffs and output limits for security effects. General cleanup, performance tuning and token measurements were outside scope. No package version or source pin changed.

## Verification

`python3.11 -m unittest discover -s tests -v` passed 67 tests at baseline and candidate. Candidate `python -m build`, `scripts/check-wheel.py`, `scripts/package-release.py`, and `scripts/check-release.py` passed. `pip-audit --strict --no-deps` found zero advisories in the five resolved application dependency packages. `git diff --check` passed. The older ambient Hermes installation lacked the approval-context API. The pinned Hermes v0.23.0 at `2bd378ed1b8d6bf2192cb26e0a55ff3091e6bd19` passed `python -m hermes_cli.main plugins doctor <unpacked release>` and `python tests/hermes_e2e.py --sources <six exact checkouts> --kujo <Kujo 1.10.0> --isolation host` on Python 3.14.10.

Host and runtime checks use disposable workspaces and offline workflows.
