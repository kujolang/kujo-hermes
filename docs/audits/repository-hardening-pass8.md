# kujo-hermes security hardening follow-up, November 29, 2026

Audited `main` from `d1e6bb9e02414015f2729905749f3be1b3775396` through code commit `7579520fdf888020006acc9eac96c801813d65e7`. The review covered Hermes native approvals and commands, bounded evidence and subprocesses, Watchdog credential scope and distribution.

| Priority | Area | Finding | Evidence | Correction and status |
|---|---|---|---|---|
| P0 | Loopback transport deadline | The prior transport applied socket inactivity timeouts, which did not place a whole-request bound on Watchdog responses. | `kujo_hermes/network.py` and `tests/test_hardening.py` | Fixed. Use a direct loopback connection and monotonic five-second deadline across connect, headers and bounded body reads. Shut down timed-out sockets. Preserve redirects rejection, operator-origin checks and receipt contracts. |

## Coverage

Reviewed relevant trust boundaries, input and path handling, failure and resource bounds, concurrency and retry behavior, public contracts, dependencies, fixture checks, package verification and documentation. Prior reports retain the broader inventory. Cleanup, benchmarking and model-context measurements fell outside this security pass. No other repositories require coordinated changes.

## Verification

Baseline `python3.11 -m unittest discover -s tests -v` passed 67 tests. Candidate passed 68. `python -m build`, wheel and archive checks, and `python tests/hermes_e2e.py --sources <six exact checkouts> --kujo <Kujo 1.10.0> --isolation host` passed with pinned Hermes v0.23.0. `pip-audit --strict --no-deps -r <resolved runtime requirements>` reported zero advisories. `git diff --check` passed.
