# Issue #247 Pi batch runner

`zircon_batch_runner.py` provides a fixed allowlist, SQLite queue, single-worker lease, two-attempt retry, bearer-protected claim/callback endpoints, idempotent callback receipt, and a worker that invokes Grok Bot's **local Pi** using the Tuzi model. It never invokes the SVC Grok wake webhook. A failed batch can be explicitly requeued after correcting its environment with `retry <batch_id>`; the retry is recorded as a new attempt budget and does not rewrite the old result.

Reliability details:

- The worker writes every result to a private, atomic outbox file before attempting callback. A disconnected or sleeping worker drains this outbox after restart and does not claim another batch while delivery is pending.
- Broker leases expire into a callback grace window. The original attempt ID remains valid during that window, so a late callback can finish the batch instead of causing an unnecessary second execution. A callback racing with a new claim is rejected by a conditional transaction.
- The Pi prompt runs a generated wrapper through Bash. The wrapper records the actual reviewed command exit code in machine-readable `result.json`; natural-language Pi output is never used to infer PASS.
- Malformed or stale outbox records are moved to `outbox/rejected/`; transient network failures stay queued for retry. `--once` returns 75 when a callback is not durably accepted.

## Pilot verification

```sh
python3 scripts/test_zircon_batch_runner.py
```

The ten manifest entries are three existing isolated test executables, five distinct component Release build gates, and two additional Windows-targeted rendering-check build gates. The last two prove compilation only; they require Windows/DX11 to execute. Build gates are not game-behavior tests. Do not report ten feature-test batches unless the project is further partitioned into ten distinct behavior suites. The repository has five `*Checks.csproj` projects: three cross-platform executables under `Tests/`, one Windows renderer under `Tools/`, and one Windows label-renderer under `Tools/`.

## Runtime security model

- Broker binds only an explicit Tailscale IPv4 address and checks the exact worker peer IP plus a 48-byte random bearer token.
- The tailnet encrypts the HTTP link; public interfaces are never used.
- Token files must be mode 0600. SQLite parent directory must be mode 0700; database is mode 0600.
- Worker accepts only compiled-in batch IDs and exact project paths; caller-controlled shell commands are rejected.
- Worker requires a clean worktree at the requested source SHA before starting Pi.
- Pi is pinned to Tuzi `gpt-6.1-terra`, with Bash tool only. Grok cloud Agent is not called.
- Results are capped at 2,000 characters; endpoint bodies at 8 KiB. No request bodies or secrets are logged.
- Deploy systemd unit templates only after the target Tailscale addresses, SSH reachability, source SHA, and token handoff are verified. Keep environment and token files private.
- Broker startup loads the manifest into a fresh/compatible DB and refuses to mix source SHAs. Worker drains the durable outbox before claiming work, then loops through pending allowlisted jobs; after an accepted callback it polls for the next one.

The templates under `systemd/` are not yet installed. Before enabling them, create private (`0700`) state directories on both machines, generate the broker token with `init-token` on PVE, transfer it directly over an authenticated Tailnet channel without displaying it or placing it in command arguments/history, and write the same value to the worker token file. Create PVE `broker.env` with `PVE_TAILSCALE_IP` and `GROK_BOT_TAILSCALE_IP`; create worker `worker.env` with `PVE_TAILSCALE_IP` and `SOURCE_SHA`. Both env files must be `0600`. Then install each unit in that user's `~/.config/systemd/user`, reload the user manager, and enable it. The broker enqueues the manifest at startup. Do not enable until Pi worker connectivity and token permissions are verified.

The worker template requires a small checkout of this report repository at `~/zircon-batch-runner`, plus the already existing clean Zircon worktree. It does not clone or modify the Zircon primary worktree. The outbox is `~/.local/state/zircon-batch-runner/outbox`; preserve it across worker restarts.
