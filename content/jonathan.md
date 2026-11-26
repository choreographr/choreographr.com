+++
title = "Jonathan Brown"
description = "Software engineer with 30 years of experience building production systems across games, enterprise web, blockchain and AI agents — and the author of Choreographr."
template = "jonathan.html"
# The page was a consulting pitch at /consulting/. Old inbound links land here.
aliases = ["/consulting/"]

[[extra.social]]
name = "GitHub"
url = "https://github.com/ethernomad"
icon = "github"

[[extra.social]]
name = "X"
url = "https://x.com/choreographr_jb"
icon = "x"

[[extra.skills]]
name = "Rust"
icon = "🦀"

[[extra.skills]]
name = "C"
icon = "⚡"

[[extra.skills]]
name = "TypeScript"
icon = "📘"

[[extra.skills]]
name = "PHP"
icon = "🐘"

[[extra.skills]]
name = "SQL"
icon = "🗄️"

[[extra.skills]]
name = "Drupal"
icon = "💧"

[[extra.skills]]
name = "Solidity"
icon = "🔗"

[[extra.skills]]
name = "Bitcoin"
icon = "🪙"

[[extra.skills]]
name = "Ethereum"
icon = "⬡"

[[extra.skills]]
name = "Substrate"
icon = "🧱"

[[extra.skills]]
name = "Polkadot"
icon = "🪂"

[[extra.skills]]
name = "Event-Driven Architecture"
icon = "⚙️"

[[extra.skills]]
name = "Systems Programming"
icon = "🖥️"

[[extra.skills]]
name = "Network Protocols"
icon = "🌐"

[[extra.skills]]
name = "AI Agent Workflows"
icon = "🤖"

[[extra.skills]]
name = "Choreographr"
icon = "🎭"

[[extra.skills]]
name = "Test-First Engineering"
icon = "✅"
+++

<!-- The human-facing copy lives in templates/jonathan.html. This body is the
     plain-text version served to LLM crawlers via llms.txt / llms-full.txt. -->

Jonathan Brown is a software engineer with thirty years of experience building
production systems. He learned to program on a Commodore 64, wrote a
from-scratch multiplayer game engine in C, built enterprise web platforms for
Fortune 500 companies, wrote blockchain infrastructure for Polkadot, and now
builds AI agents. The consistent thread is event-driven, test-first systems
thinking: decoupled components, a deterministic path through the code, and
tests that define the contract rather than trail behind it.

He is the author of Choreographr, an open-source AI agent written in Rust. It is
a persistent daemon that owns your sessions, with terminal, desktop, Telegram
and ACP-editor clients attaching and detaching freely; LLM-written code runs in
a sandboxed RISC-V VM with no host syscalls; and 200+ model providers work
behind one interface across three wire protocols. Earlier he wrote the Acuity
Index, a config-driven event indexer for Substrate chains, and the on-chain
content system that preceded Choreographr's Content network — both funded by
Web3 Foundation grants and the Kusama Treasury, and both in safe Rust.

Career, in order:

- 1990–2000, early experimentation: Commodore BASIC and GW-BASIC games, an
  interrupt-driven GUI mouse library and a sprite editor in Turbo Pascal, and a
  Windows VoIP application written in C++ on DirectX.
- 2000–2005, game development: "Emergence", a multiplayer space-combat game
  built from scratch in C — a 200 Hz authoritative server, a custom reliable
  UDP protocol with sequence-indexed streams and a cookie handshake, BSP trees
  for collision and line of sight, an MMX-optimized software renderer, and
  zlib-compressed event-stream demo recording.
- 2005–2015, enterprise web: Drupal platforms for AIG, NAB and Flight Centre.
  He authored the pluggable managed-file Storage API (Amazon S3/CloudFront,
  Rackspace, deduplication, multi-service redundancy), the Mozilla Persona
  integration module, and Coin Tools — a Bitcoin suite with the BIP70 payment
  protocol, a bitcoind daemon interface and HD-wallet (xpub) address generation.
  He ran the Berlin Drupal community for three years and spoke at DrupalCons
  across Europe.
- 2015–present, blockchain: Acuity — an on-chain CMS and index network, first as
  an EVM solo chain with Solidity contracts, then migrated to Polkadot. The
  Acuity Index decodes Substrate events schema-lessly, keeps an embedded
  database, indexes resumably with concurrent backfill and live-head catch-up,
  and verifies light clients with GRANDPA proofs.
- 2023–present, AI: Choreographr — RISC-V sandboxing for generated code, a
  daemon plus multi-client architecture, hierarchical subsessions, encrypted
  per-credential keystores, and a zero-async engine built on threads and message
  passing rather than an async runtime.

He works in Rust, C, TypeScript, PHP and SQL, and writes Solidity for the EVM
and Rust for Substrate. The projects are on GitHub, and the working notes on
whatever he is building go out on X and in the blog.
