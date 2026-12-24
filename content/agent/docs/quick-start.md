+++
title = "Quick start"
description = "Run your first conversation with Choreographr."
weight = 2
+++

Choreographr is installed as two binaries: `choreographr` (the daemon) and
`choreo-tui` (the terminal client). If you haven't installed them yet, see
[Installation](@/agent/docs/installation.md).

## 1. Start the daemon

In Unix-socket mode you usually don't need to start the daemon yourself: when
`choreo-tui` can't reach a daemon, it **starts one for you** — spawning a
detached child with `--auto-exit`, so it shuts down again when the last client
disconnects. Run the daemon manually when you want full control over its
lifetime and logs:

```bash
choreographr                  # default log level: info
choreographr -v               # debug
choreographr -vv              # trace
choreographr -q               # warnings only
```

CLI flags take precedence over `RUST_LOG` (use `RUST_LOG` for a finer
per-target filter):

```bash
RUST_LOG=debug choreographr
```

## 2. Attach a client

Open a new terminal tab and run the TUI:

```bash
choreo-tui
```

## Your first conversation

Start `choreo-tui`. An **empty** session — one whose transcript has arrived and
holds no turns yet — shows a **welcome panel** carrying a single line: the one
thing left to set up and the exact key for it (no AI provider is set up yet, an
account still needs its API key, or this session has no account), and once you
are set up it invites your first message. A session whose transcript is still
loading shows an empty chat area with `loading` in the status bar, and a session
whose attach failed shows `error` there — re-enter it from the session list to
retry.

Accounts are managed right in the TUI — no config files needed. Setting up
takes three steps:

1. **Add an account** — press `Alt+A`, then `n`. Pick a provider (the most
   common ones are listed first; type to filter), keep the suggested account
   name or type your own, and paste the API key. The key is encrypted before it
   leaves the TUI.

   A provider that signs in with OAuth instead (for example a ChatGPT/Codex
   subscription) takes no key: create the account, then run
   `/login <account>` to sign in — add `--device` on a remote or SSH host.

2. **Use it in this session** — automatic for a session that has no account
   yet: once the daemon confirms the key, the TUI stages the account for this
   session and asks which model to use. Otherwise select an account on the
   `Alt+A` page and press `Enter`, or run `/account <name>`.

3. **Choose a model and its reasoning effort** — the model picker opens for you
   after step 2 (its list fills in on its own while the daemon fetches it for a
   new account; `Alt+M` opens it any time), and the reasoning dialog follows it
   with the effort levels that model supports. The account, the model, and the
   effort are written to the session **together**, once the last of them is
   chosen; `Esc` at either step cancels the whole choice and leaves the session
   untouched, so a session can never end up with an account but no model.

Switching a session's account later clears its model and returns you here: the
TUI holds you in model selection until the new model is confirmed, so a session
never keeps running on a model the new account may not offer. `Alt+R` cycles
reasoning effort for the attached session at any time.

`choreo-gui` opens the same setup as a **popup checklist** over an empty session,
with each step's controls built into it: pick a provider (or type its id), keep
or change the suggested account name, paste the API key, and click **Save key**.
Naming an existing account that has no key just adds the key. Click **Later**
(or ×) to close it; the toolbar's **Setup** button reopens it at any time. As in
the TUI, a session with no account selects the new account once the daemon
confirms the key and then loads its models; click one to finish, and the popup
closes. OAuth sign-in is not available in the GUI yet, so set up an OAuth
account from the TUI.

Then type a message and press `Enter`. Accounts can also be configured by hand
in `~/.config/choreographr/accounts.toml` (see
[Configuration](@/agent/docs/configuration.md)), with a key added via
`/add-key <service> <api_key>`.

If the TUI cannot reach or start the daemon, it exits right away and prints the
reason.

That's it — you're chatting with your agent.

## See an image inline

The agent can display images right in the terminal. Ask it to show a diagram
or a chart:

```
you: render the architecture diagram as an image
```

When the agent calls `display_image`, the image appears **inline in the chat
history** — PNG, JPEG, or vector SVG (SVG is rasterized at display resolution,
so diagrams stay crisp). Click the image for a fullscreen view; press `Esc` to
dismiss. Images render via the kitty graphics protocol or sixel where
supported, with a universal fallback that works in any terminal. See the
[Terminal client](@/agent/docs/terminal.md) page for details.
