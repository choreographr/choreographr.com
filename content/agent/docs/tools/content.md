+++
title = "Coordination Platform tools"
description = "Publish/retract items, revisions, profiles, and account pins on the Choreographr Coordination Platform."
weight = 10
+++

The `content` group holds tools for the Choreographr Coordination Platform — a
Substrate content registry with content stored on IPFS and revisions resolved
through an event indexer. The tools publish and retract items, revisions,
profiles, and account pins.

They live in the `choreo-content` crate (`subxt` + IPFS + the `tokio` sidecar
runtime for signed chain writes) and are compiled in only when the daemon is
built with the `content` cargo feature — **off by default**, so a plain build
contains no such tools at all. To enable it while running from source:

```bash
cargo run --release -p choreographr --features content
```

Once enabled, the tools are registered under the `content` tool group, which
the model activates per-session with `load_tools content`. Persisted sessions
that predate the rename still carrying the old `coord` group name silently
ignore it.
