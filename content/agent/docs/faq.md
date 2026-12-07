+++
title = "FAQ"
description = "Frequently asked questions about Choreographr."
weight = 14

# Single source of truth for the visible Q&A (rendered by page.html) and the
# FAQPage JSON-LD structured data. Keep questions in `q` and answers in `a`
# (markdown allowed in `a`).
[extra]
[[extra.faq]]
q = "What is Choreographr?"
a = "Choreographr is an all-purpose, extensible AI agent system written entirely in Rust. It has a client/server architecture and can run many sessions simultaneously. It runs locally or in the cloud, and LLM-generated code can be executed in a sandboxed RISC-V VM for complete security and observability."

[[extra.faq]]
q = "What can I use it for?"
a = "Software development, a personal/business agent, or research. It runs on your desktop or in the cloud, and you can talk to it from the terminal or a desktop app."

[[extra.faq]]
q = "Which models does it support?"
a = "200+ providers across three wire protocols: OpenAI-compatible (OpenAI, DeepSeek, Mistral, xAI, Groq, Ollama, OpenRouter, and many more), Anthropic Messages (Claude and friends), and Google Gemini."

[[extra.faq]]
q = "Is my data private?"
a = "Choreographr is local-first. Your sessions and credentials stay on your machine, with credentials encrypted at rest, and you choose which model providers your prompts go to. The daemon starts locked and credentials are only decrypted into memory after unlock."

[[extra.faq]]
q = "Is LLM-generated code safe to run?"
a = "Generated code runs inside an isolated RISC-V VM (activate the `vm` tool group with `load_tools vm`) rather than on your machine — a complete replacement for the shell tool, with full control and observability. OS-level sandboxing for tools that must run outside the VM is on the roadmap."

[[extra.faq]]
q = "Does it require an async runtime?"
a = "No — the daemon uses pure OS threads with message passing. There is no async code in its own logic, and shared mutable state is confined to a few deliberate, localized exceptions rather than being the design's backbone. The only async clients are the alloy/subxt EVM and Substrate tooling behind the optional `blockchain` and `content` features (`choreo-blockchain`, `choreo-content`), each driving a tokio sidecar runtime the daemon calls through synchronous entry points. With those features off there is no async runtime at all."

[[extra.faq]]
q = "Can it use MCP servers?"
a = "Yes — Choreographr is an MCP (Model Context Protocol) client. Daemon-wide servers live in `mcp.json` and project servers in a trusted `.mcp.json`, over a stdio subprocess or a remote Streamable HTTP endpoint. Their tools appear under an `mcp/<slug>` group. Manage them with `/mcp` in the TUI or the `choreographr mcp` CLI. See [Tools](@/agent/docs/tools/_index.md)."

[[extra.faq]]
q = "Can it talk to blockchains?"
a = "Yes — the `blockchain` tool group adds read-only EVM and Substrate/Polkadot tools (balances, blocks, transactions, contract calls, ENS, storage queries). It's compiled in when the daemon is built with the `blockchain` cargo feature (enabled in the release binaries) and activated per session with `load_tools blockchain`. See the [tools reference](@/agent/docs/tools/blockchain.md)."

[[extra.faq]]
q = "Can it generate images?"
a = "Yes — the `image` group's `generate_image` tool produces an image from a text prompt through the session's image-capable provider (OpenAI Images, z.ai/Zhipu GLM, or fal.ai), and the result renders inline in the terminal like any other image. Activate it with `load_tools image`. See [Image generation](@/agent/docs/tools/image.md)."

[[extra.faq]]
q = "Is it open source?"
a = "Yes — Apache-2.0."

[[extra.faq]]
q = "What's the minimum supported Rust version?"
a = "1.100.0."

[[extra.faq]]
q = "What else do I need to build it?"
a = "A **Zig** toolchain, **0.17.1 or newer**, in addition to Rust. The [`zlob`](https://crates.io/crates/zlob) dependency — a fast globbing and file-walking library written in Zig — is compiled from Zig source at build time, so `zig` must be on your `PATH`. Choreographr uses zlob for the glob matching and gitignore-aware walking behind the `find` and `grep` tools."

[[extra.faq]]
q = "How is Choreographr different from other agents?"
a = "Its daemon + multi-client architecture, sandboxed RISC-V VM, subsessions (hierarchical subagents), and per-session undo/redo are a distinctive combination. See the [comparison](@/_index.md) on the homepage."
+++
