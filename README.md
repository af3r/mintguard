# MintGuard — Solana Token Due-Diligence Agent

> Paste any Solana token address; MintGuard investigates market data, liquidity
> pools and on-chain authorities in about a minute, then returns a plain-language
> risk report with a 0–100 safety score and evidence for every red flag.

Built for the **Long Tail: a CoinGecko API Hackathon on Solana** (AI Agents track).
Read-only by design: no wallet signing, no real funds, no transactions.

![MintGuard report card](examples/demo_2026-12-11/ui_report_sol.png)

## Installation

Requirements: Python 3.11+.

```bash
git clone <this-repo> mintguard && cd mintguard
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional; works out of the box with free no-key endpoints
```

Run the CLI:

```bash
PYTHONPATH=src python -m mintguard.cli <SOLANA_MINT_ADDRESS> --out report.md
# e.g. Wrapped SOL:
PYTHONPATH=src python -m mintguard.cli So11111111111111111111111111111111111111112
```

Run the web UI:

```bash
streamlit run src/mintguard/app.py
```

Two modes: **Single-token due diligence** (paste a mint, or use the
SOL / BONK / USDC presets) and **Trending scan** (batch briefing over the
trending Solana pools on CoinGecko's on-chain surface). The CLI mirrors both:

```bash
PYTHONPATH=src python -m mintguard.cli --trending 6
```

Example outputs are in `examples/`; `examples/demo_2026-12-11/` holds the
2026-12-11 demo smoke run (Wrapped SOL 100/100 LOW RISK, a same-day fresh
launch 40/100 HIGH RISK, USDC authority flags, a trending-scan briefing,
and a UI screenshot).

## How CoinGecko API is used

CoinGecko data is the core of MintGuard — every report section and every risk
flag cites it:

- **CoinGecko API (market surface):** price, market cap, FDV, 24h volume and
  multi-period price changes via `/coins/markets` (works with no key on the
  free endpoint; an optional Demo/Pro key can be set in `.env` — the client
  auto-selects the public vs Pro host, since Pro keys are rejected by the
  public host). Used to judge market-cap / liquidity mismatch and abnormal
  price moves.
- **CoinGecko on-chain data via GeckoTerminal endpoints (liquidity surface):**
  `networks/solana/tokens/<mint>` and `.../pools` provide top-pool reserve
  (liquidity depth), pool creation time (pool age), 24h volume, and buy/sell
  transaction structure. Used to detect "paper liquidity", brand-new pools and
  extreme volume/liquidity ratios.

A local JSON cache layer (300s TTL, stale-cache fallback, 429 back-off) keeps
the agent usable within free-tier rate limits and makes demos reproducible.

## How Solana is used

MintGuard reads Solana on-chain data in two ways — read-only, no signing:

1. **Pool / liquidity data** for Solana tokens via CoinGecko's on-chain
   (GeckoTerminal) endpoints, as above.
2. **Direct Solana RPC calls** to the public mainnet-beta endpoint
   (`getAccountInfo` with `jsonParsed` encoding) against the token's mint
   account, checking:
   - `mintAuthority` — can the supply still be inflated?
   - `freezeAuthority` — can holder accounts be frozen?
   - `decimals` and total `supply`.

These authority checks are the hardest rug-pull red lines and can only be
answered on-chain; they carry the largest weights in the risk engine.

## How the agent works

`investigate(mint)` orchestrates three data collectors (CoinGecko market →
GeckoTerminal pools → Solana RPC authorities), then a deterministic
multi-factor risk engine scores the token from 100 down, deducting for
evidence-backed red flags (unrenounced authorities, thin/new liquidity,
micro market cap, extreme volatility, …). The output is a Markdown report
(and a Streamlit report card) where **every flag quotes the raw data behind
it**. An optional LLM polish layer (env-flagged, off by default) can rephrase
the summary; the agent is fully functional with zero paid keys.

## Notes & limitations

- Scores are deterministic rule outputs over public data — a research aid,
  not financial advice.
- Authority flags need context: e.g. USDC keeps mint/freeze authorities by
  design (regulated issuer), which the engine flags mechanically.
- GeckoTerminal token-level `total_reserve_in_usd` can contain bad values;
  MintGuard only trusts pool-level reserves and ranks pools by 24h volume.

## License

MIT — see `LICENSE`.
