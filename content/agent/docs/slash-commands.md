+++
title = "Slash commands"
description = "The complete /command reference for choreo-tui."
weight = 5
+++

All commands in `choreo-tui` use the `/` prefix. Typing a line that names a command
opens the **inline command palette** — a keyboard-only overlay that floats above
the input box without covering the input or the status bar and lists every
command. The palette and the parser share one catalog, so what you see is what
runs.

The `/` stays in the input exactly as typed, so the line reads `/model` or
`/model gpt-4o`; deleting the `/` closes the palette and returns to a plain
prompt. While the palette is shown, `↑`/`↓` move the highlight, `Tab` completes the
highlighted command's name into the input (adding a trailing space and keeping the
palette open), `Enter` runs the command, and `Esc` discards the line without
cancelling anything.

A line is a command only when it starts with `/` **and** its first word carries no
path separator, so **a file dropped onto the terminal stays a prompt**: the drop
pastes the file's absolute path (`/home/me/notes.md`) into the composer as
ordinary text, no palette appears, and `Enter` sends it to the model — so you can
write "/home/me/notes.md summarise this" or just drop the file and press `Enter`
to ask about it. A mistyped command name with no separator reports
`unknown command: …` rather than being sent as a prompt.

## Sessions

| Command | Description |
|---|---|
| `/new [title]` | Create a new session and switch this client to it (the top-level shortcut for `/session new`) |
| `/session` | Open the interactive session manager |
| `/session list` | List all sessions |
| `/session new [title]` | Create a new session and switch this client to it |
| `/session switch <id>` | Switch to a different session |
| `/session info <id>` | Show info for a specific session |
| `/undo` | Undo the most recent user turn together with every still-live turn after it (the whole assistant response subtree); only honoured while the session is idle |
| `/redo` | Redo the most recent undo batch (one batch per `/undo`, restored newest-first, cleared if new input is sent); only honoured while the session is idle |
| `/continue` | Continue a stopped/idle session by sending a "Please continue." prompt |
| `/cancel <request-id>` | Cancel a running request by id |
| `/stop` | Stop the request running on the attached session (same as `/cancel 0`) |
| `/ping` | Health check |

`/stop` (or `Esc`) stops the request running on the attached session and terminates
the command it is running: its whole process group gets `SIGTERM` and a short
grace before `SIGKILL`, while a process detached on purpose (`setsid`, `nohup`)
survives.

In the session manager (`Alt+S`), `j`/`k` or the mouse wheel navigate, `Enter` (or
a click on a row) attaches to the highlighted session and returns to chat, `i`
opens details, `n` creates a new session and switches this client to it, `d`
deletes, `p` pins or unpins, `a` archives, and `Esc` returns to chat. `Tab`
toggles between the live and archived lists (`a` unarchives on the archived list).
Pinned sessions sort to the top of both lists, and archiving moves a session out of
the live list into the archived one. The pin and archive keys only *ask* the
daemon — the change is applied when the daemon broadcasts the new flag state, and
a failure is shown on the page.

## Models & accounts

| Command | Description |
|---|---|
| `/model [model]` | Choose the session's model (opens the model selector when omitted) |
| `/account` | Open the AI provider accounts page |
| `/account list` | List configured AI provider accounts |
| `/account remove <name>` | Remove an AI provider account |
| `/account <name>` | Set the session's AI provider account |
| `/refresh-models [--force]` | Refresh the models.dev catalog |
| `/login <account> [--device]` | Sign in to an existing account's provider with OAuth (alias `/add-oauth`); `--device` selects the headless device-code flow |

`/refresh-models` re-fetches the models.dev catalog with a conditional GET against
the cached etag (a 304 reports "models up to date"); `--force` bypasses the etag so
the server must return a fresh catalog. It also re-reads the user overlay. The
daemon fetches on a background thread and replies with provider/model counts; a
burst of `/refresh-models` requests is coalesced into a single fetch (each
requester's status reflects its own `--force` flag, and a 304 reply is ordered
after any queued overlay reload so the counts are current).

`/login` opens the provider's consent screen in a browser via a loopback callback;
pass `--device` for the headless device-code flow on a remote or SSH host. It
stores the grant in the keystore exactly like an API key — and, like a key, stages
the account for a session that has none.

