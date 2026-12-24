+++
title = "Concepts"
description = "Sessions, subsessions, tools, tool groups, skills, and the RISC-V VM."
weight = 6
+++

This page introduces the core concepts you'll meet when using and extending
Choreographr.

## Agent loop (harness)

The daemon drives a server-side loop that repeatedly sends conversation history
and available tools to the LLM, executes any tool calls the model requests,
appends the results, and loops until the model produces a final answer, is
cancelled, or hits an error (subject to the daemon-wide iteration cap; `0` =
unlimited). Each session keeps a responsive control thread and runs request
work in a separate worker thread. The client only sees
`ToolCallStarted` / `ToolCallFinished` lifecycle events.

## Sessions & subsessions

A **session** is a persisted conversation with its own message history, model,
and working directory. Sessions:

- form a parent-child tree,
- support multiple concurrent client attachments,
- survive daemon restarts via the embedded `redb` database,
- can be **pinned** (sorted to the top of the session list) or **archived**
  (hidden from the live list) — both are daemon-owned flags broadcast to every
  client,
- are only "woken up" when a client connects to them.

A **subsession** is a child session that the LLM or the VM starts with the
`spawn_subsession` tool — Choreographr's version of "subagents", for breaking
work into manageable chunks that can be worked on in parallel. A subsession:

- inherits the parent's working directory and tool groups, but **not its
  conversation**,
- runs its own full agent loop independently from the prompt it is given and
  reports back as the parent's tool result once it is finished,
- is a **real session** — it persists permanently, can be interacted with like
  any other session, and can be paused and given additional prompting,
- can spawn its own subsessions as necessary.

A subsession starts with **no conversation history** — it sees only the prompt
it is given, never the parent's turns, tool results, or reasoning — so a brief
has to stand on its own.

## Tools

A **tool** is a function the LLM can call to interact with the outside world —
read files, make HTTP requests, run git commands, query blockchains, post to X,
and so on. Tools implement the `Tool` trait (name, group, description, JSON
Schema, `execute`) and are registered in a `ToolRegistry` at daemon startup.
Every tool also provides a human-readable invocation description.

See the [tools reference](@/agent/docs/tools/_index.md) for the complete, up-to-date list
of every built-in tool and how to call it.

### Tool groups

Tools are organized into groups to reduce context overhead. The model can
activate additional groups with `load_tools` and deactivate them with
`unload_tools`. Groups are a **discovery mechanism, not access control** — the
RISC-V VM always has access to all tools.

The built-in groups are:

- **core** — filesystem, HTTP, images, PDF classification and Markdown
  extraction, search, random, time, vision input, web-page rendering, session
  reading;
- **git** — local Git operations;
- **shell** — shell command execution;
- **vm** — RISC-V sandboxed code execution;
- **x** — the X/Twitter API;
- **debug** — read-only diagnostics and request dry-runs (`session_inspect`);
- **db** — the session-scoped key-value database;
- **image** — image generation and editing;
- **mcp/<slug>** — the tools exposed by one configured MCP server (one group
  per server);
- **content** — the Choreographr Coordination Platform registry;
- **blockchain** — EVM and Substrate/Polkadot queries.

Only **core**, **git**, and **shell** are active by default; the rest are
opt-in via `load_tools`. Two groups exist only in a matching build: `content`
requires the `content` cargo feature (`--features content`, off by default) and
then joins the default active set, and `blockchain` requires the `blockchain`
feature. MCP support is compiled into a default build and can be opted out with
`default-features = false`.

## Skills

Skills follow the Agent Skills standard — a `SKILL.md` file with YAML
frontmatter (`name`, `description`) placed under `.agents/skills/<name>/`.
Skills are discovered from two walks: the global `~/.agents/skills/` and, when
the session has a working directory, the project-local `.agents/skills/` walk.
A project-local skill shadows a same-named global one. At session creation,
skill names and descriptions are listed in the system prompt. When the model
calls `load_skill`, the full instruction body is injected into the conversation
(progressive disclosure).

## RISC-V virtual machine

