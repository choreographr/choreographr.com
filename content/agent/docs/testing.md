+++
title = "Testing & development"
description = "Running the test suite, lints, and formatting."
weight = 12
+++

## Test runner

The recommended test runner is **cargo-nextest** ([nexte.st](https://nexte.st);
`cargo install cargo-nextest`, or `brew install nextest` on macOS), wrapped by
cargo aliases:

```bash
cargo test-fast           # unit tests (nextest; one process per test)
cargo test-lean           # unit tests with every optional feature off
cargo test-integration    # integration tests — the #[ignore] suite
cargo test-all            # unit + integration in one pass
```

Nextest runs every test in its own process, in parallel across all cores, with
per-test timeouts and retries; the aliases fail with "no such command" until it
is on `PATH`. The unit-vs-integration split is the same as libtest's:
integration tests live in crate-level `tests/` and are marked `#[ignore]`.

`cargo test-lean` is the feature-off run: it compiles the workspace with every
optional feature that is not in `default` disabled (metrics, blockchain,
mimalloc) — the only configuration that builds the metrics no-op stub backend
and the feature-off `--metrics-addr` startup refusal in `server/lifecycle.rs`,
which the `--all-features` aliases never compile, so `test-lean` catches a stub
drifting out of sync with the real backend. The MCP tool group is on by default,
so `test-lean` compiles that real backend; the feature-off `McpManager` stub is
exercised by the iOS build instead, which consumes `choreo-daemon` with
`default-features = false`.

Without nextest, the same suites run through plain libtest:

```bash
cargo test                # unit tests
cargo test -- --ignored   # integration tests
```

And regardless of the runner:

```bash
cargo clippy --workspace --all-targets   # lints
cargo fmt --all                          # formatting
```

### Nextest profile

The nextest profile lives in `.config/nextest.toml`: `fail-fast = false` (run
the whole suite even after a failure) and a 120s `slow-timeout` that aborts any
hung test. On a 16-core machine a warm `cargo test-all` clears the entire suite
(~4,100 tests, unit + integration) in ~10s wall. `test-all` excludes
`choreo-gui` (its Slint/Skia stack is too heavy for every gate run, matching its
`default-members` exclusion); run its tests with `just test-gui`. Nextest wins
on two fronts: it parallelizes across test binaries (libtest runs them one at a
time) and runs every test in its own process — which is also why the
one-binary-per-crate layout below costs nothing in isolation. Useful raw
invocations:

```bash
cargo nextest run --workspace -E 'test(ignored)'        # filterset: integration only
cargo nextest run --workspace --retries 2               # retry flaky tests
cargo nextest run --workspace --partition count:1/2     # shard for CI
```

The `test-*` aliases bake in `--workspace`, so passing `-p <crate>` to them is
rejected by cargo (conflicting flags) — run `cargo nextest run -p <crate>`
directly to scope a run to a single crate.

## Toolchains

The repo builds on **nightly** Rust by default (`rust-toolchain.toml` pins
`nightly`), so every `cargo` command — including per-crate ones such as
`cargo check -p choreo-proto` or `cargo test -p choreo-sanitize` —
automatically applies the fast per-profile `-Z` compiler flags
(`-Zshare-generics` in dev, the parallel rustc frontend in dev and release). No
opting in or remembering of flags is needed: a bare `cargo` command just builds
fast. `rustup` auto-installs the pinned channel the first time `cargo` runs in
the checkout.

The source uses **no nightly-only features**, so the code also builds on any
stable ≥ 1.100. Stable builds are a supported but explicit opt-out, because the
nightly-only flags we wire in hard-block stable *Cargo*: use the `just` recipes,
which temporarily strip those flags for one command and restore them:

```bash
just build-stable   # build on stable (release by default)
just check-stable   # type-check on stable
just test-stable    # unit tests on stable
just msrv           # check the workspace on the declared MSRV floor itself
```

The MSRV floor is declared as `rust-version` in every crate manifest (inherited
from `[workspace.package]`) and re-synced during the release preflight; keep code
and dependencies within it. See
[RELEASE.md](https://github.com/choreographr/choreographr/blob/master/RELEASE.md)
for the preflight.

## Test infrastructure

Tests use `UnixStream::pair()` for socket-less daemon↔client communication, and
mock HTTP servers for API simulation. Test coverage spans the protocol layer,
client core, daemon lifecycle, provider clients (SSE parsing, request
construction, catalog lookups), and the TUI/GUI app state.

Each crate keeps its integration suite in ONE `tests/it/main.rs` binary (one
module per test file), NOT one binary per file: cargo compiles each `tests/*.rs`
into a separate binary that statically links the whole library, so a 33-file
suite meant 33 relinks on every change. Nextest still runs every test in its own
process, so the consolidation changes nothing observable (see `AGENTS.md`).

See `ARCHITECTURE.md` for the test-runner and infrastructure details.

### MCP conformance suite

The MCP client is additionally checked against the official
`@modelcontextprotocol/conformance` **client** suite: `just mcp-conformance`
(or `scripts/mcp-conformance.sh`) builds the `mcp-conformance-client` harness
and runs the pinned suite against it for **both protocol eras** — the stateful
2025-11-25 wire and the stateless 2026-07-28 wire — diffed against the committed
expected-failures baseline at
`choreo-mcp/tests/conformance/expected-failures.yml`. It needs Node.js and
network access, so it is a CI/release-time gate, not part of `pre-commit`. Every
non-auth client scenario passes on both wires; the baseline records the OAuth
scenarios (the bare conformance client connects with a static, unauthenticated
transport and drives no sign-in, so it never gets past the server's 401
challenge) and the un-advertised elicitation scenario. A new regression fails the
run, and so does a baseline entry that has started passing, which is how the
baseline shrinks as gaps are fixed.

## Build from source

Requires a [Rust toolchain](https://rustup.rs/) — minimum supported Rust version
(MSRV) is **1.100.0** — and a [Zig toolchain](https://ziglang.org/) **0.17.1 or
newer** (`brew install zig`), which `choreographr` needs to compile the `zlob`
glob/walker dependency:

```bash
brew install zig
cargo build --release
```

Start the daemon (info logging by default):

```bash
cargo run --release -p choreographr         # default log level: info
cargo run --release -p choreographr -- -v   # debug
cargo run --release -p choreographr -- -vv  # trace
cargo run --release -p choreographr -- -q   # warnings only
cargo run --release -p choreographr -- --log-file /tmp/choreo.log
```

Then a client — each is its own crate now:

```bash
cargo run --release -p choreo-tui      # terminal UI
cargo run --release -p choreo-gui      # desktop app
cargo run --release -p choreo-im       # IM bridge
cargo run --release -p choreo-acp      # ACP bridge for editors
```

Each client accepts the same `-v`/`-q` flags and the same `--log-file` as the
daemon. Log-file paths, stderr mirroring, `RUST_LOG`, and pruning are covered by
[Configuration](@/agent/docs/configuration.md).

`choreo-tui` also takes `--attach <SESSION_ID>` to open a specific session at
startup (the CLI form of `/session switch <id>`), which lets a multiplexer or
workspace manager resume on the exact session it was showing.

### justfile

A [`justfile`](https://github.com/choreographr/choreographr/blob/master/justfile)
wraps the common workflows above — and the daemon run commands — in one place:
`just` lists every recipe, and `just help` explains the prerequisites. Install
`just` with `cargo install just` (or `brew install just` on macOS); the recipes
require the same toolchain as [Build from source](#build-from-source) (cargo
≥ 1.100 + zig), and nextest only where noted:

```bash
just preflight            # verify cargo + zig (+ optional nextest) are present
just build                # cargo build --workspace (release by default)
just check                # cargo check --workspace --all-targets (fastest CI signal)
just check-macos          # macOS cross-compile gate: type-check every lib for aarch64-apple-darwin
just check-windows        # Windows cross-compile gate: type-check every lib for x86_64-pc-windows-gnu
just check-cross          # both foreign-target gates above in one command (check-windows + check-macos)

just test                 # full suite via nextest (alias of just test-all)
just test-fast            # unit tests via nextest
just test-lean            # unit tests, every optional feature off (nextest)
just test-integration     # integration tests (the #[ignore] suite) via nextest
just test-libtest         # unit tests via libtest (no nextest required)
just test-crate choreo-proto   # a single crate via nextest
just test-gui             # the GUI crate alone (excluded from `test-all`/`test-fast`)
just msrv                 # check the workspace on the declared MSRV floor (root Cargo.toml's `rust-version`)
just coverage             # line coverage of the test-all suite (cargo-llvm-cov ≥ 0.9.1; extra args pass through, e.g. --html --open)
just coverage-lcov        # the same as an lcov file + per-crate summary table (what the coverage CI job runs)

just fmt                  # cargo fmt --all
just clippy               # lint the workspace (all targets + features)
just check-supply-chain   # dependency gate: deny.toml bans + RustSec advisories + cache scan
just install-cargo-deny   # install the policy tool (cargo-deny) that check-supply-chain prefers
just pre-commit           # the commit gate: clippy-strict + test-all + fmt
just pre-release          # the release gate: preflight + release-state + fmt-check + clippy-strict + test-all + the supply-chain guard + crates.io token check, then push master + dispatch the release-workflow dry run
just release-notes X.Y.Z  # preview the release notes, generated from commit messages by git-cliff
just check-release-state  # release preflight: on master, clean, not behind origin/master
just check-crates-io-token  # confirm the stored crates.io token authenticates (release preflight)
just release-workflow-dry-run  # push master + kick the release workflow (workflow_dispatch; builds all platforms, creates no release)

just daemon -v            # run the daemon with debug logging
just tui / gui / im / acp # run the other clients (im takes e.g. `just im telegram`)
```

`just --set profile debug build` switches the build profile (default `release`);
`CARGO_FLAGS` (env) appends flags to every cargo invocation. The nextest-backed
recipes (`test`, `test-fast`, `test-lean`, `test-integration`, `test-all`,
`test-crate`, `shard`, `retry`) fail with an install hint until `cargo-nextest`
is on `PATH`. The coverage recipes additionally need cargo-llvm-cov ≥ 0.9.1 and
the `llvm-tools-preview` component (`just install-cargo-llvm-cov` installs
both); the `coverage` CI workflow runs `just coverage-lcov` and posts the
per-crate table on each run's summary page.

### Android (Termux) binaries

The suite binaries (`choreographr`, `choreo-tui`) run under Termux on Android.
[`scripts/build-android.sh`](https://github.com/choreographr/choreographr/blob/master/scripts/build-android.sh)
cross-builds them via [cargo-ndk](https://github.com/bbqsrc/cargo-ndk) and
stages them in `target/android/<abi>/` — the staging tree that BOTH Termux
release channels consume: `scripts/build-deb-termux.sh` packages it into the
Termux-native `.deb` (`Architecture: aarch64`, files at Termux's real `$PREFIX`
path `./data/data/com.termux/files/usr/bin/` — its dpkg installs against `/`
with no chroot, so the package carries the absolute on-device path like
upstream Termux packages do; no `Depends:`, no maintainer scripts — the
release-page artifact), and the raw `adb push` flow below remains the tarball
fallback. The staging lives under cargo's `target/`, not `dist/`, because
`dist/` holds only final publishable artifacts. The build temporarily strips
the workspace's per-profile `rustflags` (same mechanism as `just build-stable`)
— profile rustflags apply regardless of `--target`, and `-C target-cpu=native`
would emit host-CPU code that traps on Android devices. The scripts auto-detect
common package-manager layouts (`/opt/android-ndk`, `/opt/android-sdk`) with no
environment variables needed.

#### One-time build-environment setup

Principle: **nothing under `/opt` is ever modified** — package-manager trees
(Arch: `/opt/android-ndk`, `/opt/android-sdk`) stay root-owned and read-only.
The SDK that gradle and the `android` CLI write into lives in your home
directory (`~/Android/Sdk`, Google's own default location), and the NDK is
*read* from `/opt` via a symlink *inside your home SDK*. Arch package names are
shown; on other distros use the Google NDK/cmdline-tools zips or distro
packages.

```bash
# 1. Rust cross-compilation targets (needed for both workflows):
rustup target add aarch64-linux-android x86_64-linux-android

# 2. cargo-ndk — drives the NDK toolchain for the suite binaries:
cargo install cargo-ndk

# 3. Packages (Arch/AUR): gradle drives the GUI's Android build (see the
#    note below); the rest are the NDK, the SDK cmdline-tools, and adb:
paru -S android-ndk android-sdk-cmdline-tools-latest android-tools gradle

# 4. A JDK for the gradle APK build (see note below) — JDK 17/21/25 all work;
#    JDK 26+ does NOT (gradle's Groovy rejects class file major version 70):
paru -S jdk21-openjdk

# 5. User-owned SDK in the standard location (all unprivileged — the AUR
#    cmdline-tools stay in /opt; we just borrow their binary via a symlink):
mkdir -p ~/Android/Sdk/cmdline-tools
ln -sfn /opt/android-sdk/cmdline-tools/latest ~/Android/Sdk/cmdline-tools/latest
ln -sfn /opt/android-ndk ~/Android/Sdk/ndk/$(sed -n 's/^Pkg.Revision *= *//p' /opt/android-ndk/source.properties)
export ANDROID_HOME="$HOME/Android/Sdk"   # persist in your shell config

# 6. SDK components (unprivileged; the `android` CLI replaces sdkmanager and
#    handles licenses automatically):
android sdk install platforms/android-35 build-tools/36.0.0
```

> **JDK version note.** `just gui-android` runs gradle
> (`android/build.gradle.kts`, AGP 9.5.3, which needs Gradle 9.6.0 or newer),
> which fails under JDK 26+ with `BUG! exception in phase 'semantic analysis' …
> Unsupported class file major version 70`. The recipe therefore auto-selects a
> compatible JDK when `JAVA_HOME` is unset — preferring JDK 21 (LTS), then 25,
> then 17 under `/usr/lib/jvm` — and falls back to the default `java` with a
> warning. Set `JAVA_HOME` yourself if your JDK lives elsewhere (Nix, sdkman, …).

If `ANDROID_HOME` is set in the shell config, the build scripts pick everything
up automatically; there is no privileged step anywhere in the day-to-day
workflow.

#### Building

```bash
just android-check                        # dry run: verify prerequisites, print what would run
just android-binaries                     # build aarch64 (arm64-v8a)
just android-binaries -- --emulator       # also build x86_64 for the emulator
just package-deb-termux                   # package target/android/arm64-v8a into the Termux .deb (no rebuild)
just gui-android                          # cargo-ndk builds the choreo-gui cdylib into android/app/src/main/jniLibs, then Gradle packages a debug APK
just gui-android bundleRelease            # the same, ending in the release AAB Google Play needs (the argument is the Gradle task)
```

Deploying the suite binaries to a Termux device:

```bash
# Option 1 — the .deb (built by `just package-deb-termux`; what the release
# page ships). Push it, then install inside the Termux shell:
adb push dist/choreographr-termux_*.deb /sdcard/choreo/
# inside the Termux shell (adb cannot write Termux's private app dir):
pkg install /sdcard/choreo/choreographr-termux_*.deb   # binaries land in $PREFIX/bin

# Option 2 — the raw tarball fallback:
adb push target/android/arm64-v8a/* /sdcard/choreo/
# then inside the Termux shell (adb cannot write Termux's private app dir):
cp /sdcard/choreo/* $PREFIX/bin/ && chmod +x \
  $PREFIX/bin/choreographr $PREFIX/bin/choreo-tui
```

### Supply-chain security

The workspace depends on `arrayref` (pinned at `0.3.9`) transitively — through
`tiny-skia` → `usvg`/`resvg` for SVG rendering in the daemon and TUI, and
`blake2b_simd` → `subxt` (blockchain feature). On 2026-08-20 the `arrayref`
maintainer's crates.io account was compromised and `arrayref@0.3.10` was
republished with a dependency on payload-downloading build scripts
(RUSTSEC-2026-0260,
[Rust blog](https://blog.rust-lang.org/2026/08/20/supply-chain-attack-on-arrayref/));
it was live for ~86 minutes before deletion. The defenses below make that class
of attack fail loudly instead of landing silently:

- **Committed `Cargo.lock`** with package checksums is the first line: builds
  resolve exactly what the lockfile pins. `just test-all`, `just clippy`, and
  `scripts/release.sh` all pass `--locked`, so the committed lockfile is
  authoritative and a silent regeneration fails instead of re-resolving against
  the live registry.
- **`deny.toml`** (enforced by `cargo-deny` via `just check-supply-chain`)
  hard-bans every version from the 2026-08-20 attack (`arrayref@0.3.10`,
  `internment@0.8.7`, `append-only-vec@0.1.9`, and the six deleted payload
  crates `proc-macro1`/`proc-macro-en`/`aovine`/`arone`/`aronenao`/`tinymember`
  by name), fails on any RustSec vulnerability or "malicious" advisory, and
  restricts all sources to crates.io.
- **`scripts/check-supply-chain.sh`** runs three layers: a scan of the local
  `~/.cargo/registry` cache for the deleted malicious `.crate` files (the Rust
  blog's own remediation `find` — neither cargo-deny nor cargo-audit can see
  idle cache files), then `cargo-deny` (preferred) or, as a fallback,
  `cargo-audit` plus a literal lockfile scan. It is a release guard: the release
  workflow runs it before publishing, and `just check-supply-chain` runs it
  locally.

RustSec advisories for the attack (`RUSTSEC-2026-0260` and friends) are in the
advisory database cargo-deny/cargo-audit fetch automatically, so any future
introduction of a flagged crate also fails the gate. For the strongest — and
heaviest — hardening, `cargo vendor` plus a `[source]` replacement in
`.cargo/config.toml` would make builds bit-for-bit reproducible from a
checked-in dependency snapshot; it is intentionally not enabled (repo size).

## Packaging & releases

Release tooling lives in
[`scripts/`](https://github.com/choreographr/choreographr/tree/master/scripts)
and the packaging assets it consumes in
[`packaging/`](https://github.com/choreographr/choreographr/tree/master/packaging)
— see
[`packaging/README.md`](https://github.com/choreographr/choreographr/blob/master/packaging/README.md)
for the per-asset breakdown. The end-to-end runbook for cutting a release
(crates.io publish, the build hosts, GitHub release, Homebrew/AUR/choreographr.com
updates) is
[`RELEASE.md`](https://github.com/choreographr/choreographr/blob/master/RELEASE.md).
The one-command flow is:

```bash
just release                # dry-run: build, tarball, SHA256SUMS, .deb/.rpm (never uploads)
just release-upload         # also run `gh release create`
just release-allow-dirty    # dry-run from a dirty tree (staged-but-uncommitted changes)
just release-tap            # dry-run: bump the Homebrew tap formula from dist/ (never pushes)
just release-tap -- --push  # commit + push the tap bump to choreographr/homebrew-choreographr
just smoke-test             # validate the tarball `just release` just built
just package-deb / package-rpm   # rebuild only the .deb / .rpm from existing artifacts
just install                # run the pinned-version installer locally (not via curl|sh)
```

Equivalently, invoke the scripts directly:

```bash
scripts/release.sh                 # dry-run: build, tarball, SHA256SUMS, .deb/.rpm
scripts/release.sh --upload        # also run `gh release create` (never uploads by default)
scripts/update-homebrew-tap.sh     # dry-run: bump the tap formula (never pushes)
scripts/update-homebrew-tap.sh --push   # commit + push to choreographr/homebrew-choreographr
scripts/smoke-test.sh dist/choreographr-<version>-x86_64-unknown-linux-gnu.tar.gz
```

Prebuilt installs (no Rust toolchain needed) use `scripts/install.sh`, which
pins the version and verifies a SHA-256 checksum before extracting the shipped
binaries (`choreographr choreo-tui` — `choreo-mcp` is a library-only crate and
ships no binary; the `choreo-im`/`choreo-acp` bridges are feature-gated and
source-build only). On Linux it also checks that the host's GNU libc is >= 2.28
and errors on hosts without GNU libc (musl-based systems). The systemd unit /
launchd agent is installed but **never auto-enabled** — the daemon is a user
service and starting it is an explicit choice (`systemctl --user enable --now
choreographr`).