`Alt+M` opens the **model selector**: the models available on the attached
session's account (alphabetical, case-insensitively by id). Type to filter,
navigate with `↑`/`↓`/`PgUp`/`PgDn` or the mouse wheel, select with a click or
`Enter`, and dismiss with `Esc`. The list paints instantly from the daemon's cache
or the local catalog's curated ids for the account's provider, and refreshes in
place when the live fetch lands, keeping the row you are on. While it is only a
stand-in the footer reads `provisional: live models not fetched yet`; when the
account has nothing cached or seedable yet it reads
`Fetching this account's model list…` until the daemon pushes the list (or the
fetch's error, shown inline). During first-run account setup the same picker opens
by itself for the account being staged — there `Enter` only stages the model (the
session is written once, at the end of the choice) and `Esc` cancels the setup.

`Alt+A` opens the accounts page. `Enter` starts choosing that account for the
active session, and its model picker and reasoning dialog follow; nothing is
written until both are chosen, so `Esc` at any point cancels and leaves the session
as it was, and re-selecting the account the session already uses does nothing. `r`
removes an account, `c` opens the API-key modal, and `n` starts the new-account
wizard. A click on an account row does the same as selecting it and pressing
`Enter`, and the mouse wheel scrolls the highlight.

The new-account wizard (`n` on the accounts page) uses centered modal windows: a
searchable provider picker (type to filter by provider name, `↑`/`↓`/`PgUp`/`PgDn`
or the mouse wheel to navigate, `Enter` or a row click to pick — the list is
alphabetical), then a separate slug modal for the account's unique name (e.g.
`/account <slug>`). `Enter` creates the account and jumps straight to the API-key
modal.

## Reasoning

| Command | Description |
|---|---|
| `/reasoning` | Cycle the reasoning effort for the attached session's model |
| `/reasoning list` | List the available reasoning effort slugs |
| `/reasoning <level>` | Set reasoning effort (e.g. `off`, `low`, `medium`, `high`, `on`, `xhigh`, `max`); the available values depend on the model |
| `/reasoning-toggle` | Flip the session's reasoning visibility between expanded and collapsed (same as `Alt+Shift+R`) |

`Alt+R` cycles reasoning effort through the available slugs for the attached
session's model. Its status message states why it cannot: "model does not support
reasoning" (the model reports no effort levels), "no model selected — pick one
with Alt+M", or "reasoning capability not yet available" (a model is selected but
its capability has not been reported yet).

`Alt+Shift+R` / `/reasoning-toggle` flips the **bulk reasoning visibility** for the
attached session. Individual reasoning sections are collapsible by clicking their
`▶ Reasoning` header, in either mode; the chord is the whole-transcript switch. Its
decision comes from what is on screen: if any turn is showing its reasoning it
switches to **collapsed** (every body hidden, including a block that is still
streaming, so a collapse-all transcript never grows while the model thinks); if
every turn is already collapsed it switches to **expanded**, which re-applies the
per-turn default rather than forcing every body open — a turn that already has a
response stays collapsed (its answer is the primary content), a still-streaming
turn shows its reasoning live, and a turn whose answer starts while it is expanded
collapses itself at that moment. Pressing the chord drops the individual
header-click preferences, since it is a statement about the whole transcript;
clicks made afterwards override single turns again.

Shift is a real modifier in a chord, so `Alt+Shift+R` and `Alt+R` are two different
commands on both kitty-protocol and legacy terminals (a legacy terminal sends the
shifted glyph, `ESC R`, and the client reads the shift from its case — the one
casualty is Caps Lock, which those terminals cannot tell from Shift). The mode is
per session and held in memory only: it survives switching sessions but resets when
the client restarts.

## Access control

| Command | Description |
|---|---|
| `/acl add <base64-pubkey>` | Enroll a new client's transport public key in the daemon's ACL (local/Unix-socket connections only; takes effect immediately via the ACL hot-reload) |