The LLM can invoke the RISC-V VM (powered by [CKB VM](https://github.com/nervosnetwork/ckb-vm))
by providing a Rust snippet or pre-compiled bytecode; other languages will be
supported in future. This has two main purposes:

- **a tool-call scripting language** — the LLM can quickly write a little script
  to call tools with custom logic;
- **a complete replacement for the shell tool** — giving the LLM direct shell
  access is dangerous. Disabling the shell tool and doing everything via the VM
  provides complete control and observability.

The guest runs in an isolated VM with 4 MB of flat memory. All tool access goes
through the same `ToolRegistry` as the host agent, respecting the same
credentials and working directory. The guest cannot access host memory,
syscalls, or files outside the VM without going through registered tools.

## Agent databases

LLMs can create persistent key/value databases, reached through the **db** tool
group. Either the LLM or the VM can store data and retrieve it later — data
survives daemon restarts.

## Vision input & images

Choreographr decodes and normalizes images for both the model (`read_image`)
and the client UI (`display_image`). The decoders cover every raster format the
`image` crate decodes (PNG, JPEG, WebP, GIF, BMP, TIFF, TGA, DDS, ICO, PNM, HDR,
OpenEXR, Farbfeld, QOI) plus SVG (`resvg`) and HEIC/HEIF (`heifer`, pure Rust).
AVIF is gated behind the `avif` feature (`image/avif-native`/dav1d, a C library
that must be built; off by default), so a default or release build needs no
`libdav1d`.

Both decode paths live in the shared `choreo-image` leaf crate, so the model
and the UI use the same guarded decoders:

- **Orientation is baked in.** EXIF orientation is applied for raster sources,
  and for HEIC by the `heifer` decoder from the container's own
  rotate/mirror/crop transforms, so phone and camera photos are not rotated.
- **Colour is managed to sRGB.** Every source reaches the model and the terminal
  as sRGB, so a Display-P3 or AdobeRGB photo is not read as if its numbers were
  sRGB (which reads noticeably desaturated). A raster's embedded ICC profile is
  converted with the pure-Rust `moxcms` engine — only an RGB profile on an RGB
  buffer, at the buffer's own depth (a 16-bit source stays 16-bit), with an
  sRGB-tagged image recognised and skipped rather than converted to itself. A
  HEIC is converted inside `heifer`'s decode, from the container's embedded ICC
  profile or, when it carries none, its `nclx` colour description. Colour is
  fail-soft on both paths: a profile that will not parse is assumed sRGB so the
  decode still succeeds.
- **Decode is guarded.** A HEIC is bounded by the `heifer` decoder's own pixel
  limit, enforced against the buffer it is about to allocate, so a container
  whose declared geometry disagrees with its coded picture cannot defeat it; a
  declared-geometry pre-check rejects a hostile file before any decoding work
  starts. A caller that needs only an image's size (the `display_image` probe)
  reads the header through the same guard instead of decoding the pixels,
  reporting the extent the decode would produce (a quarter-turned Exif, or a
  container's own rotate/crop, included).

The `read_image` tool (in `core`) reads a file from disk, normalizes it (resize
to ≤2000px, re-encode to PNG/JPEG under a decompression-bomb guard), reports a
text handle, and feeds it to a **vision-capable model** as image input on the
next request. An optional `region` argument (fractions of the image) reads just
a sub-rectangle — cropped from the decoded pixels, or rendered region-only for
SVG — so a small crop reaches the model at native resolution instead of the
≤2000px downscale, without writing a cropped copy to disk.

The normalized bytes are stored durably in the `session_attachments` table —
kept out of the compressed turn blob, so the source file can disappear without
breaking later turns — and the request builder attaches those stored bytes
directly on every request, with no re-read or re-normalization. Each provider's
wire format is supported (OpenAI chat `image_url`, Responses `input_image`,
Anthropic `image`, Google `inline_data`), and a **vision gate**
(`supports_vision` from the models.dev catalog, overridable via the overlay)
ensures images are never sent to a text-only model — they degrade to a text
placeholder instead. Vision support is per-model: pick a vision-capable model
(e.g. `deepseek-v4-flash-vision-exp`) and call `read_image` with a path.

Image bytes never ride the session snapshots: a snapshot carries only the
reference metadata (path, mime, dimensions) and the client fetches the bytes
**on demand** when it renders the image. `display_image`, `generate_image`, and
`retrieve_webpage` screenshots land in `Turn::displayed_images` and persist in
the same `session_attachments` table; vision-input and displayed images are both
delivered to clients on demand through one `GetImage` request the daemon
answers from the DB (the TUI fetches when it scrolls the image into view). That
lets the TUI show you the exact normalized image the model saw — even after the
model-side decay gate stops re-attaching it to later requests.

`display_image` is the input tool's output-side counterpart: it renders an
image *out* to you.

## Image generation and editing

The **image** tool group (activated with `load_tools image`) holds two tools:
`generate_image` produces an image from a text prompt, and `edit_image`
modifies one or more existing images according to a text prompt
(image-to-image). Each `edit_image` input is either a local file path or a
**session reference** to an image already in the conversation — `@last` (the
most recent image, e.g. one the user just shared or a previous
`generate_image`/`edit_image` produced), or `@display:<turn>:<index>` /
`@result:<turn>:<call_id>` for an explicit one.

Both tools go through the session's image-capable provider account — the OpenAI
Images API, xAI's `grok-imagine` Images API (OpenAI-protocol generation, but a
JSON body on `/images/edits` for editing), Google's Gemini image models (which
generate and edit through the `generateContent` API, with the input images sent
as `inlineData` parts of the request), and fal.ai in v1. The Zhipu/z.ai Images
backend is generation-only, and Anthropic has no image backend.

When no explicit model is passed, the daemon picks among the provider's
catalog-verified *generation* models for `generate_image` and its
catalog-verified *edit-capable* models for `edit_image`, by priority (gpt-image
> imagen > gemini-image > flux > dalle-e). Edit capability is overlay-only
policy (models.dev carries no edit modality), and `edit_image` fails closed
when the resolved provider pins no edit-capable model.

On providers and models that support inpainting, `edit_image` also accepts an
optional `mask`: a PNG path whose **transparent** region is the area
regenerated, while the opaque region is preserved.

The returned bytes are displayed, persisted, and fed back to the model exactly
like `display_image` images — so the model sees what it produced and can refine
it on the next turn.

## Reasoning round-trip

Reasoning text is both *displayed* in the TUI (a collapsible per-turn
"Reasoning" section) and, for several providers, *sent back* to the model on
the next request — the tool-call loop otherwise fails with a 400. The daemon
captures the provider's reasoning payload verbatim at the parse boundary (an
opaque, provider-owned artifact), stores it on the turn, and re-emits it per
provider rules on the next request:

