+++
title = "Installation"
description = "Install Choreographr with Homebrew, a .deb or .rpm, a manual tarball download, a FreeBSD tarball and rc.d service, a Windows zip, cargo-binstall, or a Cargo build."
weight = 1
+++

Every release ships **two prebuilt binaries** — `choreographr` (the daemon)
and `choreo-tui` (the terminal client) — for **Linux (x86_64 and aarch64)**,
**macOS (Apple Silicon and Intel)**, **FreeBSD (x86_64)**, **Windows
(x86_64)**, and **Android (Termux, aarch64)**. All install routes below use
these binaries except the Cargo source build; none of them need a Rust or Zig
toolchain at install time. The binaries are built by the GitHub Actions
`release` workflow on every `vX.Y.Z` tag.

(`choreo-im` and `choreo-acp` ship only as source builds — `cargo build -p
choreo-im` / `cargo build -p choreo-acp` — and `choreo-mcp` is a library-only
crate with no binary.)

## macOS

### Homebrew

The `choreographr/choreographr` tap provides a prebuilt formula — no
toolchain needed:

```bash
brew tap choreographr/choreographr
brew trust choreographr/choreographr
brew install choreographr
brew services start choreographr
```

Homebrew 6.0 and later refuse to load non-official taps until they are
explicitly trusted (loading a tap can run Ruby code from it) — that's what
the `brew trust` step is for.

The tap formula picks the archive by CPU at install time — Apple Silicon
machines get the native `aarch64-apple-darwin` tarball, Intel Macs the
`x86_64-apple-darwin` one — so the same commands serve both. `brew services`
registers a **launchd agent**, so the daemon starts at login and is kept alive
— but only because you asked; nothing is ever auto-enabled.

### Manual tarball

[Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-aarch64-apple-darwin.tar.gz) the Apple Silicon tarball, or run:

```bash
curl -fL -O https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-aarch64-apple-darwin.tar.gz
tar xzf choreographr-0.2.4-aarch64-apple-darwin.tar.gz
sudo cp choreographr choreo-tui /usr/local/bin/
```

[Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64-apple-darwin.tar.gz) the Intel (x86_64) tarball — built for
AVX2-class machines, i.e. every Intel Mac new enough to run macOS 26 — or run:

```bash
curl -fL -O https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64-apple-darwin.tar.gz
tar xzf choreographr-0.2.4-x86_64-apple-darwin.tar.gz
sudo cp choreographr choreo-tui /usr/local/bin/
```

The binaries are unsigned, so Gatekeeper quarantines them — clear the
attribute after extracting, or right-click → Open once:

```bash
xattr -dr com.apple.quarantine /path/to/choreographr
```

### curl installer

The installer pins the version and verifies a SHA-256 checksum before
extracting the shipped binaries:

```bash
curl -fsSL https://choreographr.com/install.sh | sh
```

