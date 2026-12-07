+++
title = "Terminal client"
description = "What choreo-tui renders: markdown, syntax highlighting, inline images, streaming, and O(1) scrolling."
weight = 5
+++

`choreo-tui` is the terminal client. It attaches to a daemon over the local
Unix socket — or over TCP with a Noise handshake (`--tcp-addr` / `--server-pk`;
IK when the server's key is pinned, XX on first contact) — and renders your
sessions in a full-screen UI. If no local daemon is reachable it **starts one
automatically** (see the [quick start](@/agent/docs/quick-start.md)), and
`--attach <id>` opens one specific session instead of the picker, which is what
makes the client resumable from a multiplexer or a workspace manager. It is
entirely event driven and runs fullscreen: the terminal updates the moment a
keystroke or network event arrives, with no maximum framerate. Scrolling and
streaming are O(1), so history stays smooth even on very long sessions.

## What the TUI renders

- **Markdown** — headings, lists, code blocks, tables, links, blockquotes,
  emphasis, inline code, and LaTeX math rendered as pretty Unicode, all wrapped
  to the terminal width. Fenced code blocks render as **bordered code panels**
  with the language tag, block quotes get a bar gutter and italic text, tables
  use rounded nushell-style frames, and ordered lists keep the **source
  numbers** from the document (right-aligned) instead of renumbering from one.
  The blank row between two list items is decided per adjacent pair — separated
  when either item renders to more than one row — so a long list streaming in
  never flips between a spaced and a tight rhythm as it grows.
- **Syntax highlighting** — code is highlighted with the
  `base16-eighties.dark` syntect theme.
- **Images** — when the agent calls `display_image` (PNG, JPEG, or SVG) — or
  generates or edits one with `generate_image` / `edit_image` — the image
  appears **inline in the chat history** at half the viewport height. Click an
  image to open it fullscreen; press `Esc` to dismiss. Decoding is
  **colour-managed**: an embedded ICC profile is converted to sRGB on the shared
  decode path, so a Display-P3 or AdobeRGB photo shows the colours it actually
  has.
- **Status bar** — the attached session's account slug, model, reasoning effort,
  live token estimates, and the **phase** the request is in: `sending` (request
  dispatched) → `waiting` (the provider accepted it, awaiting the first token)
  → `reasoning` → `responding`. A session that is not idle is marked, and the
  client refuses to submit a new prompt until it is idle again (rejected text
  stays in the input bar).
- **Tool results** — streaming execution descriptions and collapsible
  per-result bodies; bulky, machine-oriented results (`list_sessions`, the
  shell/exec family, `grep`, `retrieve_webpage`, `spawn_subsession`) and every
  **MCP tool result** (`mcp__<slug>__<tool>`, whatever server or tool produced
  it) start **collapsed** (one click from the full body), while errors stay
  expanded.
- **Selection & copy** — drag with the mouse to select text in the history pane
  and copy it via OSC 52 (a cross-terminal clipboard escape). Selection follows
  the cursor while scrolling, stays anchored to the text mid-gesture, and is
  copied as unwrapped text.
- **Per-session drafts & scroll** — an unsent prompt is kept per session, so
  switching sessions and returning preserves what you were typing
  (`Ctrl+Backspace` clears the draft); the history pane also reopens at the
  scroll position you left.
- **Live streaming** — a streaming response stays **pinned to the top of the
  viewport** while it grows, so its first line never scrolls out of view.

## Image rendering

Image encoding runs on a **background thread** so the UI never stalls, and
results are cached per terminal size — switching between the inline view and
fullscreen never re-encodes. SVG is rasterized at display resolution with
system fonts loaded, so vector diagrams stay crisp at any terminal size.

The terminal protocol is auto-detected at startup and falls back gracefully:

| Protocol | Where it works |
|---|---|
| Kitty graphics | kitty, foot, wezterm, ghostty, and other kitty-graphics terminals |
| Sixel | terminals with sixel support (e.g. xterm-sixel, mlterm) |
| Universal fallback | any other terminal |

## Terminal integration

`choreo-tui` tells the terminal what it is doing through escape sequences the
emulator already understands. Everything here is **output only** — the client
never sends a query sequence, because crossterm would parse the reply as
keystrokes and type it into your prompt.

- **Window title** (OSC 2) — `Choreographr` at startup, then
  `Choreographr - <session title>` once a session is attached. Emitted only on
  change, cleared on job-control suspend and at exit.
- **Program status** (OSC 7501) — each session reports idle/working from its
  live status, plus a `done` / `error` outcome that survives the prompt which
  follows it, so a background agent that just finished keeps its record after
  dropping back to idle. A `working` record also carries `progress` (0–100) when
  the client has an honest figure for it — a retrying request reports its attempt
  count, while the context-window fill gauge stays on the **OSC 9;4** progress
  bar. A live `/login` flow publishes its own `blocked` record with `kind=auth`,
  titled with the account and carrying the streamed status line. Every report is
  a per-session (or per-login) **child** record, so a terminal that maps OSC 9;4
  onto the status *root* record cannot wipe a real report.
- **Pointer shape** (OSC 22) — a pointing hand over the scrollbar column and the
  clickable reasoning / tool-result headers, an I-beam over selectable history
  text and the composer input, and the ordinary arrow everywhere else. Emitted
  only when the shape changes, reset to the arrow on suspend and at exit, and
  recomputed from the current layout.
- **Atomic frames** (DECSET 2026) — every frame is written inside a
  synchronized update, so the terminal presents it in one go instead of painting
  a half-drawn screen. The markers are never probed, and the closing marker goes
  out even when the frame errors.
- **Job control** — `Ctrl-Z` suspends the client and `fg` resumes it. Each
  caught signal has its own self-pipe in the event loop (the pipe a byte arrives
  on names the signal, and repeated deliveries coalesce into one transition), so
  suspend reliably hands the terminal back: window title, pointer shape and
  mouse tracking are released, and resume re-asserts them and repaints the
  re-entered screen.
- **Clipboard** (OSC 52) — select-to-copy writes through the terminal, so the
  clipboard written is the local one (it works over SSH and tmux) and a terminal
  without OSC 52 silently ignores the sequence. Because OSC 52 cannot be
  chunked, the plain write goes out only for a selection up to 128 KiB, and a
  selection over 1 MiB is refused with a "too large to copy" status — a UI-loop
  latency guard rather than a terminal limit.
- **Rich clipboard** (OSC 5522) — right after the OSC 52 write, the selection is
  offered again through the Kitty clipboard protocol as `text/plain` **and** a
  `text/html` rendering, so a paste into a document, chat box, or issue tracker
  keeps its line breaks, indentation, and table alignment. A terminal that does
  not implement OSC 5522 ignores the unknown sequence and keeps the plain-text
  result, so no capability probe is needed: the write half of the protocol
  expects no reply, and the client never emits a sequence that does.

The OSC 2 title and the OSC 7501 `title` / `msg` fields are stripped of control
characters and bidirectional-formatting overrides and capped to the protocol's
limits, so an LLM-derived session title cannot spoof or reorder them.

## Detecting the terminal

At startup the client identifies the terminal it is running in, the multiplexer
or workspace manager hosting the pane, and the image protocol it actually
negotiated, and records all of it in the TUI log.

`Alt+T` (or `/terminal`) opens a read-only **Terminal page** summarising what
was negotiated — identity, host layer, image protocol, and every
escape-sequence feature that is **missing**, with the fix for each, per terminal
and per platform. When the detected terminal or its host layer costs the client
something it uses — clipboard copy, images, atomic frames, frame-accurate keys —
the welcome panel names the gap and the terminals that close it, including the
macOS "Option as Alt" setting. Advice is deliberately withheld when the
terminal is unrecognised, when a multiplexer owns the pane, or when a workspace
manager does. Inside a workspace manager, a feature that layer implements
itself reads **supported (host)** rather than unknown, because a hosted pane
cannot identify the terminal underneath it.

## Reporting to a workspace manager

Inside a terminal workspace manager that exposes a pane-reporting API, the
client reports the attached session's state — `working`, `blocked`, or `idle` —
together with a resume command, so the host can show that a session needs
attention and bring it back after a restart. Reporting is **opt-in by
environment**, sends only the state word and an already-sanitised one-line
status, and never blocks the UI. The resume command names the session, so
`choreo-tui --attach <id>` reopens exactly what was being shown.

## Input & keybindings

Typing `/` on an empty prompt opens the **command palette** — a floating list
of commands above the input. `Enter` runs the highlighted command, `Tab`
completes the name, `↑`/`↓` move the selection, and `Esc` returns to the
prompt. Commands resolve through one shared catalog, so the palette and the
parser never disagree.

Command shortcuts use `Alt+` (the `Ctrl+<letter>` space is reserved for
editing): `Alt+A` accounts, `Alt+S` sessions, `Alt+M` models, `Alt+R`
reasoning, `Alt+H` help, `Alt+T` the Terminal page, `Alt+Q` quit,
`Alt+Up`/`Alt+Down` undo/redo, `Alt+Shift+R` collapse or expand every reasoning
section, and `Alt+Enter` continue. On macOS these are labelled with the glyph
the keyboard actually carries — `⌥M`, not `Alt+M` — and a combination composes
sensibly (`Ctrl+⌥M`).

Every text field honours shell-style **readline editing keys**:
`Ctrl+A`/`Ctrl+E` (start/end of line), `Ctrl+B`/`Ctrl+F` (one char),
`Alt+B`/`Alt+F` (one word), `Ctrl+D`/`Ctrl+H` (delete), `Ctrl+K` (kill to end),
`Ctrl+T` (transpose), `Ctrl+W`/`Alt+D`/`Alt+Backspace` (word kills), and
`Ctrl+P`/`Ctrl+N` (previous/next history).

## Managing sessions

- `Alt+S` — session manager: list, switch, create, and delete sessions
- `Alt+A` — accounts page: add, remove, and select AI provider accounts
- `Alt+M` — model selector
- `Alt+R` — cycle the reasoning effort
- `Alt+Shift+R` — collapse every reasoning section, or expand them again
  (`/reasoning-toggle`); the rule is "open if all closed, close otherwise", and a
  turn that has already answered never reopens
- `Alt+T` — the Terminal page: what was negotiated and what is missing
- `Alt+H` — the **Help modal**: every shortcut in one read-only popup, grouped
  by turn control, navigation, editing, and slash commands (`/help` opens it too;
  `Esc` or `Alt+H` closes it)
- `Alt+Q` — quit the client

Inside the session manager, `Tab` toggles between the live and archived lists,
`p` pins or unpins a session (pinned sessions sort to the top and show a
pushpin), and `a` archives or unarchives one.

The full command reference lives on the
[slash commands](@/agent/docs/slash-commands.md) page.