- **Anthropic** — thinking blocks (with encrypted `signature`) and
  `redacted_thinking` blocks are echoed back, complete and unmodified,
  alongside `tool_use` blocks (a missing or altered block is a 400).
- **DeepSeek / Kimi (OpenAI-compatible chat)** — `reasoning_content` is passed
  back on every assistant message when the model's catalog fact says the route
  *requires its presence*, which some gateways demand even for a call that
  produced no reasoning (the field then goes out empty). Presence is its own
  catalog fact, separate from which field a route wants: a route can declare a
  destination field without forcing it to appear on a message that has nothing
  to echo, and can require the key's presence without naming a destination (the
  chat default `reasoning_content` then goes out, empty). The declared field
  always wins over the field a response happened to stream the text in, because
  gateways exist that answer under `reasoning` while rejecting any history
  without `reasoning_content`. On any echo-capable chat provider, a turn
  recorded as reasoning-only (empty content, no tool calls) still echoes its
  same-model reasoning text, so the history never ships a wholly empty assistant
  message (the "must not be empty" 400 that broke a mid-session model switch,
  e.g. deepseek → kimi); models pinned to "never replay" (e.g. Cerebras
  gpt-oss) and the Responses API are left to the flag-only diagnostic instead.
  A turn that produced no visible output at all — blank text, no tool calls, and
  no reasoning to replay — is dropped from the request instead of being sent
  empty; it stays in the transcript, but the model no longer receives a message
  every provider rejects.
