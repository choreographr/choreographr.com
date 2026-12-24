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

At startup the client identifies the terminal it is running in — its identity,
version, platform, host layer (the multiplexer or workspace manager owning the
pane), and the image protocol it actually negotiated — and records all of it in
the TUI log.

`Alt+T` (or `/terminal`) opens a read-only **Terminal page** summarising what
was negotiated: identity, version, platform, host layer, image protocol, and the
seven escape-sequence features the client checked — each marked supported, not
supported, or unknown, where "unknown" means the client could not settle the
question and never counts against you — plus the copy-pasteable fix for every
gap: the macOS "Option as Alt" setting for the detected terminal, the tmux
lines below, or, in a hosted pane, a note that terminal advice does not apply
there.

When the terminal (or its host layer) settles one of the features the client
uses — clipboard copy-on-select, inline images, flicker-free frame redraws, or
disambiguated modified keys such as `Shift+Enter` — as unsupported, the welcome
panel says which one and recommends terminals that support it on your platform,
then stays silent once nothing is missing. If you see no advice, nothing about
your terminal is costing you a feature. Advice is deliberately withheld when
the terminal is unrecognised, when a multiplexer owns the pane, or when a
workspace manager does. Inside a workspace manager, a feature that layer
implements itself reads **supported (host)** rather than unknown, because a
hosted pane cannot identify the terminal underneath it.

## Recommended terminals

| Platform | Terminal | Install |
|---|---|---|
| macOS | [Ghostty](https://ghostty.org) | `brew install --cask ghostty` |
| macOS | [iTerm2](https://iterm2.com) | `brew install --cask iterm2` |
| Linux | [Ghostty](https://ghostty.org) | your distribution's package, or build from source |
| Linux | [kitty](https://sw.kovidgoyal.net/kitty/) | `apt install kitty` (or `dnf install kitty`) |
| Linux | [WezTerm](https://wezfurlong.org/wezterm/) | your distribution's package, or [wezterm.org](https://wezfurlong.org/wezterm/) |
| Windows | Windows Terminal | `winget install Microsoft.WindowsTerminal` |
| Windows | [WezTerm](https://wezfurlong.org/wezterm/) | `winget install wez.wezterm` |

Android offers no recommendation: the terminal is the app you already chose.

## macOS: Option as Alt

macOS composes a character for `Option+key` before any application sees it, so
a chord reaches the app as Meta only once the terminal is told to send Option
as one. Two cases need no setting: a layout that already maps Option to Meta
(the U.S. Standard and U.S. International layouts do), and any combination that
composes to no printable character. The setting, per terminal:

| Terminal | Setting |
|---|---|
| Ghostty | `macos-option-as-alt = true` in `~/.config/ghostty/config` (the U.S. Standard and U.S. International layouts already default to on) |
| kitty | `macos_option_as_alt both` in `~/.config/kitty/kitty.conf` |
| Alacritty | `[window] option_as_alt = "Both"` in `~/.config/alacritty/alacritty.toml` |
| WezTerm | `send_composed_key_when_right_alt_is_pressed = false` in `~/.wezterm.lua` (the right Option key composes by default; the left one already sends Alt) |
| iTerm2 | Profiles → Keys → Left/Right Option Key = **Esc+** |
| Terminal.app | Profiles → Keyboard → **Use Option as Meta key** |

## tmux and other multiplexers

Under tmux, two settings let the client's features reach the pane. Put them in
`~/.tmux.conf` (or run them at tmux's `prefix + :` prompt):

```text
set -g extended-keys on
set -g allow-passthrough on
```

Frame synchronization additionally needs **tmux 3.7 or newer**; below that,
redraws tear. Zellij needs nothing — it forwards these features already. GNU
screen does not forward them at all, so run inside tmux or zellij instead.

A layer that owns the pane — a workspace manager hosting `choreo-tui` as one of
its panes — keeps its own screen model and forwards what it chooses, so the
panel's advice is to run the client in a terminal directly rather than to pick a
different terminal underneath the host.

## Running inside a workspace manager

The client works as one pane of a terminal workspace manager (Herdr, Rex, or any
other). Run the **daemon as a user service** — a systemd user unit, launchd
agent, or the equivalent — and start the **client in the pane**, so restarting
the pane never takes the daemon and its sessions down with it.

Start the client with `--attach <SESSION_ID>` (the CLI form of `/session switch
<id>`): the pane then always opens the session it was showing rather than
whatever the daemon considers most recent. That flag is also what makes a pane
**resumable** after the pane or the host restarts, because the client hands the
host a resume command of the same shape.

Rebind the workspace manager's **prefix key** away from the chords the composer
binds: every client command is an `Alt+<key>` (or `Alt+Shift+<key>`) chord
(`Alt+M` models, `Alt+A` accounts, `Alt+T` terminal, `Alt+Q` quit, `Alt+Enter`,
`Alt+↑`/`Alt+↓`), so a host whose prefix is itself an `Alt+` chord swallows
those keys before the client sees them. A `Ctrl+`-based prefix leaves them
alone.

### Reporting to the workspace manager

Inside a terminal workspace manager that exposes a pane-reporting API, the
client reports the attached session's state — `working`, `blocked`, or `idle` —
together with a resume command, so the host can show that a session needs
attention and bring it back after a restart. Reporting is **opt-in by
environment**, sends only the state word and an already-sanitised one-line
status, and never blocks the UI. The resume command names the session, so
`choreo-tui --attach <id>` reopens exactly what was being shown.

**Herdr** panes need no further setup: the client reports the attached session's
state and its resume command to the pane through Herdr's own reporting command,
so the host shows which pane needs attention and can bring the session back in
the same pane. Only the state word and a one-line status leave the client —
never a prompt, a response, or tool output — and the whole feature is inert
outside a Herdr pane.

**Rex** panes likewise need no extra configuration: session status reaches Rex
through the **Program Status Protocol** (OSC 7501, the same records the client
emits to any terminal that honours them), which Rex authors and implements.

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
the keyboard actually carries — `⌥M`, not `Alt+M` — because the client spells
the modifier the way the keyboard labels it for the platform it detected on
this launch, so every surface agrees; every other platform keeps `Alt+`. A
combination composes sensibly (`Ctrl+⌥M`).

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
