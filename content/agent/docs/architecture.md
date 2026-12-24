+++
title = "Architecture"
description = "Threading model, workspace topology, and where to find the deep dive."
weight = 9
+++

The full architecture deep-dive lives in the repository at `ARCHITECTURE.md`.
This page is a short orientation.

## Client/server topology

Choreographr separates the daemon that runs sessions from the clients that
connect and disconnect at any time.

![Architecture diagram: a Choreographr daemon with terminal and desktop clients, another daemon connecting as a client for session handoff, model providers, and the RISC-V VM sandbox and redb database inside it](/architecture.svg)

- The client can run on the same computer as the daemon (via a local Unix
  socket), or the daemon can live anywhere on your local network or the
  Internet.
- `choreo-tui` starts a local daemon automatically when it cannot reach one.
- When connecting remotely, clients use **Noise** encrypted TCP — **IK**
  against the server key the client has pinned, or **XX** for first contact,
  when the client does not yet know the server's key.
- Because the daemon can live anywhere and is reachable over encrypted TCP, it
  can be driven from mobile devices too — e.g. chatting with your agent on the
  go via the `choreo-im` Telegram bridge.
- Daemons will also be able to connect to each other — acting as a client of
  another daemon to hand off sessions over Noise encrypted TCP and deploy work
  elsewhere (planned; not yet implemented).

The primary client is **`choreo-tui`**, a full-screen terminal UI; `choreo-gui`
(desktop/Android/iOS), `choreo-im` (instant-messaging bridge) and `choreo-acp`
(ACP bridge) are the other clients in development.

