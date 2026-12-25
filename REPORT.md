# Tokenised real-world assets (RWA) — 20-project map, December 2026

Snapshot date **2026-12-25** · issuer pages read **2026-12-25** · all figures are what the cited source said on that date.

## 1. What this file covers, and what it does not

Twenty tokenised-RWA projects taken from the DefiLlama `RWA` category (199 protocols in that category in the same snapshot), ordered by the aggregator's TVL. Together they hold **$2.18B** of DefiLlama-reported TVL; the three largest are **47%** of that.

- **TVL is not AUM.** `tvl_usd` is the aggregator's number at the snapshot date. It is a secondary source and is labelled as such.
- **Issuer numbers are only repeated when they were literally on the issuer page** at the fetch time; the captured snippet is in `data/issuer_claims.json` and the exact wording is in `data/sources.csv`.
- **6 of 20 rows carry an overlap flag** (stablecoin wrappers and protocol-level labels). They are kept visible but must not be added to the fund they hold, or the same dollar is counted twice.
- **Source completeness: 7/20 projects have a dated issuer-page number.** 13 home pages were JavaScript apps with no figure, returned HTTP 429, or had no issuer URL in the record — they are marked NOT COMPLETE rather than filled with a guess.

## 2. The twenty (DefiLlama TVL, USD, 2026-12-25)

| # | Project | Type | TVL | Chains | Issuer page says | Flag |
|---:|---|---|---:|---|---|---|
| 1 | Huma | private credit / payment financing | 416,986,592 | Solana; Ethereum; Stellar; Monad | no AUM/TVL figure on homepage (JS app or none) | — |
| 2 | Ethena USDtb | tokenized treasury wrapper (USDtb) | 336,097,078 | Ethereum; Solana | no AUM/TVL figure on homepage (JS app or none) | overlap |
| 3 | Re | reinsurance | 259,220,536 | Ethereum; Base; Arbitrum; Avalanche | page returned HTTP 429 | — |
| 4 | RealT Tokens | real estate (tokenized property) | 155,092,180 | xDai | not fetched (no issuer URL in record) | overlap |
| 5 | R25 | tokenized fund / yield | 130,762,411 | Pharos; Sui | $130.76M — TVL shown on issuer homepage | — |
| 6 | Theo Network thUSD | tokenized treasury backing (thUSD) | 125,658,273 | Ethereum | no AUM/TVL figure on homepage (JS app or none) | overlap |
| 7 | Ember | tokenized fund | 110,692,688 | Ethereum; Sui; Base; Pharos; Monad; Arbitrum; Bi | no AUM/TVL figure on homepage (JS app or none) | — |
| 8 | Valos | yield / credit (Monad) | 106,955,182 | Monad | no AUM/TVL figure on homepage (JS app or none) | — |
| 9 | Lofty | real estate (tokenized property) | 101,502,237 | Algorand | $100M / $36M — two figures on issuer homepage; the page does | — |
| 10 | Frax USD | stablecoin with RWA collateral | 89,698,651 | Ethereum | no AUM/TVL figure on homepage (JS app or none) | overlap |
| 11 | Sky RWA | RWA exposure of the Sky protocol | 78,844,930 | Ethereum | $10.78B / $1.04B — Sky homepage figures; not RWA-specific, s | overlap |
| 12 | USD AI | GPU-backed loans | 61,793,222 | Arbitrum | $600M+ originated — GPU-backed loans originated, per issuer  | — |
| 13 | Usual USD0 | stablecoin backed by RWA | 47,446,900 | Ethereum | no AUM/TVL figure on homepage (JS app or none) | overlap |
| 14 | Brickken | tokenisation platform (infrastructure) | 42,687,745 | Binance; Ethereum; Base; Avalanche; Polygon | $660M TTV — Total Tokenized Value on issuer homepage | — |
| 15 | KAIO | tokenized funds | 32,684,218 | Sei; Immutable zkEVM; Aptos; Near; Avalanche; Et | $64.7M TVL — issuer homepage TVL line (MCAS/MACRO/VOLT/SCOPE | — |
| 16 | GoldFinger | RWA project (see description) | 23,542,862 | Binance | no AUM/TVL figure on homepage (JS app or none) | — |
| 17 | Anemoy Capital | tokenized funds (manager) | 18,813,885 | Ethereum; Base; Celo | no AUM/TVL figure on homepage (JS app or none) | — |
| 18 | Paimon | RWA (see description) | 14,185,407 | Binance | $23.8M system TVL / $4.2B cumulative volume — issuer homepag | — |
| 19 | Defa By InvoiceMate | invoice financing | 12,336,429 | Starknet; Stellar; ZIGChain | no AUM/TVL figure on homepage (JS app or none) | — |
| 20 | Clearpool TPOOL | T-bill pool (Treasury) | 10,603,611 | Flare; Ethereum | no AUM/TVL figure on homepage (JS app or none) | — |

## 3. Structure and the double-count problem

RWA TVL in this list is concentrated in a handful of wrappers and credit pools. The rows to be careful with:

- **Ethena USDtb** — wrapper: holds a tokenized treasury fund; do not add to that fund's AUM.
- **RealT Tokens** — no issuer site in the DefiLlama record; not fetched.
- **Theo Network thUSD** — stablecoin wrapper; may overlap with the underlying treasury.
- **Frax USD** — wrapper; may overlap with the collateral.
- **Sky RWA** — label, not a single issuer: may overlap with the underlying funds.
- **Usual USD0** — wrapper; may overlap with the collateral.

Practical rule used here: add only issuer-level rows; treat wrapper TVL as *the same* dollars as the fund it holds. A defensible 'RWA market size' therefore adds the collateral pools and the issuers, and subtracts every wrapper flagged above.

## 4. Where the evidence is weak

- 13 of 20 issuer sites gave no usable figure on the homepage (JS-rendered dashboards, a 429 from `app.re.xyz`, or no URL). Those rows rest on the aggregator alone.
- Where an issuer number exists it is often a different metric: Brickken's $660M is *cumulative tokenised value* (TTV, flow), USD.ai's $600M+ is *loans originated* (flow), Paimon's $4.2B is *cumulative volume* (flow). None of those is AUM.
- DefiLlama TVL counts value locked in protocol contracts; for tokenisation platforms that is not the value of the assets themselves.
- Nothing here is audited; no on-chain call was made for this table (addresses are not in the aggregator feed).

## 5. Sources

- DefiLlama protocols API — `https://api.llama.fi/protocols`, snapshot saved at `data/llama_protocols_snapshot.json` (retrieved 2026-12-25); per-protocol page URL in `data/rwa_20.csv`.
- Issuer web pages — URLs, HTTP status, fetch timestamp and verbatim snippets in `data/issuer_claims.json` and `data/sources.csv`.
- Rebuild: `python3 build_dataset.py` (stdlib only) after `python3 research.py` re-fetches the issuer pages.