- **OpenRouter / Kimi (structured `reasoning_details`)** — routes that declare
  the structured array (OpenRouter's resellers, Ollama Cloud, a few gateways)
  round-trip it as JSON rather than text. Consecutive text/summary entries of
  one stream slot (equal `index`, or an `index` absent on both) are merged at
  capture and encrypted entries stay discrete, while an unrecognised entry type
  is preserved verbatim and replayed unchanged — the upstream requires the
  returned sequence to match what the model produced, so nothing may be
  dropped; unrecognised entries contribute nothing to the display text. A delta
  that arrives double-encoded as a JSON string (some proxies do this) is decoded
  once and folds exactly like a real array; a value that is still not an array
  or object is ignored and logged by kind alone. The display text is derived
  from the text/summary entries when no scalar field streamed, and an
  encrypted-only turn still counts as output. The live display comes from one
  channel only — whichever channel produced a fragment first owns it for the
  rest of the turn, so a route that populates both does not show the same
  reasoning twice. The rule is symmetric (scalar-then-structured is as legal as
  structured-then-scalar), a chunk carrying both lets the structured entries
  claim first, and the losing channel is still captured for the artifact and as
  the display fallback. On replay the OpenRouter `reasoning.*` entries are sent
  back verbatim (index, format, signature intact) while bare Kimi-shaped entries
  are rebuilt without the stream-only `index`, and the array is the only
  reasoning field that message carries (no scalar mirror is invented beside
  it). A details route replays the array whenever there is one to replay and
  omits the key entirely when there is not (no unverified empty array is
  invented; the array is a destination, not a presence requirement), while a
  scalar payload that was observed on a structured route is replayed as one
  `reasoning.text` entry instead of being discarded. The payload is capped per
  turn, small because it is replayed on every later request of the tool loop
  (dropped and logged rather than failing the request), and the total replayed
  across a request is bounded separately in behaviour by that same number: the
  history is walked newest-first, the most recent turn's artifact always
  replays, and each older one replays only while the accepted bytes stay within
  the request budget. A turn over budget still goes out under the route's echo
  rules with the key present and its payload dropped, so a long tool loop never
  builds a body the provider rejects.
- **Gemini** — the encrypted thought-step `thoughtSignature` values are sent
  back (the summary text stays display-only).
- **OpenAI / xAI Responses** — reasoning continuity is chained across user turns
  via `previous_response_id` (the server retains the reasoning items in the
  chain; a fresh chained turn sends only the new user message, and opaque
  reasoning items are re-emitted into `input` on non-chained conversions). The
  **ChatGPT/Codex** provider is the stateless exception: its backend keeps no
  transcript and honours no chain, so the request asks for
  `include: ["reasoning.encrypted_content"]` and every captured reasoning item
  (encrypted payload included) is replayed into `input` on the next turn
  instead.

Display-only reasoning (providers/fields that expose no reusable payload) is
never replayed. Artifacts are model-bound: after a mid-session model switch
(`/model`), old turns' reasoning is **not** replayed — a turn produced under the
previous model never has its payload sent to the new one.

## Multiple live sessions

Each server can run multiple sessions simultaneously, limited only by system
resources. Rather than a multi-session terminal multiplexor, you manage all
your sessions directly from a client program.

Sessions can read each other's conversations: the `read_session` tool returns
another session's user messages, assistant responses, and reasoning text (given
its ID from `list_sessions`), so a result researched in one session can be
reused in another. It reads the most recent turns by default and reports the
assistant's displayed reasoning, but never the raw tool input/output or the
opaque reasoning artifacts (encrypted provider blobs / thinking blocks) — those
stay inside the daemon.

Sessions have undo/redo functionality: if an LLM is mis-prompted, it's often
better to remove the prompt than to prompt more to try to "fix it".

## Context files

The daemon automatically discovers project context files (`AGENTS.md`,
`CLAUDE.md`) and skills at session creation, and refreshes them before every
model call via fingerprint-based caching. Subdirectory hints are appended to
tool results when filesystem tools dive into subdirectories that contain their
own context files.
