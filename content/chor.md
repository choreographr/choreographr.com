+++
title = "Regenesis"
description = "The Choreographr regenesis: ACU maps 1:1 to CHOR on a new Polkadot SDK chain, and the four tracks to a free market — Polkadot, Hydration, Uniswap via Hyperbridge and the intents venues."
template = "page.html"
+++

The Choreographr blockchain is being relaunched from the Acuity blockchain. This is a regenesis: a snapshot of all ACU balances is taken from Acuity and mapped **1:1 to CHOR** on a brand-new chain. No extra CHOR is created — only the CHOR that corresponds 1:1 to ACU balances comes into existence, and it is already sitting in the accounts that held it on Acuity.

The new chain is **also a Polkadot blockchain** — built with the Polkadot SDK and running proof-of-stake consensus, just as Acuity was. What the regenesis changes is the chain's identity, and the plan to connect it to the Polkadot relay chain and open a free market for CHOR on three exchanges: **Hydration**, natively on Polkadot; **Uniswap**, on the EVM chains; and the **intents and RFQ** venues that quote those pools.

## The road ahead

Four tracks take CHOR from the snapshot to a free market. The **Polkadot** track puts the chain on the relay chain. The three exchange tracks start when it lands and run in parallel: **Hydration**, natively over XCM; **Uniswap**, on the EVM chains over Hyperbridge; and the **intents and RFQ** venues, which quote those same pools.

The steps are phased, and the time estimates indicate how long each phase is expected to take. Where a step depends on an outside party — the Polkadot relay chain, the Hydration network and its governance, or Hyperbridge — the timing is an indication rather than a promise.

### Track 1 — Polkadot

