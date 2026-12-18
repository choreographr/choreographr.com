+++
title = "Cryptography and AI"
description = "How the CHOR chain is adapting to AI-accelerated cryptanalysis and quantum threats to cryptography."
date = 2026-12-18T00:00:00+00:00
updated = 2026-12-18T00:00:00+00:00
draft = false
weight = 55
template = "content-doc.html"
+++

> [!NOTE]
> This page is a snapshot, written on **18 December 2026**. No CHOR-specific
> post-quantum cryptography is deployed today. The dates and proposals below are
> indications that depend on Polkadot and its wallet ecosystem, not promises.

Cryptography is how a chain decides who owns what. CHOR relies on the
Polkadot SDK's defaults, so its path to stronger cryptography is mostly
Polkadot's path. This page sets out the threats, what CHOR uses now, how
Polkadot is responding, and what will reach CHOR — and what users will need to
do.

## Two threats, not one

Advances in AI and in quantum computing are changing how the long-term security
of current cryptography is assessed. They are different threats and should not
be conflated.

**Quantum computing.** A sufficiently capable quantum computer would run Shor's
algorithm and recover private keys from every elliptic-curve scheme, which
includes CHOR's account signatures and the relay chain's consensus keys. It
would also break RSA, elliptic-curve VRFs and pairing-based schemes. Grover's
algorithm weakens symmetric ciphers, though less dramatically. Separately,
adversaries already record encrypted traffic to decrypt later once the
capability exists — the "harvest now, decrypt later" problem, which applies to
the transport layer (RPC, HTTPS) but not to signatures.

**AI-accelerated cryptanalysis.** Large language models and formal methods such
as Lean are accelerating mathematical research, vulnerability finding, and the
analysis of hard cryptographic assumptions. In November and December 2026,
frontier AI companies disclosed results to the US government, after which the
NSA, ONCD and CISA issued an advisory calling for an immediate acceleration of
the transition to post-quantum cryptography. That advisory flags 256-bit
elliptic curves — the class CHOR's sr25519 accounts belong to — and
pairing-based cryptography, while leaving RSA and P-384/P-521 as stopgaps.
NIST said it remains confident in the post-quantum standards (FIPS 203
ML-KEM, 204 ML-DSA and 205 SLH-DSA).

The public assessment is that the recent advances are **not an immediate and
widespread threat**. Specific claims — that P-256 is "broken", or that an
`O(n¹ᐟ³)` attack would leave 256-bit curves at about 85 bits — are
**unconfirmed speculation**. There is also no such thing as "post-AI
cryptography": what makes a scheme more AI-resistant is using fewer or hybrid
hardness assumptions. Hash-based signatures have the fewest.

## What is at risk on a chain

| Surface | Primitive | If it falls |
|---|---|---|
| Account signatures | sr25519 (Ristretto255) | funds can be stolen |
| Consensus signatures | SDK / relay-chain keys | finality can be forged |
| Randomness | elliptic-curve VRFs | block production and sampling |
| Bridges and light clients | BEEFY, XCM, Hyperbridge | cross-chain funds and proofs |
| Transport | TLS (X25519) | RPC traffic recorded now, read later |
| Hashes, content IDs | blake2-256 | thought post-quantum-safe |

## What CHOR uses today

CHOR accounts are **sr25519** (Schnorrkel over Ristretto255), the Polkadot SDK
default. The regenesis carries Acuity's accounts across under the **same
`AccountId32`** and the **same SS58 prefix**. Because an sr25519 account ID is
its public key, preserving it preserves the address and everything keyed by
it — balances, content ownership, profiles and reactions.

Balances map 1:1 from ACU to CHOR with **no claim step**. A holder's existing
seed phrase authorises their CHOR account. There is nothing to migrate.

Content identifiers are derived with blake2-256, a hash that is considered
post-quantum-safe. Consensus uses the Polkadot SDK's own consensus keys: at
P0 CHOR is a solo chain, and once it becomes a parachain (P1) its security
comes from Polkadot's NPoS. Network transport is a separate layer.

| At a glance | Today | Planned |
|---|---|---|
| Accounts | sr25519, same SS58 prefix | hybrid post-quantum key via runtime upgrade |
| Consensus | Polkadot SDK / relay chain | follows Polkadot's upgrades |
| Content IDs | blake2-256 | unchanged |
| Bridges | Hyperbridge / XCM | depends on both ends of each bridge |
| Transport | TLS | hybrid key exchange where supported |

## How Polkadot is adapting

In June 2025 the Web3 Foundation published a post-quantum roadmap for Polkadot
and JAM: ML-DSA (Dilithium) for validator signatures, Falcon/FN-DSA for
accounts, a FRI-based proof to migrate accounts from an existing seed, a
hash-based randomness beacon to replace VRFs, and post-quantum versions of
ELVES, Sassafras and BEEFY. Hashes stay as they are.