On macOS it is the non-Homebrew route and stages the launchd agent (see
[Running the daemon](#running-the-daemon)).

## Linux

Both Linux architectures ship — **x86_64** and **aarch64** (arm64). The
`.deb`/`.rpm` and the tarball are named for the arch — use the `x86_64` asset
on an Intel/AMD box and the `aarch64` asset on an arm64 one.

All the Linux artifacts are dynamically linked against **glibc 2.28** — the
tarballs are `x86_64-unknown-linux-gnu` / `aarch64-unknown-linux-gnu`, built
with cargo-zigbuild pinned to that floor — so they run on any Linux with glibc
2.28 or newer: the RHEL 8 / AlmaLinux 8 / Rocky 8 family and every newer
distro (Debian 11+, Ubuntu 20.04+, Fedora 32+, SLES 15, ...). Musl-based
systems such as Alpine are not served by the prebuilt tarball.

### Debian / Ubuntu — .deb

[Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64.deb) the x86_64 package (or the [aarch64 package](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-aarch64.deb) on arm64), or run:

```bash
curl -fL -O https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64.deb
sudo apt install ./choreographr-0.2.4-x86_64.deb
```

On an arm64 host, fetch `choreographr-0.2.4-aarch64.deb` instead.

### Fedora / RHEL / openSUSE — .rpm

[Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64.rpm) the x86_64 package (or the [aarch64 package](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-aarch64.rpm) on arm64), or run:

```bash
curl -fL -O https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64.rpm
sudo dnf install ./choreographr-0.2.4-x86_64.rpm
```

On an arm64 host, fetch `choreographr-0.2.4-aarch64.rpm` instead.

Both packages install the two binaries and the systemd user unit
(`~/.config/systemd/user/choreographr.service`).

### Arch Linux — AUR

The prebuilt `choreographr-bin` package is **not yet published** (no
maintainer account yet; AUR registration is closed), so use the tarball or the
installer below for now.

### Any glibc distro — tarball or installer

[Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64-unknown-linux-gnu.tar.gz) the tarball, or run:

```bash
curl -fL -O https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64-unknown-linux-gnu.tar.gz
tar xzf choreographr-0.2.4-x86_64-unknown-linux-gnu.tar.gz
sudo cp choreographr choreo-tui /usr/local/bin/
```

On arm64, fetch `choreographr-0.2.4-aarch64-unknown-linux-gnu.tar.gz` instead.

Or run the installer, which checks the host's GNU libc is >= 2.28 and errors
on hosts without GNU libc:

```bash
curl -fsSL https://choreographr.com/install.sh | sh
```

## FreeBSD (x86_64)

The `x86_64-unknown-freebsd` tarball is a native build against the FreeBSD base
system — clang and the base linker, no musl. [Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64-unknown-freebsd.tar.gz) it, or run:

```bash
curl -fL -O https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64-unknown-freebsd.tar.gz
tar xzf choreographr-0.2.4-x86_64-unknown-freebsd.tar.gz
sudo cp choreographr choreo-tui /usr/local/bin/
```

Or run the installer, which puts the binaries in `~/.local/bin` and stages the
`rc.d` script next to them without ever needing root:

```bash
curl -fsSL https://choreographr.com/install.sh | sh
```

The tarball also carries `choreographr.rc`. The daemon is a per-user agent that
writes its socket and database under the running user's state and config dirs,
so running it as a **system** service means running it as an unprivileged user
with an explicit `--base-dir` — never as root, and never against the caller's
`$HOME`. The script runs the daemon as the `choreographr` user with
`--base-dir /var/db/choreographr`, and its header shows the one-time user and
data-directory setup:

```bash
sudo pw useradd choreographr -d /var/db/choreographr -m -s /usr/sbin/nologin
sudo install -d -o choreographr -g choreographr /var/db/choreographr
sudo install -m 0755 choreographr.rc /usr/local/etc/rc.d/choreographr
sudo sysrc choreographr_enable=YES
sudo service choreographr start
```

When the installer staged the script, its source is
`~/.local/bin/choreographr.rc`. The script is **installed but never
auto-enabled** — the `sysrc` line is the opt-in. `choreographr_user`,
`choreographr_command`, `choreographr_base_dir`, and `choreographr_flags` can
be overridden in `/etc/rc.conf`.

## Android (Termux)

The daemon and TUI ship for **Termux on Android 10+** as a Termux-native
`.deb`. [Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-termux_0.2.4_aarch64.deb) it, or install it inside a Termux shell with `pkg`:

```bash
curl -fL -O https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-termux_0.2.4_aarch64.deb
pkg install ./choreographr-termux_0.2.4_aarch64.deb
```

It installs `choreographr` and `choreo-tui` into `$PREFIX/bin`. The package
declares no dependencies (the binaries are static NDK/bionic executables) and
runs no maintainer scripts — Termux's `dpkg` runs as the app uid, with no root.

The tarball is the fallback: extract `choreographr-<version>-aarch64-linux-android.tar.gz`
inside a Termux shell and copy the shipped binaries into Termux's bin
directory:

```bash
cp choreographr choreo-tui $PREFIX/bin/ &&
chmod +x $PREFIX/bin/{choreographr,choreo-tui}
```

These binaries are plain NDK/bionic executables — no root, and no Termux
packages beyond the basics.

## Windows (x86_64)

Windows has no package manager for this, so grab the release asset and put the
shipped binaries on your `PATH`. [Download](https://github.com/choreographr/choreographr/releases/download/v0.2.4/choreographr-0.2.4-x86_64-pc-windows-msvc.zip) the
`x86_64-pc-windows-msvc` zip, unzip it, and add the extracted `choreographr.exe`
and `choreo-tui.exe` to your `PATH`.

The Windows build is built and smoke-tested by CI and published with every
release next to the other assets, under the same combined `SHA256SUMS`. Bugs are
welcome on the [issue tracker](https://github.com/choreographr/choreographr/issues).

## Running the daemon

The daemon is a user service that **you** start — installers place the service
file but never enable it. One of:

```bash
systemctl --user enable --now choreographr       # Linux: unit ships with the .deb/.rpm and the tarball
brew services start choreographr                 # macOS: Homebrew launchd agent
launchctl load ~/Library/LaunchAgents/com.choreographr.daemon.plist   # macOS: non-Homebrew (curl installer)
sudo service choreographr start                  # FreeBSD: after installing the rc.d script (see FreeBSD above)
choreographr                                     # ...or just run it in a terminal
```

The non-Homebrew launchd plist expects `/opt/homebrew/bin/choreographr` — edit
its `ProgramArguments` if your binaries live elsewhere.

You don't strictly have to start the daemon yourself: when `choreo-tui`'s
connection attempt finds nothing listening on the socket, it autostarts one — a
private daemon spawned with `--auto-exit`, which shuts down when the last
client disconnects. Daemon logs land in
`$XDG_STATE_HOME/choreographr/daemon-<pid>.log`. A second `choreographr`
refuses to start while another daemon is already listening.

The daemon listens on the Unix socket `$XDG_RUNTIME_DIR/choreographr.sock` and
stores its data under `~/.local/share/choreographr/` (see
[Configuration](@/agent/docs/configuration.md)).

`--version` prints the version with the release series' name — e.g.
`choreographr <version> (<series name>)` — on all five binaries, or the bare
version for an unnamed series. Once the daemon is up, attach a client
(`choreo-tui`; the bridges via `cargo run -p choreo-im` / `-p choreo-acp`).

## Any platform — cargo-binstall

[`cargo-binstall`](https://github.com/cargo-bins/cargo-binstall) installs the
prebuilt release binaries without a Rust toolchain — a one-line alternative to
the manual tarball on macOS and Linux. Install `cargo-binstall` first (a
prebuilt binary is available from its
[releases](https://github.com/cargo-bins/cargo-binstall/releases)), then:

```bash
cargo binstall choreographr choreo-tui
```

binstall reads the `[package.metadata.binstall]` metadata declared by each
crate, resolves the matching GitHub release asset for your platform (on glibc
Linux that is the `-unknown-linux-gnu` tarball for the host target, so no
`--target` is needed), verifies its checksum, and installs the binary that
crate provides. No Zig toolchain is needed.

## From source with Cargo

```bash
cargo install choreographr choreo-tui choreo-im choreo-acp --locked
```

This builds the daemon, the terminal client, and the `choreo-im` / `choreo-acp`
bridges from crates.io. Cargo accepts multiple package specs on crates.io and
with `--git`; from a local clone, run one `cargo install --path <crate-dir>` per
crate.

Requirements: a [Rust toolchain](https://rustup.rs/) — minimum supported Rust
version (MSRV) is **1.100.0** — and **Zig 0.17.1 or newer** on your `PATH`.
Zig compiles the [`zlob`](https://crates.io/crates/zlob) crate, a
SIMD-accelerated globbing and file-walking library that powers the agent's
`find`, `grep`, and related file tools; its build script compiles Zig source
at build time. Install Zig from [ziglang.org](https://ziglang.org/download/)
(or your package manager — e.g. `brew install zig`, `apt install zig`,
`pacman -S zig`).

Only source builds need Zig — Homebrew, the `.deb`/`.rpm`, the tarballs, and
`cargo binstall` all use prebuilt binaries.

## Blockchain tools

The EVM and Substrate/Polkadot blockchain tools (`evm_*`, `subxt_*` — see the
[tools reference](@/agent/docs/tools/blockchain.md)) are compiled in behind the
`blockchain` cargo feature. The release binaries enable it; when building from
source, opt in explicitly:

```bash
cargo install choreographr --locked --features blockchain
```

The tools live in the optional [`choreo-blockchain`](https://github.com/choreographr/choreographr/tree/master/choreo-blockchain)
crate — the only workspace crate that depends on `tokio` — so a build without
the feature compiles the whole alloy/subxt/tokio tree out. Once the daemon is
running, activate the group per session with `load_tools blockchain`.

## RISC-V VM tooling

The [`run_riscv`](@/agent/docs/tools/riscv.md) tool compiles guest Rust
programs **at runtime**, so the daemon needs the RISC-V bare-metal target
installed for its stable toolchain:

```bash
rustup target add riscv64imac-unknown-none-elf
```

If your default toolchain isn't `stable`, add it explicitly:

```bash
rustup target add riscv64imac-unknown-none-elf --toolchain stable
```

The daemon invokes `rustc +stable --target riscv64imac-unknown-none-elf`
whenever a `run_riscv` call passes a `source` snippet, so the target must be
installed wherever the daemon runs. Passing pre-compiled bytecode
(`program` / `program_path`) doesn't require it.

## Web page rendering

The [`retrieve_webpage`](@/agent/docs/tools/core.md#retrieve-webpage)
tool needs a **Chromium or Chrome binary installed on the host** — it does not
auto-download a browser. It prefers `chromium` on your `PATH`, then the various
Chrome bundles, and honors `CHROMIUM_BIN` / `CHROME_BIN` to point at a specific
path. Install it via your package manager (e.g. `apt install chromium`,
`brew install --cask chromium`).

Ready to chat? Head over to the [quick start](@/agent/docs/quick-start.md).