<ul class="timeline timeline-vertical timeline-compact">

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">P0<br>now</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Choreographr regenesis</div>
      <div class="mt-1 text-night-200">The ACU snapshot maps to CHOR 1:1. Existing accounts carry over directly — no claiming step.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">P1<br>~1 month</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Connect the solo chain to Polkadot</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">P1a ·</span> Reserve a parachain ID on the relay chain (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">P1b ·</span> Register the chain as a parathread — submit its genesis state and runtime under that ID (<em>~2 weeks</em>).</div>
        <div><span class="text-brand-400">P1c ·</span> Acquire a core via Agile Coretime — bulk coretime up to 28 days with a price-capped renewal, or on-demand (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">P1d ·</span> Assign the parathread to the core and launch a collator so blocks are produced continuously (<em>~1 week</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">Once this is done the chain is a fully secured NPoS parachain — the precondition for every exchange track.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">P2<br>recurring</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Stay on the relay chain</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">P2a ·</span> Renew coretime before each lease ends — bulk coretime renews at a capped price (<em>every 28 days</em>).</div>
        <div><span class="text-brand-400">P2b ·</span> Monitor collator performance to keep blocks producing (<em>ongoing</em>).</div>
      </div>
    </div>
    <hr/>
  </li>

</ul>

### Track 2 — Hydration, natively on Polkadot

<ul class="timeline timeline-vertical timeline-compact">

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">H1<br>~1 month</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Prepare CHOR for Hydration</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">H1a ·</span> Open a bidirectional XCM (HRMP) channel between the Choreographr chain and Hydration (<em>~1–2 weeks</em>).</div>
        <div><span class="text-brand-400">H1b ·</span> Register CHOR in the Hydration asset registry so it can be transferred across (<em>~1–2 weeks</em>).</div>
        <div><span class="text-brand-400">H1c ·</span> Create a permissionless Hydration Isolated Pool and deposit initial liquidity — no listing fee (<em>~1 week</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">CHOR is now tradable over XCM as native CHOR — no bridge in the middle.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">H2<br>8+ months</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Build price discovery and liquidity</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">H2a ·</span> Grow trading volume and liquidity in the Isolated Pool (<em>continuous</em>).</div>
        <div><span class="text-brand-400">H2b ·</span> Meet the Hydration DAO's criteria for an Omnipool listing: at least 8 months of price discovery, liquidity of $100k+ on a DEX, a market cap above $1M, 40%+ of supply in circulation, active community governance, and sudo/admin control removed (<em>attained during this phase</em>).</div>
        <div><span class="text-brand-400">H2c ·</span> Present the project to the Hydration community and engage its governance; automated governance alerts set up to mitigate governance attacks (<em>ongoing</em>).</div>
      </div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">H3<br>~1 month</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">List CHOR in the Hydration Omnipool</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">H3a ·</span> Submit the listing proposal; the Hydration DAO holds a public referendum of HDX holders to approve it and set the cap (each parachain token is capped at 5% of Omnipool TVL) (<em>~2–4 weeks of voting</em>).</div>
        <div><span class="text-brand-400">H3b ·</span> Deposit the initial Omnipool liquidity — a minimum $300k–$500k worth of CHOR, depending on fully diluted valuation — and the DAO passes a motion to add it and enable trading (<em>~1–2 weeks</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">CHOR now sits in the deep, single-pool AMM with the best execution on Polkadot.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">H4<br>ongoing</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Deepen and sustain the Hydration market</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">H4a ·</span> Grow the Omnipool position over time via Hydration's DCA tooling and continuous treasury participation (<em>ongoing</em>).</div>
      </div>
    </div>
    <hr/>
  </li>

</ul>

### Track 3 — Uniswap, on the EVM chains via Hyperbridge

<ul class="timeline timeline-vertical timeline-compact">

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">E1<br>~1–2 months</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Connect CHOR to the EVM chains</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">E1a ·</span> Add ISMP to the Choreographr runtime — the ISMP host, the parachain consensus client and the Hyperbridge fungible-token pallet — and whitelist Hyperbridge (parachain 3367) as the coprocessor (<em>~2–3 weeks</em>).</div>
        <div><span class="text-brand-400">E1b ·</span> Hyperbridge governance adds the Choreographr parachain as a state machine: a Hyperbridge root-track referendum calls <code>ismp_parachain::add_parachain</code> and holds a 1,000,000 BRIDGE decision deposit (refundable). Hyperbridge provers then carry the chain's state to the EVM hosts (<em>~2–3 weeks</em>).</div>
        <div><span class="text-brand-400">E1c ·</span> Register CHOR on the Choreographr chain: the native coin stays escrowed in the pallet's custody account, and every EVM chain gets its own 18-decimal ERC-20 mapping (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">E1d ·</span> Deploy a HyperFungibleToken contract on each EVM chain and register the Choreographr pallet as its peer; the same salt and deployer give the same address on every chain (<em>~1 week per chain</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">CHOR now exists as an ERC-20 on the EVM chains — a claim on CHOR escrowed on the Choreographr chain.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">E2<br>~1 week per chain</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Open the Uniswap pools</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">E2a ·</span> Ethereum — create the CHOR/USDC pool on Uniswap (v4 or v3; both factories are permissionless) and seed the opening price (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">E2b ·</span> Base — the next venue by Uniswap volume; same steps (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">E2c ·</span> Arbitrum, BSC and Polygon — the same steps on each chain (<em>~1 week each</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">Anyone can create a Uniswap pool — the work is liquidity, not permission.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">E3<br>ongoing</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Be seen, and add depth</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">E3a ·</span> Submit CHOR to the Uniswap default token list, wallet and aggregator token lists, CoinGecko and CoinMarketCap; DexScreener and GeckoTerminal index new pools automatically (<em>ongoing</em>).</div>
        <div><span class="text-brand-400">E3b ·</span> Deepen each chain's pool as volume arrives — extend ranges and add liquidity (<em>ongoing</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">A pool exists from the first mint; a market takes liquidity and attention.</div>
    </div>
    <hr/>
  </li>

</ul>

### Track 4 — Intents and RFQ, on the EVM chains

<ul class="timeline timeline-vertical timeline-compact">

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">I1<br>~1 week</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Make CHOR priceable</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">I1a ·</span> Seed a native-asset pair beside CHOR/USDC — WETH↔CHOR on Ethereum and Arbitrum (xDAI on Gnosis) — because CoW's price estimators need a valid price for a 0.1 ETH order on Ethereum and Arbitrum, and 1 xDAI on Gnosis (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">I1b ·</span> Keep the ERC-20 plain — no fee-on-transfer or rebase — verify the source on the explorer, and move the HyperFungibleToken owner (pause and chain keys) to a multisig (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">I1c ·</span> Submit CHOR to the CoW Swap token list (GitHub Add Token issue), the Uniswap default list and the 1inch token list; CoinGecko and CoinMarketCap; DexScreener and GeckoTerminal index the pools on their own (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">I1d ·</span> Tell CoW's solvers where the deepest CHOR pool is — the price estimator quotes it, the solvers route through it (<em>~1 week</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">A pool is what an intent venue reads — there is no listing desk to apply to.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">I2<br>~1–2 weeks</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">The permissionless intent venues open</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">I2a ·</span> CoW Swap — once a price estimator quotes CHOR, orders fill through solver competition; the token-list issue is what puts CHOR in the CoW Swap UI (<em>~1–2 weeks</em>).</div>
        <div><span class="text-brand-400">I2b ·</span> 0x — the Swap API samples on-chain pools (Uniswap, Curve) automatically, so the pool makes CHOR routable with no listing; 0x limit orders are signed off-chain and settle on-chain (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">I2c ·</span> UniswapX — no allowlist: any CHOR order can be signed and filled by a permissionless filler; the Uniswap app flow needs the pool and the token-list entry (<em>~1 week</em>).</div>
        <div><span class="text-brand-400">I2d ·</span> 1inch Fusion — resolvers fill once 1inch's token list and a liquidity source cover CHOR (<em>~1 week</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">Solvers and fillers compete on the pools from Track 3 — the intent venues add no liquidity of their own.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">I3<br>~weeks</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Open the RFQ market makers</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">I3a ·</span> Bebop — ask Bebop and its market makers to quote CHOR: Bebop's token list is whatever its market makers enable (<em>~weeks</em>).</div>
        <div><span class="text-brand-400">I3b ·</span> Hashflow — a Hashflow market maker must price the CHOR pair (<em>~weeks</em>).</div>
        <div><span class="text-brand-400">I3c ·</span> 0x RFQ and UniswapX RFQ quoters — 0x RFQ liquidity is applied for through 0x, and Uniswap's RFQ auction is filled by its quoters and fillers (<em>~weeks</em>).</div>
        <div><span class="text-brand-400">I3d ·</span> 1inch Fusion resolvers — ask them to include CHOR (<em>~weeks</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">RFQ is the one gate with a counterparty: a market maker only quotes what it can hedge.</div>
    </div>
    <hr/>
  </li>

  <li>
    <div class="timeline-start font-mono text-xs uppercase text-night-400">I4<br>ongoing</div>
    <div class="timeline-middle"><div class="h-3 w-3 rounded-full bg-brand-500"></div></div>
    <div class="timeline-end timeline-box text-base">
      <div class="font-semibold text-night-50">Keep the quotes coming</div>
      <div class="mt-1 space-y-1 text-night-200">
        <div><span class="text-brand-400">I4a ·</span> Keep depth behind CHOR on each chain — a maker can only quote what it can hedge — and consider treasury incentives for solvers or makers if fills and spreads are poor (<em>ongoing</em>).</div>
        <div><span class="text-brand-400">I4b ·</span> Carry the token lists and the pools to the next chain as it launches (<em>ongoing</em>).</div>
      </div>
      <div class="mt-2 text-night-300 text-xs">No venue charges a listing fee; the gates are liquidity, token-list curation and a maker's quote.</div>
    </div>
    <hr/>
  </li>

</ul>

## What the gates cost

Every gate on the first three tracks is a deposit, a governance deposit or a network fee. Amounts are in the currency the fee is charged in — DOT, HDX, CHOR, BRIDGE, ETH, BNB or POL — with the USD value at the exchange rates and gas prices read on 16 December 2026: DOT $0.5469, HDX $0.004441, ETH $1,369.50, BNB $427.19, POL $0.05754. Deposits come back (or are held while a referendum decides); fees are spent. Track 4 has no venue fee: its cost is an AMM pool a solver can price, a token-list entry and a market maker's quote.

### Polkadot — DOT

| Gate | Native | USD |
|---|---:|---:|
| Reserve a parachain ID | 100 DOT deposit | $54.69 |
| Register the parathread | 3,145.728 DOT deposit + 0.001 DOT per head byte | $1,720.27 |
| Acquire a core (Coretime sale) | 1,000 DOT → 10 DOT per 28-day core | $546.86 → $5.47 |
| Open the HRMP channel | 100 DOT + 100 DOT deposits | $54.69 + $54.69 |
| Relay transaction fee | 0.0001 DOT/byte + weight | $0.000055/byte |

A parachain ID plus parathread registration locks 3,245.73 DOT in total ($1,774.96). The parathread deposit is charged on `max_code_size` — 3,145,728 bytes at 0.001 DOT per byte — not on the real code length; the head adds 0.001 DOT per byte. All of it is refundable on offboarding. The Coretime price is live: the current sale opens at 1,000 DOT and decays linearly to the 10 DOT floor over its 14-day leadin; a renewal pays at most the current sale price, capped at the previous price + 3%.

### Hydration — HDX and DOT

| Gate | Native | USD |
|---|---:|---:|
| Register CHOR in the asset registry (GeneralAdmin track) | 250,000 HDX decision deposit + 100 HDX submission deposit | $1,110.28 + $0.44 |
| Create an XYK isolated pool | no protocol fee — transaction fee in HDX | — |
| List CHOR in the Omnipool (OmnipoolAdmin track) | 250,000 HDX decision deposit + 100 HDX submission deposit | $1,110.28 + $0.44 |
| Open the HRMP channel (paid on Polkadot) | 100 DOT + 100 DOT deposits | $54.69 + $54.69 |

The registry and Omnipool steps go through Hydration OpenGov, so their decision deposits are held while the referendum decides. The `WhitelistedCaller` track costs 50,000 HDX ($222.06) instead of 250,000 HDX.

### Choreographr governance — CHOR

CHOR has no market price yet, so its deposits are in CHOR only.

| Gate | CHOR |
|---|---:|
| Preimage deposit | 5 CHOR + 0.001 CHOR/byte |
| Submission deposit | 0.003 CHOR |
| Decision deposit — root | 5,000 CHOR |
| — whitelisted_caller | 2,000 CHOR |
| — general_admin | 1,000 CHOR |
| — treasury_spend | 5,000 CHOR |
| — referendum_canceller / killer | 500 CHOR each |
| Transaction fee | 0.00001 CHOR/byte + 0.000000000001 CHOR per ref_time |

The runtime upgrade and the Hyperbridge whitelist are root-track decisions: each holds 5,000 CHOR while it decides.

### Hyperbridge — BRIDGE

Hyperbridge has no public BRIDGE price quote (no CoinGecko or DefiLlama listing, 16 December 2026), so its amounts are in BRIDGE only.

| Gate | BRIDGE |
|---|---:|
| Whitelist the CHOR parachain on Hyperbridge — root-track decision deposit | 1,000,000 BRIDGE |
| — whitelisted_caller track decision deposit | 400,000 BRIDGE |
| — submission deposit | 0.003 BRIDGE |
| — preimage deposit | 5 BRIDGE + 5 BRIDGE per byte |
| — referendum canceller / killer decision deposit | 100,000 BRIDGE each |
| — treasury_spend decision deposit | 1,000,000 BRIDGE |

The parachain whitelist (`ismp_parachain::add_parachain`) takes Hyperbridge's root origin, so it is a root-track referendum; its decision deposit is held while the referendum decides and can be reclaimed afterwards. Hyperbridge charges no protocol fee on Polkadot-SDK chains, and the HyperFungibleToken route has no token governor — the whitelist is the only Hyperbridge referendum, and a transfer carries only the optional `relayerFee` in the source coin.

### EVM chains — ETH, BNB, POL

Gas is measured on an Ethereum mainnet fork with the compiled `HyperFungibleToken`; the gas units are the same on every chain and only the gas price differs. Readings of 16 December 2026: Ethereum 0.127491 gwei, Base 0.006 gwei, Arbitrum 0.020066 gwei (ETH $1,369.50); BSC 0.05 gwei (BNB $427.19); Polygon 275 gwei (POL $0.05754). Rollup L1 data fees are extra.

<div class="tabs tabs-lift mt-6">

<input type="radio" name="evm-chain" class="tab" aria-label="Ethereum" checked="checked" />
<div class="tab-content bg-night-900 border border-night-700 rounded-box p-4" role="tabpanel" aria-label="Ethereum">
<div class="font-mono text-xs uppercase text-brand-400">Ethereum · 0.127491 gwei</div>
<table>
<thead>
<tr>
<th>Action</th>
<th class="text-right">Gas</th>
<th class="text-right">ETH</th>
<th class="text-right">USD</th>
</tr>
</thead>
<tbody>
<tr>
<td>Deploy the <code>HyperFungibleToken</code> contract</td>
<td class="text-right">4,244,492</td>
<td class="text-right">0.0005411337 ETH</td>
<td class="text-right">$0.74</td>
</tr>
<tr>
<td><code>configure(host, dispatcher)</code></td>
<td class="text-right">69,590</td>
<td class="text-right">0.0000088721 ETH</td>
<td class="text-right">$0.012</td>
</tr>
<tr>
<td><code>addChain</code> (register the peer)</td>
<td class="text-right">48,241</td>
<td class="text-right">0.0000061503 ETH</td>
<td class="text-right">$0.0084</td>
</tr>
<tr>
<td><code>approve</code> (per sender)</td>
<td class="text-right">46,936</td>
<td class="text-right">0.0000059839 ETH</td>
<td class="text-right">$0.0082</td>
</tr>
<tr>
<td><code>send</code> (per transfer)</td>
<td class="text-right">153,096</td>
<td class="text-right">0.0000195183 ETH</td>
<td class="text-right">$0.027</td>
</tr>
<tr>
<td>Uniswap v3 <code>createPool</code></td>
<td class="text-right">4,694,099</td>
<td class="text-right">0.0005984545 ETH</td>
<td class="text-right">$0.82</td>
</tr>
<tr>
<td>Uniswap v4 <code>PoolManager.initialize</code></td>
<td class="text-right">51,638</td>
<td class="text-right">0.0000065834 ETH</td>
<td class="text-right">$0.0090</td>
</tr>
</tbody>
</table>
<p class="text-sm text-night-200">Token setup (deploy + configure + addChain) is 0.0005561561 ETH ($0.76); one bridge transfer (approve + send) is 0.0000255022 ETH ($0.035).</p>
</div>

<input type="radio" name="evm-chain" class="tab" aria-label="Base" />
<div class="tab-content bg-night-900 border border-night-700 rounded-box p-4" role="tabpanel" aria-label="Base">
<div class="font-mono text-xs uppercase text-brand-400">Base · 0.006 gwei</div>
<table>
<thead>
<tr>
<th>Action</th>
<th class="text-right">Gas</th>
<th class="text-right">ETH</th>
<th class="text-right">USD</th>
</tr>
</thead>
<tbody>
<tr>
<td>Deploy the <code>HyperFungibleToken</code> contract</td>
<td class="text-right">4,244,492</td>
<td class="text-right">0.0000254670 ETH</td>
<td class="text-right">$0.035</td>
</tr>
<tr>
<td><code>configure(host, dispatcher)</code></td>
<td class="text-right">69,590</td>
<td class="text-right">0.0000004175 ETH</td>
<td class="text-right">$0.0006</td>
</tr>
<tr>
<td><code>addChain</code> (register the peer)</td>
<td class="text-right">48,241</td>
<td class="text-right">0.0000002894 ETH</td>
<td class="text-right">$0.0004</td>
</tr>
<tr>
<td><code>approve</code> (per sender)</td>
<td class="text-right">46,936</td>
<td class="text-right">0.0000002816 ETH</td>
<td class="text-right">$0.0004</td>
</tr>
<tr>
<td><code>send</code> (per transfer)</td>
<td class="text-right">153,096</td>
<td class="text-right">0.0000009186 ETH</td>
<td class="text-right">$0.0013</td>
</tr>
<tr>
<td>Uniswap v3 <code>createPool</code></td>
<td class="text-right">4,694,099</td>
<td class="text-right">0.0000281646 ETH</td>
<td class="text-right">$0.039</td>
</tr>
<tr>
<td>Uniswap v4 <code>PoolManager.initialize</code></td>
<td class="text-right">51,638</td>
<td class="text-right">0.0000003098 ETH</td>
<td class="text-right">$0.0004</td>
</tr>
</tbody>
</table>
<p class="text-sm text-night-200">Token setup is 0.0000261739 ETH ($0.036); one bridge transfer is 0.0000012002 ETH ($0.0016).</p>
</div>

<input type="radio" name="evm-chain" class="tab" aria-label="Arbitrum" />
<div class="tab-content bg-night-900 border border-night-700 rounded-box p-4" role="tabpanel" aria-label="Arbitrum">
<div class="font-mono text-xs uppercase text-brand-400">Arbitrum · 0.020066 gwei</div>
<table>
<thead>
<tr>
<th>Action</th>
<th class="text-right">Gas</th>
<th class="text-right">ETH</th>
<th class="text-right">USD</th>
</tr>
</thead>
<tbody>
<tr>
<td>Deploy the <code>HyperFungibleToken</code> contract</td>
<td class="text-right">4,244,492</td>
<td class="text-right">0.0000851700 ETH</td>
<td class="text-right">$0.117</td>
</tr>
<tr>
<td><code>configure(host, dispatcher)</code></td>
<td class="text-right">69,590</td>
<td class="text-right">0.0000013964 ETH</td>
<td class="text-right">$0.0019</td>
</tr>
<tr>
<td><code>addChain</code> (register the peer)</td>
<td class="text-right">48,241</td>
<td class="text-right">0.0000009680 ETH</td>
<td class="text-right">$0.0013</td>
</tr>
<tr>
<td><code>approve</code> (per sender)</td>
<td class="text-right">46,936</td>
<td class="text-right">0.0000009418 ETH</td>
<td class="text-right">$0.0013</td>
</tr>
<tr>
<td><code>send</code> (per transfer)</td>
<td class="text-right">153,096</td>
<td class="text-right">0.0000030720 ETH</td>
<td class="text-right">$0.0042</td>
</tr>
<tr>
<td>Uniswap v3 <code>createPool</code></td>
<td class="text-right">4,694,099</td>
<td class="text-right">0.0000941918 ETH</td>
<td class="text-right">$0.129</td>
</tr>
<tr>
<td>Uniswap v4 <code>PoolManager.initialize</code></td>
<td class="text-right">51,638</td>
<td class="text-right">0.0000010362 ETH</td>
<td class="text-right">$0.0014</td>
</tr>
</tbody>
</table>
<p class="text-sm text-night-200">Token setup is 0.0000875344 ETH ($0.120); one bridge transfer is 0.0000040138 ETH ($0.0055).</p>
</div>

<input type="radio" name="evm-chain" class="tab" aria-label="BSC" />
<div class="tab-content bg-night-900 border border-night-700 rounded-box p-4" role="tabpanel" aria-label="BSC">
<div class="font-mono text-xs uppercase text-brand-400">BSC · 0.05 gwei</div>
<table>
<thead>
<tr>
<th>Action</th>
<th class="text-right">Gas</th>
<th class="text-right">BNB</th>
<th class="text-right">USD</th>
</tr>
</thead>
<tbody>
<tr>
<td>Deploy the <code>HyperFungibleToken</code> contract</td>
<td class="text-right">4,244,492</td>
<td class="text-right">0.0002122246 BNB</td>
<td class="text-right">$0.091</td>
</tr>
<tr>
<td><code>configure(host, dispatcher)</code></td>
<td class="text-right">69,590</td>
<td class="text-right">0.0000034795 BNB</td>
<td class="text-right">$0.0015</td>
</tr>
<tr>
<td><code>addChain</code> (register the peer)</td>
<td class="text-right">48,241</td>
<td class="text-right">0.0000024121 BNB</td>
<td class="text-right">$0.0010</td>
</tr>
<tr>
<td><code>approve</code> (per sender)</td>
<td class="text-right">46,936</td>
<td class="text-right">0.0000023468 BNB</td>
<td class="text-right">$0.0010</td>
</tr>
<tr>
<td><code>send</code> (per transfer)</td>
<td class="text-right">153,096</td>
<td class="text-right">0.0000076548 BNB</td>
<td class="text-right">$0.0033</td>
</tr>
<tr>
<td>Uniswap v3 <code>createPool</code></td>
<td class="text-right">4,694,099</td>
<td class="text-right">0.0002347049 BNB</td>
<td class="text-right">$0.100</td>
</tr>
<tr>
<td>Uniswap v4 <code>PoolManager.initialize</code></td>
<td class="text-right">51,638</td>
<td class="text-right">0.0000025819 BNB</td>
<td class="text-right">$0.0011</td>
</tr>
</tbody>
</table>
<p class="text-sm text-night-200">Token setup is 0.0002181161 BNB ($0.093); one bridge transfer is 0.0000100016 BNB ($0.0043).</p>
</div>

<input type="radio" name="evm-chain" class="tab" aria-label="Polygon" />
<div class="tab-content bg-night-900 border border-night-700 rounded-box p-4" role="tabpanel" aria-label="Polygon">
<div class="font-mono text-xs uppercase text-brand-400">Polygon · 275 gwei</div>
<table>
<thead>
<tr>
<th>Action</th>
<th class="text-right">Gas</th>
<th class="text-right">POL</th>
<th class="text-right">USD</th>
</tr>
</thead>
<tbody>
<tr>
<td>Deploy the <code>HyperFungibleToken</code> contract</td>
<td class="text-right">4,244,492</td>
<td class="text-right">1.1672353 POL</td>
<td class="text-right">$0.067</td>
</tr>
<tr>
<td><code>configure(host, dispatcher)</code></td>
<td class="text-right">69,590</td>
<td class="text-right">0.01913725 POL</td>
<td class="text-right">$0.0011</td>
</tr>
<tr>
<td><code>addChain</code> (register the peer)</td>
<td class="text-right">48,241</td>
<td class="text-right">0.013266275 POL</td>
<td class="text-right">$0.0008</td>
</tr>
<tr>
<td><code>approve</code> (per sender)</td>
<td class="text-right">46,936</td>
<td class="text-right">0.0129074 POL</td>
<td class="text-right">$0.0007</td>
</tr>
<tr>
<td><code>send</code> (per transfer)</td>
<td class="text-right">153,096</td>
<td class="text-right">0.0421014 POL</td>
<td class="text-right">$0.0024</td>
</tr>
<tr>
<td>Uniswap v3 <code>createPool</code></td>
<td class="text-right">4,694,099</td>
<td class="text-right">1.290877225 POL</td>
<td class="text-right">$0.074</td>
</tr>
<tr>
<td>Uniswap v4 <code>PoolManager.initialize</code></td>
<td class="text-right">51,638</td>
<td class="text-right">0.01420045 POL</td>
<td class="text-right">$0.0008</td>
</tr>
</tbody>
</table>
<p class="text-sm text-night-200">Token setup is 1.199638825 POL ($0.069); one bridge transfer is 0.0550088 POL ($0.0032).</p>
</div>

</div>

Hyperbridge's transfer fee is the sender-set `relayerFee` in the source chain's coin — CHOR from this chain, ETH, BNB or POL from an EVM chain — quoted per message to cover delivery; it is separate from the gas above.

## Where CHOR will trade

<div class="grid gap-6 md:grid-cols-3">

  <div class="card bg-night-900 border border-night-700"><div class="card-body">
    <div class="font-mono text-xs uppercase text-brand-400">Polkadot · native</div>
    <h3 class="card-title text-night-50 text-base">Hydration</h3>
    <p class="text-sm text-night-200">A Polkadot DEX, reached over XCM. CHOR stays native CHOR — no bridge, no wrapper. It starts in a permissionless Isolated Pool; the Hydration DAO can then add it to the Omnipool, the shared AMM with the best execution on Polkadot.</p>
  </div></div>

  <div class="card bg-night-900 border border-night-700"><div class="card-body">
    <div class="font-mono text-xs uppercase text-brand-400">EVM chains · bridged</div>
    <h3 class="card-title text-night-50 text-base">Uniswap</h3>
    <p class="text-sm text-night-200">The deepest DEX market, reached through Hyperbridge. CHOR is escrowed on the Choreographr chain and minted as an ERC-20 on each EVM chain: one token contract per chain, all backed by the same escrow. Anyone can open a pool.</p>
  </div></div>

  <div class="card bg-night-900 border border-night-700"><div class="card-body">
    <div class="font-mono text-xs uppercase text-brand-400">EVM chains · intents</div>
    <h3 class="card-title text-night-50 text-base">Intents &amp; RFQ</h3>
    <p class="text-sm text-night-200">CoW Swap, Bebop, 0x, UniswapX and 1inch Fusion. No orderbook and no listing desk: solvers and market makers quote against the same CHOR pools, so a deep pool and a token-list entry are the gate.</p>
  </div></div>

</div>

Uniswap's deepest venues are on EVM chains Hyperbridge already connects. The five in the plan carry **81% of Uniswap's daily volume**, and every one of them is a live Hyperbridge state machine today.

| Chain | Uniswap 24h volume | Share of Uniswap | Hyperbridge state machine |
|---|---:|---:|---|
| Ethereum | $812.5M | 52.6% | `EVM-1` |
| Base | $216.0M | 14.0% | `EVM-8453` |
| BSC | $109.8M | 7.1% | `EVM-56` |
| Arbitrum | $86.5M | 5.6% | `EVM-42161` |
| Polygon | $25.4M | 1.6% | `EVM-137` |

Uniswap V2, V3 and V4 combined, 24-hour volume (DefiLlama, 16 December 2026). Hyperbridge also connects Optimism, Gnosis and Soneium — each with a fraction of the volume — so there is room to add them later.

Intent and RFQ venues quote those same pools rather than running one of their own — no orderbook, no listing desk:

| Venue | Model | 24h volume |
|---|---|---:|
| CoW Swap | batch-auction intents | $204.0M |
| Bebop | RFQ / market-maker aggregator | $168.0M |
| 0x | RFQ + aggregation + limit orders | $132.6M |
| Hashflow | RFQ | $0.53M |
| UniswapX | intent auction (inside the Uniswap aggregator) | — |
| 1inch Fusion | resolver auction (inside 1inch Swap) | — |

DefiLlama, 16 December 2026; UniswapX and 1inch Fusion are not broken out separately. A solver's quote is not a listing: it needs a pool to source CHOR from, which is why Track 4 follows the Uniswap pools in Track 3.

## Why a new chain?

Acuity was built before AI existed. Choreographr is the same Content network, rebuilt for the agent era: an all-purpose AI agent in Rust, a sandboxed RISC-V VM, and a decentralized publication network that any agent or human can write to.

The content pallets, the content model (deterministic item IDs, revision history, lifecycle flags) and the off-chain indexer are carried over from Acuity, so agents can participate as first-class publishers alongside humans. But the chain is relaunched fresh — under the Choreographr name — and every balance at the moment of the snapshot is carried across as CHOR.

## Why a DEX, and why the Polkadot relay chain

Listing CHOR on decentralized exchanges — Hydration on Polkadot, Uniswap on the EVM chains and the intent venues that quote those pools — rather than on a centralized exchange is a deliberate choice, and a key lesson from the chain's history: MIX was **debased on a centralized exchange** in the past. On a **decentralized exchange**, no single party controls the token — liquidity lives in an on-chain pool governed by the DEX's holders, there is no central counterparty holding the supply, and the price is set by the market. This means **CHOR cannot be debased** the way MIX was.

Connecting the chain to the **Polkadot relay chain** is what makes every venue reachable. As a parachain, Choreographr can move CHOR to Hydration over **XCM** — no bridge, and no centralized exchange in the middle. The same connection carries the EVM route: Hyperbridge identifies a Polkadot parachain by its para ID, and the CHOR escrow is a pallet on the Choreographr chain itself.

## No extra CHOR

No additional CHOR is minted by the regenesis. Only the CHOR that corresponds 1:1 to the ACU snapshot comes into existence, and it is already sitting in the accounts that held it on Acuity.

No venue changes the supply. Each ERC-20 on an EVM chain is a claim: it is minted only against CHOR escrowed on the Choreographr chain, and burned when that CHOR is released.
