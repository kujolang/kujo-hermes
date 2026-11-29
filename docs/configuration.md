# Configuration

Settings live only in the active Hermes profile at `plugins.entries.kujo-hermes.settings`. Repository files cannot grant trust or configure executable sources. Restart or reload after changing settings; use `kujo_discover(refresh=true)` to reload catalog contents.

| Setting | Default | Meaning |
|---|---|---|
| ecosystem_root | empty | Absolute directory of canonical source checkouts named by repository |
| kujo_bin | kujo | Absolute runtime path recommended; version checked before execution |
| trusted_workspaces | [] | Exact absolute roots; descendants are not automatically separate trusted repos |
| profile | essentials | essentials, review, ship, full |
| timeout_seconds | 240 | 1–900 seconds per child process |
| max_output_bytes | 524288 | Combined stdout/stderr bound, 1024–4194304 bytes |
| extension_catalogs | [] | Absolute operator-reviewed JSON catalog files, 2 MiB each; max 1000 total entries |
| denied_abilities | [] | IDs excluded even from Full |
| secrets | [] | Explicit uppercase secret names fetched from Hermes secret scope and passed to children |

Normal installation needs only the source root, runtime path and workspace list. Optional live provider operations may require `PACKWRITE_API_KEY`, `OPENAI_API_KEY`, or `WDG_API_AUTH_TOKEN` through Hermes's profile secrets. The plugin does not inspect shell environment values, `.env`, auth JSON, keychains or CLI credential stores. Trust the tool sources and repository configuration before allowing execution. `WDG_API_AUTH_TOKEN` is reserved for the Watchdog transport. Set `watchdog_url` in the Hermes plugin settings if the authenticated listener uses a different literal loopback HTTP origin from `http://127.0.0.1:7700`. Each Watchdog request has a five-second deadline, including response headers and body.

## Dynamic extension contract

The `definition` follows the canonical `kujo.ability/v1` contract. The `binding` is specific to this Hermes adapter. The operator supplies it outside the workspace. New definitions are available after explicit refresh in Full, without plugin code changes.

```json
[
  {
    "definition": {
      "schema": "kujo.ability/v1",
      "id": "kujo.example.repository.inspect",
      "version": "1.0.0",
      "description": "Inspect repository through an operator-installed canonical tool.",
      "input_schema": {"type":"object","properties":{},"additionalProperties":false},
      "output_schema": {"type":"object"},
      "effects": [{"kind":"read","resource":"kujo.example.repository"}],
      "idempotency": {"mode":"intrinsic"}
    },
    "binding": {"argv":["/absolute/path/to/canonical-tool","inspect","{workspace}"]}
  }
]
```

Supplied and default-expanded inputs must each fit within 64 KiB of compact UTF-8 JSON. Supplied input is validated first; optional top-level defaults are then applied and the resulting object is validated again. Defaults cannot bypass property types or object-wide constraints. Required properties must still be supplied. Boolean property schemas are supported.

Each argument is a literal token or whole-field placeholder. Objects and lists become a single JSON argument. The adapter does not interpolate shell strings. Every extension requires human approval, regardless of its declared effects; adding a file grants no permission to execute it. Duplicate IDs, invalid definitions/schemas, remote schema references and relative executables reject the whole refresh. A failed refresh leaves the prior validated snapshot intact.

The bundled catalog shows Abilities even when their dependencies are missing. Installing a canonical tool at its configured source path makes its existing operation available immediately. New definitions need an extension binding reviewed by the operator. Kujo has no universal production catalog or CLI protocol across all tools.

## Results and lifecycle

`kujo_execute` needs `ability`, `input` and absolute `workspace`. Optional `background:true` returns an invocation ID immediately after approval. Poll `kujo_status`; set `cancel:true` to terminate the owned process group. Cancellation already requested before process creation prevents the subprocess from starting (`exit_code:null`). If a background thread cannot start, its execution slot is released. The adapter neither retries automatically nor replays CLI results by idempotency key. If an external operation times out, inspect evidence before retrying.

`kujo_receipts` without an ID lists at most 50 records. With an ID it verifies the whole record and returns `limit` characters (up to 12000), `offset`, and `next_offset`. Receipt storage is capped at 32 MiB per record, independently of `max_output_bytes`, so JSON escaping and later reductions of the process output limit do not make existing receipts unreadable. Oversized records fail explicitly; evidence is never silently truncated. Structured subprocess output supports up to 128 nested object/array levels. Deeper output fails explicitly and keeps the bounded raw stdout, stderr and exit code in a verifiable receipt instead of attempting unsafe recursive processing. Error messages are bounded to 8192 characters; output-schema failures retain the command result in the receipt. Full evidence stays in the active profile's plugin data directory. Updates do not erase it. Canonical tools' own receipts remain in their workspace artifact directories. Receipts are published atomically only after a successful write and file sync. If persistence fails after execution, the response reports `receipt_persisted:false`, an invocation ID and the storage error; it does not claim a receipt exists or retry execution. Background storage failures can be read with `kujo_status` while the completed job is retained (until a subsequent execution prunes completed jobs, or plugin unload). Inspect canonical artifacts before deciding whether to retry an operation whose effects may already have occurred.

## Troubleshooting

- **Unsupported runtime:** PATH may select an old Kujo; set `kujo_bin` to the intended absolute executable. Doctor reports the resolved version.
- **Missing source:** run source installer with `--only <repository>`, or correct `ecosystem_root`. Setup refuses dirty or differently pinned checkouts.
- **Untrusted workspace/path escape:** add the exact real repository root as an operator; do not broaden trust to a home directory.
- **No matching approval:** use an interactive Hermes session with manual approvals. Automatic approvals cannot authorize operations that change state.
- **Downstream approval denied:** complete that product's authorized operator setup. Hermes consent does not replace a product's own permission system.
- **PackWrite path error:** outputs must be relative within the workspace; the adapter preserves this upstream restriction.
- **Lens browser missing:** install Lens's pinned dependencies/browser using its canonical instructions; no browser download happens on plugin load.
- **Workcell cannot start:** run its doctor; install Git, jq, Docker/Podman and the approved local image. The plugin does not pull images automatically.
- **Catalog validation dependency download timeout:** retry with network access to PyPI. Source/manifest validation passing alone does not prove clean dependency installation.

## Native setup

On Hermes's default in-process plugin mode, `hermes kujo setup --trust-workspace .` checks the installed Kujo version, fetches the pinned source catalog, and saves settings through Hermes's configuration writer. Run it from the exact Git repository root you want to trust. The command preserves unrelated settings, denied Abilities, secrets configuration and existing trust grants. It refuses malformed or managed configuration, changed source checkouts, and concurrent changes to Kujo settings. Failed new fetches leave no partial target checkout.

A new configuration selects `full`; existing profiles keep their chosen exposure. Trust and approvals remain separate. `--dry-run` checks prerequisites without fetching sources or saving settings. `hermes kujo doctor` reports optional dependencies. Hermes's isolated plugin host omits plugin CLI registration; use the manual configuration in the README for that mode. Setup is an operator CLI command, not a model-callable tool.
