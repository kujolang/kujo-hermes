# Authorization hardening, 2026-11-29

Baseline commit `ae2f0a25f94145011c64b09ccb7dd3380182af7f`. This pass used repeated source inspection of the authorization and subprocess boundaries and focused regression checks.

Reviewed native human approval from preflight through execution and the Muzzle routing contract. Both steps now use the same input defaults and plan digest. The Muzzle policy is separated from workflow data.

Fixtures check approval for an omitted Watchdog URL with a configured operator endpoint, denial when the planned working directory changes, and the Muzzle planner’s option boundary. The pinned Muzzle revision completed its safe `hello` workflow with the new layout. Verification covered `python -m unittest discover -s tests` and the pinned Hermes host harness.