In December 2026 Parity accelerated the transition. The target is to make
post-quantum account security **available for adoption across parachains by
the end of Q1 2027**. Users will first be able to switch to ML-DSA keys; a
mechanism will then let an existing account be retained while it can only be
accessed with the new key. Validator keys can rotate and are upgraded in the
background, without waiting for JAM. JAM (due mid-2027) is designed around an
ML-DSA validator key registered via Asset Hub. Support for FN-DSA follows once
it is standardised.

A forum update on 4 December 2026 summarised the in-progress design more
concretely: RFC 165 is a draft for **hash-based and hybrid accounts**, in which
an existing sr25519 account attaches a Falcon key and requires both signatures.
Hash-based SLH-DSA (SPHINCS+) is offered where the fewest assumptions matter.
RFC 144 drafts a post-quantum ELVES, and VRF keys can move to Decaf448 as an
interim. Consensus keys are upgraded in the background, without user action.

For CHOR, the important part is what parachains inherit: account-signature
support arrives through a Polkadot SDK runtime upgrade. Consensus security is
upgraded centrally on the relay chain.

## How CHOR is adapting

- **It inherits Polkadot's roadmap.** Account-level post-quantum support
  reaches CHOR through the Polkadot SDK release train and a forkless runtime
  upgrade when it is available. Polkadot's target for parachains is end Q1
  2027; CHOR does not set that date and will not promise it.
- **The regenesis is a clean start.** The chain is new, and the snapshot keeps
  the same account IDs, so there is no legacy elliptic-curve state to unwind
  and nothing to move.
- **The migration is in place, not a transfer.** When the SDK support lands,
  an existing sr25519 account will be able to keep its address and attach a
  post-quantum key — hybrid, with both signatures required. That avoids the
  usual migration cost: no balance transfer, no unstaking and no unlocking.
  Standalone post-quantum accounts (for example SLH-DSA) can be offered later
  for anyone who wants to transfer to one.
- **Bridges and XCM are the harder edges.** Hyperbridge, Hydration and the
  light clients on either side must verify post-quantum signatures too. CHOR
  cannot be post-quantum on its own while a bridge is not.
- **Forkless upgrades are the mechanism.** CHOR changes cryptography the same
  way it changes anything else: a runtime upgrade, no hard fork.

### What users need to do

Nothing, for the regenesis. Keep your existing key or seed phrase: the same
sr25519 key controls the same account ID under the same SS58 prefix, and there
is no claim step. When post-quantum accounts become available, upgrading in
place will be optional and will be announced through the usual channels.

## Open risks and unknowns

- FN-DSA (Falcon) is not yet standardised — key derivation details are still
  being finalised — and RFC 165 is a draft.
- The exact nature of the late-2026 AI disclosures is not public. Some claims
  about 256-bit elliptic curves are speculation.
- Dates that depend on Polkadot governance, wallet teams, Hydration or
  Hyperbridge are indications, not commitments.
- A bridge is only as strong as both of its ends, and chaos in one ecosystem
  can set the pace for CHOR.

## Sources

- Web3 Foundation, *Post Quantum Cryptography Roadmap for Polkadot and JAM*,
  Polkadot Forum, 5 June 2025.
  https://forum.polkadot.network/t/post-quantum-cryptography-roadmap-for-polkadot-and-jam/13232
- Parity Technologies, *Preparing Polkadot for the Post-Quantum Era*,
  9 December 2026.
  https://www.parity.io/blog/preparing-polkadot-for-the-post-quantum-era
- Jeff Burdges, *Our post-quantum and AI resilience transition after the
  advances in Nov 2026*, Polkadot Forum, 4 December 2026.
  https://forum.polkadot.network/t/our-post-quantum-and-ai-resilience-transition-after-the-advances-in-nov-2026/19829
- Polkadot Fellowship RFCs: [165 — hash-based and hybrid post-quantum
  accounts](https://github.com/polkadot-fellows/RFCs/pull/165) (draft);
  [144 — pre-ELVES soft consensus](https://github.com/polkadot-fellows/RFCs/pull/144).
- NSA, *NSA Advises Immediate Transition to Post-Quantum Cryptography to
  Protect National Security Systems*, 2 December 2026; ONCD/NSA/CISA joint
  statement.
- NIST, *NIST Statement on Implications of Recent Research on Cryptographic
  Security*, 3 December 2026.
  https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security
- Filippo Valsorda, *What to Make of the NSA Advisory*, 2 December 2026.
  https://words.filippo.io/nsa-advisory/
- Bruce Schneier, *NSA Urging Rapid Transition to Post-Quantum Cryptography*,
  3 December 2026.
  https://www.schneier.com/blog/archives/2026/12/nsa-urging-transition-to-post-quantum-cryptography.html
- Neil Madden, *Is elliptic curve crypto broken?*, 4 December 2026.
  https://neilmadden.blog/2026/12/04/is-elliptic-curve-crypto-broken/
- NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA).
