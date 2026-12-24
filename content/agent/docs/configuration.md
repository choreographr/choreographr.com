+++
title = "Configuration"
description = "config.toml, environment variables, paths, and the security model for keys."
weight = 3
+++

The daemon reads config from `$XDG_CONFIG_HOME/choreographr/config.toml` (i.e.
`~/.config/choreographr/config.toml` on most systems). All fields are optional.

```toml
max_turns = 0      # daemon-wide tool-loop budget; 0 = unlimited (default)

[context]
context_file_names = ["AGENTS.md", "CLAUDE.md"]
context_file_max_bytes = 32768
disable_claude_code_prompt = false

[cache_warming]              # prompt-cache warming — off by default (see below)
mode = "off"                 # off | streaming (warm the cache while a tool call blocks)
min_prefix_tokens = 32000    # `tokens`-metered gate: minimum cacheable prefix, in tokens
min_expected_savings = 0.05  # `payg`-metered gate: minimum USD saved per ping
```

> **Note:** Provider-level settings (`base_url`, `streaming`, `retry_*`,
> timeouts, endpoint paths, request format, etc.) have moved to per-account
> overrides in `accounts.toml`. They are no longer read from `config.toml`.
>
> `accounts.toml` is **watched live**: edits are picked up without a restart,
> and affected sessions rebuild their provider clients on the next request.
> MCP servers live in a separate `mcp.json` (see the
> [tools reference](@/agent/docs/tools/_index.md#mcp-servers)).

## Prompt-cache warming

A warm ping re-sends the last request with a one-token output cap to refresh the
provider's prompt cache before its TTL expires, so the next real turn reads the
prefix from cache instead of re-writing it. It is **off by default**, and
whether it pays off depends on how the account is billed, so a per-account
`meter` gates it:

| `meter` | Warms when |
|---|---|
| `payg` | the expected dollar saving clears `min_expected_savings` |
| `tokens` | the cacheable prefix is at least `min_prefix_tokens` |
| `requests` | never — a ping burns request budget and saves none |
| `flat` | never — an unmetered plan saves nothing |
| `unknown` | never (the default) — we do not guess |

The dollar gate is only meaningful under pay-as-you-go; under a monthly or
request-metered plan the binding resource is quota, not dollars, so a ping
actively *costs*. Set `mode = "streaming"` — globally in `[cache_warming]`, or
per account in `accounts.toml` — and a `meter` to opt in.

When enabled, the agent loop spawns a per-request warmer thread that fires while
a tool call is blocking: a single non-streaming, non-retrying re-send of the
just-sent request, bounded to one output token (or `max_tokens: 0` on Anthropic,
its documented cache pre-warm), which never enters the session transcript or
turn state. It is observable through the `choreo_cache_warm_attempts_total` and
`choreo_cache_warm_skips_total{reason}` metrics and the daemon `tracing` logs; no
session event is emitted.

## Environment variables

| Variable | Purpose |
|---|---|
| `CHOREOGRAPHR_SOCKET_PATH` | Override the Unix socket path (default `$XDG_RUNTIME_DIR/choreographr.sock`, or `<temp dir>/choreographr-<uid>/choreographr.sock` when no runtime dir is available) |
| `CHOREOGRAPHR_DB_PATH` | Override the database path (default `$XDG_DATA_HOME/choreographr/state.redb`, i.e. `~/.local/share/choreographr/state.redb`) |
| `CHOREOGRAPHR_MAX_TURNS` | Override `max_turns` (resolution chain: env → config.toml → default `0`) |
| `CHOREOGRAPHR_BASE_DIR` | Relocate the whole instance under one root (same as `--base-dir`) |
| `RUST_LOG` | Log level (overridden by explicit `-v`/`-vv`/`-q` flags) |

A `max_turns` value of `0` means **unlimited** — the agent loop runs until the
model produces a final answer, is cancelled, or hits an error. This is a
daemon-wide cap; individual sessions do not carry their own `max_turns`.

## Transport keys

The machine's transport keys and trust state live in the config directory:

- `transport.sec` — the Noise IK static secret key (32-byte X25519)
- the matching static **public** key is derived from it on load — there is no
  `transport.pub` file — and `choreographr pubkey` prints it as one base64 line
  (the daemon also logs it once at startup) for pinning or enrolling a client;
  `choreographr fingerprint` renders a readable form
- `identity.pk` — the legacy raw identity file; it is an unlock-verification
  fallback, copied into `known_servers.toml` on first use, and it never deletes
  or creates a binding
- `known_servers.toml` — pinned server fingerprints for remote connections
- `authorized_clients.toml` — the daemon's client allow-list
- `mcp.json` — daemon-wide MCP servers (see the [tools reference](@/agent/docs/tools/_index.md)); a project's `.mcp.json` is gated behind trust stored in `trust.toml`

Credentials are encrypted per-credential with the daemon's keystore X25519
public key (derived from the client-held unlock key) and stored in the `redb`
database. Each daemon's keystore is bound to one unlock key held client-side;
the binding is created once via the `BindKeystore` wire path (TOFU-once), and
credentials are decrypted into memory only after an unlock (`/unlock` uses the
stored per-daemon unlock key). See [Security](@/agent/docs/security.md) for
details.

## Local socket and database

The socket path defaults to `$XDG_RUNTIME_DIR/choreographr.sock` (or
`<temp dir>/choreographr-<uid>/choreographr.sock` when no runtime dir is
available; override with `CHOREOGRAPHR_SOCKET_PATH`). Because the local socket
is the fully-trusted domain, it is created `0600` inside a directory only your
user can enter, and on Linux the daemon also rejects any peer whose uid is not
its own.

The database path defaults to `$XDG_DATA_HOME/choreographr/state.redb` (i.e.
`~/.local/share/choreographr/state.redb`; override with `CHOREOGRAPHR_DB_PATH`).
The data directory is created owner-only (`0700`) and the database file is
chmod'd `0600` on every open, so other local users cannot read your transcripts
or tool output. Turn history (conversation text, tool output, reasoning) is
stored zstd-compressed in the `session_turns` table (schema 2, pure-Rust codec);
on the first startup after upgrade the daemon re-encodes existing turns and keeps
a `state.redb.bak-v1` backup (also `0600`).

## Base directory

Paths resolve through the **XDG** directories by default — config in
`$XDG_CONFIG_HOME/choreographr/`, data in `$XDG_DATA_HOME/choreographr/`, the
socket in `$XDG_RUNTIME_DIR`, and logs in `$XDG_STATE_HOME/choreographr/`.

`--base-dir <PATH>` (on every binary — `choreographr`, `choreo-tui`,
`choreo-gui`, `choreo-acp`, `choreo-im` — and equivalent to exporting
`CHOREOGRAPHR_BASE_DIR`) relocates the whole instance under one root instead:

```text
{base}/config/   config.toml, accounts.toml, mcp.json, trust.toml,
                 models-overlay.toml, authorized_clients.toml,
                 identity.pk, transport.sec, known_servers.toml
{base}/data/     state.redb, catalog.bin
{base}/run/      choreographr.sock
{base}/log/      <binary>.log
```

A base adds no `choreographr` segment because its parent is already app-private.
It is **opt-in**: with no `--base-dir` (and no `CHOREOGRAPHR_BASE_DIR`) every
path resolves exactly as before, so existing installs are unaffected.
`CHOREOGRAPHR_DB_PATH` and `CHOREOGRAPHR_SOCKET_PATH` still win over the base for
their one file.

To relocate an existing install, run `choreographr migrate --base-dir <PATH>`
(copies config + data; `--move` moves instead, `--dry-run` previews, `--force`
merges into a non-empty destination). Because the keystore files are copied
verbatim, the server identity is preserved — clients keep their pinned server key
and do not need to re-pair.

## Logs

Every binary writes its own **pid-keyed log file** by default —
`{base}/log/<binary>-<pid>.log` under `--base-dir`, else
`$XDG_STATE_HOME/choreographr/<binary>-<pid>.log` (e.g. `tui-4242.log`), else
the platform temp dir. The first line of every run prints the resolved path.
The daemon and the IM bridge also mirror every event to stderr (so journald
captures them); the GUI and ACP adapter mirror only when their stderr is a
terminal. `--log-file <path>` only chooses the file's location — it never
changes the level and never mutes stderr.

Log files are owner-only, pruned on startup by **age** (one week) — the suite's
own logs and the captured `mcp-*.log` server logs alike — and never contain
payloads: prompts, model output, tool arguments and results, and credentials
are recorded as ids, kinds, lengths, and counts. `RUST_LOG` supplies the
directives when no `-v`/`-q` flag is given; explicit `-v`/`-vv`/`-q` flags take
precedence over it.

## Daemon flags

| Flag | Purpose |
|---|---|
| `-v` / `-vv` / `-q` | Log verbosity (debug / trace / warnings); takes precedence over `RUST_LOG` |
| `--log-file <path>` | Choose the log file's path (the level is unchanged and stderr stays mirrored) |
| `--auto-exit` | Shut down gracefully when the last client disconnects |
| `--base-dir <PATH>` | Relocate the whole instance (config, data, socket, logs) under one root |
| `--metrics-addr <addr>` | Serve an OpenMetrics endpoint (see [Monitoring](@/agent/docs/monitoring.md)) |

## Slash command reference

See the [Slash commands](@/agent/docs/slash-commands.md) page for the full list of
commands available in `choreo-tui`.