Client/server communication is encoded with [MessagePack](https://msgpack.org/)
in **named** mode (via `rmp-serde`) — struct field names and enum variant names
are part of the wire format, making the self-describing, compact binary format
safe for the future mobile, web, and third-party clients it is designed to
serve. Postcard remains only on internal Rust-only channels: the RISC-V
VM↔host protocol and encrypted credential storage.

## Threading model

The codebase uses **no async code** — it runs on real kernel threads with event
loops and message passing, and stays event driven without polling. Mutable
state is not shared between threads (except for the message passing); the
daemon's shared mutable state is kept to a few deliberate, localized exceptions
rather than being the design's backbone. All I/O uses blocking `std` APIs on
dedicated threads:

```
main()
├── listener thread — UnixListener accept loop
│   └── per client: spawns client_thread
├── metrics HTTP thread — (optional) serves /metrics
├── command thread — DaemonCommand receiver loop
│   └── owns DaemonState (exclusive access)
├── per-session threads — one per active session
│   └── owns SessionState (exclusive access)
└── main thread — polls shutdown flag, orchestrates exit
```

This keeps the mental model simple — each thread owns its data — and avoids the
complexity of async cancellation. The one exception is the optional
`blockchain` feature: the `choreo-blockchain` crate (linked only then) holds a
tokio sidecar runtime for its async alloy/subxt clients, and the daemon calls
its synchronous `execute_*` entry points (which `block_on` internally). The
daemon also runs a platform **power-events** monitor thread (suspend/resume,
`choreo-power-events`) and tracks live provider sockets in `choreo-sockreg`, so
a cancel or a system sleep can force-close a wedged connection.

`choreo-tui` is entirely event driven and runs in immediate mode: the terminal
repaints the moment a keystroke or networking event arrives, with no maximum
framerate and O(1) scrolling and O(1) streaming.

## Request flow

```
RunInput received
  └► validate session, check active requests
     └► tool-call loop (daemon-wide cap, default 0 = unlimited):
        1. build system content (skills + context, fingerprint-cached)
        2. send messages + tools → model
        3. receive response
        4. if tool_call → execute tool → repeat
        5. else → emit final text, Done
```

Concurrent tools are dispatched across multiple OS threads in parallel;
session-config tools (`load_tools`, `unload_tools`, `set_working_dir`) run
serially to preserve ordering.

## Workspace topology

Twenty crates in a single Cargo workspace (resolver = "3") — nineteen member
crates plus the workspace-root `choreographr` package, which declares only the
daemon binary. The two
foundational crates — `choreo-proto` (the wire format) and `choreo-keystore`
(credentials) — have no workspace dependencies; `choreo-transport` builds on
`choreo-proto`, and `choreo-client-core` and the daemon sit on top, with the
clients and bridges (`choreo-tui`, `choreo-gui`, `choreo-im`, `choreo-acp`,
`choreo-mcp`) as leaves.

| Crate | Description |
|---|---|
| `choreographr` | Workspace root — declares only the daemon binary, selected by `default-run` (`cargo run -p choreographr` / `cargo install choreographr`); workspace `default-members = [".", "choreo-tui"]` keeps a bare `cargo build` at the root producing daemon + TUI |
| `choreo-daemon` | The core engine — binary `choreographr`. Unix socket server that validates credentials, manages persistent sessions (with sub-sessions and working directories), runs requests with a tool-call loop, and streams responses. Daemon-to-daemon session hand-off is planned but not yet implemented |
| `choreo-ai-protocols` | Provider protocols — OpenAI-compatible, Anthropic Messages, and Google Gemini clients, the `ProviderClient` trait, the image-generation adapters, and the provider catalog (208 providers) |
| `choreo-blockchain` | Blockchain tools — EVM (alloy) and Substrate/Polkadot (subxt) read-only queries plus the tokio sidecar runtime they run on; pulled in by the daemon's `blockchain` feature (off by default) |
| `choreo-content` | Choreographr Coordination Platform client — publish/retract items, revisions, profiles, and account pins against a Substrate content registry (content on IPFS, revisions via an event indexer, signed writes on a subxt tokio sidecar), plus IPFS add/cat and content encode/decode; pulled in by the daemon's `content` feature (off by default) |
| `choreo-image` | Leaf crate — the single raster and HEIC/HEIF decode path: EXIF orientation baked in for rasters, HEIC orientation applied by the `heifer` decoder from the container's own transforms, colour converted to sRGB on both paths (pure-Rust `moxcms`, fail-soft, for a raster's embedded ICC profile; `heifer`'s own decode for a HEIC's profile or `nclx` description) with structured `DecodeError`s and a decompression-bomb guard on HEIC; shared by the daemon and the TUI so the model and UI paths cannot drift. Also owns the SVG parse/rasterize policy (`usvg` + `resvg`) — one nesting-depth cap (256) for markup the workspace does not control, one process-wide font database, and straight-alpha RGBA out of the premultiplied rasterizer |
| `choreo-sanitize` | Internal leaf crate — the single source of truth for the Unicode "spoofing" predicates (bidi/ZWSP escaping), plain output sanitization (control chars, truncation, fenced-output safety), and the shared tool-output byte budget + `...[truncated]` marker, used by the daemon, TUI, blockchain tools, and client |
| `choreo-shared` | Shared binary-facing helpers — the release-name metadata (`release-name.txt`, compiled in for `--version` and the CI release title), the shared clap styling, and the unified `-v`/`-q` verbosity + log-level logging policy every CLI crate uses |
| `choreo-proto` | Framed binary protocol (MessagePack named + length prefix) shared between clients and daemon |
| `choreo-keystore` | X25519 keypair + ECDH/AES-256-GCM crypto library for encrypted credentials, the per-daemon unlock-key keystore binding, and shared config paths |
| `choreo-transport` | Noise encrypted transport over TCP (IK + XX first-contact) with message fragmentation and per-chunk locking; sends and reads are deadline-bounded, and the read bounds fire on **no progress** rather than on elapsed time, so an idle but healthy connection is never cut. The handshake pattern is mixed into the Noise prologue (with a domain-separation tag), so both ends must agree on the mode and an intermediary rewriting the unauthenticated preamble fails the handshake instead of steering the connection onto another pattern |
| `choreo-sockreg` | Leaf crate — live provider-socket registry (force-close + RAII deregistration: transports unregister on drop, so only live connections are listed; opportunistic prune stays as a backstop) and TCP keepalive tuning; every provider HTTP connection registers here so cancels/suspends can un-block wedged readers |
| `choreo-power-events` | Leaf crate — platform suspend/wake notifications delivered as crossbeam events (logind on Linux, IOKit on macOS, user32 suspend/resume callbacks on Windows, inert fallback elsewhere); best-effort over `choreo-sockreg`'s kernel keepalives |
| `choreo-tui` | Full-screen terminal UI client (ratatui + crossterm) |
| `choreo-gui` | Desktop/Android/iOS GUI client (Slint 1.19 on the Skia renderer — one renderer for all three, no webview): desktop runs through the winit backend; Android is a NativeActivity packaged by Gradle + [cargo-ndk](https://github.com/bbqsrc/cargo-ndk) from the `android/` project (`just gui-android` builds a debug APK, `just gui-android bundleRelease` the AAB Google Play needs); iOS builds via `scripts/build-ios.sh` + the `ios/` Xcode scaffold (Rust staticlib, `ios/main.m`, the Swift host). On iOS the GUI runs an embedded in-process daemon (Mobile tool policy, sandbox-safe) and can register the on-device tools — `clipboard_write`, `clipboard_read`, `open_url`, and `notify` — over a C-ABI bridge to the Swift host (`ios/IosToolHost.swift`), all Direct-only (not callable by the LLM) and permission-free; a toolbar toggle, "On-device tools", controls whether the bridge is handed to the embedded daemon, persists to `gui-settings.toml` in the app's config, and — because tool registration happens at daemon construction — takes effect on the next app start. Caveats: running the app still needs a Mac or a device (the Rust event loop boots at runtime, which a compile-check host cannot exercise); clipboard and `open_url` work in the iOS simulator, while local-notification behaviour differs (the simulator suppresses some presentations and the notification permission prompt timing varies); desktop and Android builds are unchanged — the setting, the bridge, and the tool group do not exist there |
| `choreo-im` | Instant-messaging bridge (Telegram, with more platforms planned) — chat with your agent on the go; its own binary, not part of the prebuilt releases (`cargo build -p choreo-im`) |
| `choreo-acp` | ACP (Agent Communication Protocol) bridge — translates JSON-RPC 2.0 over stdin/stdout into `choreo-proto` messages so ACP-compatible editors (Claude Code, Cline, …) can drive sessions; its own binary (`cargo build -p choreo-acp`) |
| `choreo-mcp` | MCP (Model Context Protocol) client, built on the official `rmcp` SDK — connects over a stdio subprocess or a remote Streamable HTTP endpoint, negotiates the protocol era (`server/discover` with an `initialize` fallback), lists paginated tools, and dispatches cancellable, deadline-bounded, concurrency-capped calls behind a blocking facade (one dispatcher thread per server); streams server progress notifications as live output, drives the MRTR `input_required` retry loop, exposes a server's resources (list/read) as wrapper tools when the capability is declared, and opens a `subscriptions/listen` stream so a server that changes its tool or resource list refreshes the daemon's catalogue live (no restart). Tool names are sanitized to the provider-safe alphabet and capped at 64 chars (a stable hash suffix on collision), a server config can set a `cwd`, a `disabledTools` list, and a per-server log file (`mcp-<slug>.log`), and a server that requires authorization fails with an actionable message naming the static-token and OAuth paths. The stdio read path is capped (a single oversized frame drops the connection instead of allocating without limit), and each server's in-flight calls are bounded by `maxConcurrentCalls` (default 4). Library-only, linked via the daemon's `mcp` feature (on by default; an embedder opts out with `default-features = false`); ships no binary (its only `[[bin]]` is a test fixture server) |
| `choreo-client-core` | Shared parsing, markdown, image assembly, and daemon-message dispatch for UI clients |
| `choreo-markdown` | Markdown parser and HTML renderer (pulldown-cmark + ammonia), plus a LaTeX-math → Unicode pretty-printer (`render_math_pretty`); a `$…$` / `$$…$$` span is treated as math only when it *looks* like math (it carries a variable or TeX command, or a math operator with no natural-language word), so prose and figures containing `$` stay literal text |

## Wire protocol

Client/daemon communication is a framed binary protocol (MessagePack + length
prefix), defined in `choreo-proto`. Remote connections are wrapped in the
Noise encrypted transport from `choreo-transport` (IK against a pinned server
key; XX first-contact mode on the current wire version — v9). Frames are capped
at 64 MiB. The protocol is versioned: streaming is **lossless** — the daemon
never drops a broadcast message. Each connected client gets an unbounded queue
drained by its own writer thread, so a slow client can never stall a session or
the daemon loop; memory is bounded instead by **lag-based eviction** (per-client
64 MiB cap, 512 MiB daemon-wide). A client that falls too far behind receives a
best-effort `Evicted` advisory and is disconnected, reconciling on reconnect
via the attach/snapshot path. Final turns ride a single `TurnAppended` delivery
— a `SessionEvent` wrapped in the `DaemonMessageType::Session { session_id:
Option<u64>, event }` envelope (protocol v4) — so the live stream and the
recorded turn can never diverge. Session snapshots carry only image
**metadata**; displayed-image bytes are fetched on demand (`GetImage`/`Image`,
protocol v6), sessions carry daemon-owned `pinned`/`archived` flags (v8)
broadcast to every client, and live
MCP config reload and trust queries (`McpReload`/`McpTrust*`, v9) let a running
daemon pick up `mcp.json` edits without a restart. Session history is
compressed with zstd (schema 1→2 migration) so long-running sessions stay
compact on disk. On disk the redb store is compacted at **every daemon
start** (`CompactionMode::Maximum`), which reclaims a deleted session's space
and purges its tombstones; a settled store makes the pass a no-op, and a
storage failure during it fails startup rather than handing the daemon a
latched handle.

The server's Noise public key is derived from `transport.sec` on each load
instead of being cached in a `transport.pub` file, so a stale or truncated copy
cannot exist. `choreographr pubkey` prints it as a single base64 line for
enrolling a client (`choreographr acl-add <pubkey>`) or checking a
`known_servers.toml` pin, and the daemon logs it once at startup.

## Vision & browsing

- **Vision input** — `read_image` normalizes an image (resize / MIME /
  re-encode, EXIF orientation baked in) and hands the bytes to a vision-capable
  model; normalized bytes persist in the `session_attachments` table.
- **Web page rendering** — `retrieve_webpage` launches a one-shot headless
  Chromium/Chrome (run locally and offline) to capture HTML, text, screenshots,
  or PDFs.
- **Image generation** — `generate_image` produces a new image from a text
  prompt through the session's image-capable provider and feeds it through the
  same display/persistence pipeline as `display_image`.

## Provider architecture

Three layers:

1. `ProviderClient` trait (`choreo-ai-protocols`) — the wire-protocol layer for
   OpenAI-compatible, Anthropic Messages, and Google Gemini clients.
2. `InferenceProvider` (`choreo-daemon`) — a protocol-erased facade wrapping an
   `Arc<dyn ProviderClient>` plus the catalog slug; records API metrics.
3. **Provider Catalog** (`choreo-ai-protocols/src/catalog/`) — a normalized
   [models.dev](https://models.dev) snapshot of provider/model information
   (context windows, reasoning levels, output limits, modalities), layered with
   a bundled `models-overlay.toml` policy file and an optional user overlay at
   `~/.config/choreographr/models-overlay.toml`. Adding or overriding a provider
   is a data edit, not code — see
   [Accounts & providers](@/agent/docs/accounts-and-providers.md).