Client allow-listing is stored in `authorized_clients.toml` and hot-reloaded
from disk. See [Security](@/agent/docs/security.md#client-trust-access-control).

## MCP servers

| Command | Description |
|---|---|
| `/mcp` | Show the state of every MCP server visible to the attached session (daemon + project tiers, tagged by tier): slug, transport, target, connected state, tool count, or last error — plus the session's project root, whether it is trusted, and any untrusted project servers being ignored |
| `/mcp reconnect <slug>` | Rebuild every connection with that slug on the running daemon (a daemon shared server, a project-shared one, or a per-session `shared = false` server) and refresh its tools |
| `/mcp reload` | Reconcile the active session's project `.mcp.json` on the running daemon and any changed or removed daemon per-session `shared = false` server — connect added servers, disconnect removed ones, rebuild changed ones, and re-resolve the affected sessions' overlays — then refresh the tool catalogue, all without a daemon restart |
| `/mcp login <slug>` | Run a PKCE OAuth sign-in for a server that declares an `oauth` block; the grant is stored in the keystore and the server reconnects itself |
| `/mcp logout <slug>` | Remove that server's stored OAuth grant |
| `/mcp trust` | Trust the active session's project MCP root (the directory of its nearest `.mcp.json`); its servers connect and their `${VAR}` values are expanded |
| `/mcp untrust` | Revoke trust for that root; its project servers stop (their connections are dropped) |
| `/mcp trust list` | List the trusted project roots |

The daemon-tier `mcp.json` and `trust.toml` hot-reload automatically via the config
watcher. Offline management lives in the `choreographr mcp` CLI (`list`, `add`,
`remove`, `reconnect`, `reload`). See the
[tools reference](@/agent/docs/tools/_index.md) for how MCP servers are configured.

## Credentials

| Command | Description |
|---|---|
| `/add-key <service> <api_key>` | Store an API-key credential (the service name must match `[a-z0-9_-]`) |
| `/add-x <service> <api_key> <api_key_secret> <access_token> <access_token_secret> <bearer_or_->_` | Store an X/Twitter credential (service name matches `[a-z0-9_-]`) |
| `/login <account>` | Sign in with OAuth instead of an API key (see [models & accounts](#models-accounts)) |
| `/remove-key <service>` | Remove a stored credential |

## Locking

| Command | Description |
|---|---|
| `/unlock [base64-key]` | Unlock the daemon — with the stored per-daemon key, or with a given 32-byte base64 key |
| `/lock` | Lock the daemon, clearing credentials from memory |

`/unlock` uses the stored per-daemon unlock key, falling back to the legacy raw
`identity.pk` file (which is copied into `known_servers.toml`). `/unlock
<base64-key>` unlocks with the given 32-byte key (base64); it is recorded into
`known_servers.toml` only after the daemon confirms the unlock. There is no
`/bind-key` command — a fresh (unbound) daemon is auto-bound on connect with a
newly generated key.

## Client

| Command | Description |
|---|---|
| `/help` | Open the keyboard-shortcut Help modal (same as `Alt+H`) |
| `/terminal` | Show terminal capabilities and setup advice (same as `Alt+T`) |
| `/quit` | Exit the TUI (same as `Alt+Q`) |

The **Help modal** (`/help` or `Alt+H`) is a centered overlay grouping the
turn-control, navigation, editing, and command chords. Command chords are read from
the same shortcut table the client dispatches on, so the page can never advertise a
key the client does not bind. It grows to its content; when it is taller than the
terminal, `↑`/`↓`/`PgUp`/`PgDn` scroll it. `Esc` or `Alt+H` closes it, and nothing
behind it takes input while it is open.

The read-only **Terminal page** (`/terminal` or `Alt+T`) shows the terminal the
client launched in (identity, version, platform, host layer, negotiated image
protocol), a checklist of the seven escape-sequence features it checked
(`supported` / `not supported` / `unknown` — an unasserted capability is never
reported as unsupported), and how to close any gap: the macOS Option-as-Meta setting
for the detected terminal, the tmux forwarding lines, or a note that a workspace
manager owns the pane. It grows to its content, scrolls with `↑`/`↓`/`PgUp`/`PgDn`
when taller than the terminal, and closes on `Esc` or `Alt+T`; nothing behind it
takes input while it is open.

Any other input is sent to the attached session as a prompt. `Alt+Q` (or `/quit`)
exits the client from any page or open modal. In `choreo-tui`, `Ctrl+C` is a
deliberate no-op (raw mode has no copy/sigint, and the chord must not insert a
literal `c`); use `Alt+Q` to exit the local client and disconnect from the daemon
without requesting daemon shutdown.

## Keyboard shortcuts

Command shortcuts use `Alt+` — the `Ctrl+<letter>` space is reserved for readline
editing keys.

| Shortcut | Action |
|---|---|
| `Alt+A` | Accounts page |
| `Alt+S` | Session manager |
| `Alt+M` | Model selector |
| `Alt+R` | Cycle reasoning effort |
| `Alt+Shift+R` | Expand or collapse every reasoning section |
| `Alt+T` | Terminal page: capabilities and setup advice |
| `Alt+H` | Help modal |
| `Alt+Up` / `Alt+Down` | Undo / redo one undo batch (requires an idle session) |
| `Alt+Enter` | Continue |
| `Alt+Q` | Quit |

## Editing keys

The prompt honours the shell's readline bindings. Movement: `Ctrl+A`/`Ctrl+E`
(start/end of the logical line), `Ctrl+B`/`Ctrl+F` (one character),
`Alt+B`/`Alt+F` (one word), `Home`/`End` (line edges), `Ctrl+Home`/`Ctrl+End`
(buffer edges). Killing and editing: `Ctrl+D` (delete character),
`Ctrl+H`/`Backspace` (delete character back), `Ctrl+K` (kill to end of line),
`Ctrl+T` (transpose), `Ctrl+W` (kill word back), `Alt+D` (kill word forward),
`Alt+Backspace` (kill word back), `Ctrl+U` (kill to line start). History:
`Ctrl+P`/`Ctrl+N` (previous/next prompt, the same as `↑`/`↓`). Every app command
lives on an `Alt+` (or `Alt+Shift+`) chord, so these `Ctrl+`/`Alt` editing chords
are free. The editing chords stay shift-insensitive — `Ctrl+Shift+D` is still
`Ctrl+D` — because a legacy terminal cannot express that difference for a control
chord.

`Ctrl+Backspace` clears the draft prompt in the input box, emptying the whole draft
wherever the cursor sits (`Ctrl+W` deletes the previous word, and `Ctrl+U` clears
only up to the cursor). It is inert while browsing prompt history with `↑`, where it
can neither clear nor detach the recalled entry.

## Mouse and terminal integration

Drag to select text in the history pane; on release it is copied to the system
clipboard automatically (via the OSC 52 escape sequence, so it works in
kitty/wezterm/ghostty/alacritty ≥0.13/Windows Terminal and over SSH/tmux, and is a
silent no-op in terminals without OSC 52 support such as macOS Terminal.app), and
the status line reports "Selection copied to clipboard.". Only the message text is
selected — the box chrome around turns (the `┃` gutter, padding, and trailing fill)
is excluded from both the highlight and the copy. Wrapped text is copied
*unwrapped*: rows the renderer folded onto separate lines because the pane is
narrow are re-joined into the original text (paragraph wraps regain their single
space, verbatim tool output is reproduced byte-for-byte), while real line/paragraph
breaks — and the blank spacer rows the renderer leaves between blocks — stay
newlines, so copying a heading and its paragraph keeps the blank line between them.
Selections over 1 MiB are refused with a "too large to copy" status — a UI-loop
latency guard, not a terminal limit, since the escape bytes for that much text run
to several megabytes written between two frames (and many terminals cap or drop an
oversized OSC 52 paste anyway). Selection starts only on plain text — clicking a
reasoning/tool-result header still toggles it, a plain click without a drag copies
nothing, and scrolling mid-selection — by wheel or because new content streams in
— keeps the starting point pinned to the text while the selection tracks the
cursor.

The client sets the terminal's window/tab title (OSC 2) to `choreo-tui` and, once a
session is attached, `choreo-tui — <session title>` (emitted only on change, cleared
on job-control suspend and at exit). It reports each session's state to the
terminal via the **Program Status Protocol** (OSC 7501): idle/working from the live
session status, plus a `done`/`error` outcome (and `idle` after a cancel) that
survives the prompt which follows it — so a background agent that just finished
keeps its `done` record after its status drops to idle. A `working` record also
carries `progress` (0-100) where the client has an honest figure for how much of the
work is done — a retrying request reports its attempt count, while the
context-window fill gauge stays on the OSC 9;4 progress bar rather than in
`progress`. A live `/login` (OAuth or device-code) flow publishes its own `blocked`
record with `kind=auth`, titled with the account and carrying the streamed status
line, and is cleared when the modal closes or the flow is cancelled. The record's
`title`/`msg` fields are stripped of control characters and capped to the protocol's
byte limits. Every report is a per-session (or per-login) *child* record, so a
terminal that maps the OSC 9;4 progress bar onto the status *root* record never has
a progress update wipe a real status report.

The client sets the mouse pointer's shape (OSC 22, using CSS cursor names that
Ghostty, kitty and foot accept) to say what is under it: a **pointing hand** over
the scrollbar column and over the clickable reasoning / tool-result headers, an
**I-beam** over the chat history's selectable text and over the composer input box,
and the ordinary **arrow** everywhere else. It follows the pointer position reported
with **any** mouse event — motion, drag, click or wheel notch — not motion alone, so
it keeps tracking on a terminal that reports a held button's movement as a drag (or
that has stopped reporting motion altogether, in which case the next click or wheel
notch re-enables mouse tracking), is emitted only when the shape actually changes,
is reset to the arrow on job-control suspend and at exit, and is recomputed from the
current layout — so a pointer sitting over a target that disappears (a scrollbar
hidden now that the history fits) falls back to the arrow without needing another
mouse move. Each frame is also written inside a **synchronized update** (DECSET
2026) so the terminal presents it atomically instead of painting a half-drawn
screen; terminals without the mode ignore the markers.
