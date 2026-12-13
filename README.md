# MintGuard — Solana Token Due-Diligence Agent

▶ Demo video (2 min): https://youtu.be/znYaWag6dv4

> Someone just dropped a token link in chat and you're about to ape in?
> Paste the mint address into MintGuard first. It investigates market data,
> liquidity pools and on-chain authorities in about a minute, then returns a
> plain-language risk report with a 0–100 safety score and evidence for
> every red flag. Built for Solana traders vetting a token link someone just
> dropped in chat — before the buy button, not after.

Built for the **Long Tail: a CoinGecko API Hackathon on Solana** (AI Agents track).
Read-only by design: no wallet signing, no real funds, no transactions.

A fresh launch caught by the trending scan — 40/100, five red flags, each
one quoted with the data behind it:

![MintGuard red-flag report card](examples/demo_2026-12-12/ui_report_mooncat.png)

The agent also patrols on its own: the trending scan batch-scores whatever
is hot on Solana right now (trending ≠ safe — that day's scores ran 40–70):

![MintGuard trending scan](examples/demo_2026-12-12/ui_trending_scan.png)

And the boring end of the scale, Wrapped SOL at 100/100:

![MintGuard report card](examples/demo_2026-12-11/ui_report_sol.png)

## Quick start

Runs in ~60 seconds, no API key needed. Python 3.11+.

```bash
git clone https://github.com/af3r/mintguard.git mintguard && cd mintguard
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Vet a token (Wrapped SOL shown; swap in any mint address):
PYTHONPATH=src python -m mintguard.cli So11111111111111111111111111111111111111112
```

That's it — the free no-key endpoints carry the whole demo. If you have a
CoinGecko Demo/Pro key, drop it in `.env` (see `.env.example`) for higher
rate limits; the client picks the right host automatically.

Web UI, if you'd rather click:

```bash
streamlit run src/mintguard/app.py
```

Two modes: **Single-token due diligence** (paste a mint, or use the
SOL / BONK / USDC presets) and **Trending scan** — the agent acting on its
own, batch-briefing the trending Solana pools on CoinGecko's on-chain
surface instead of waiting to be asked. The CLI mirrors both:

```bash
PYTHONPATH=src python -m mintguard.cli --trending 6
```

Example outputs are in `examples/`; `examples/demo_2026-12-11/` and
`examples/demo_2026-12-12/` hold the demo smoke runs (Wrapped SOL 100/100
LOW RISK, a same-day fresh launch at 40/100 HIGH RISK, USDC authority
flags, trending-scan briefings, UI screenshots).

## How CoinGecko API is used

CoinGecko data is the core of MintGuard — every report section and every
risk flag cites it:

| Endpoint | What it drives in the report |
|---|---|
| CoinGecko API `/coins/markets` | Market surface: price, market cap, FDV, 24h volume, multi-period price changes. Feeds the market-cap/liquidity mismatch and abnormal-move flags. Works with no key on the free endpoint; an optional Demo/Pro key in `.env` raises limits (the client auto-selects the public vs Pro host, since Pro keys are rejected by the public host). |
| GeckoTerminal `networks/solana/tokens/<mint>` | Token identity on the on-chain surface: whether the token is indexed as a CoinGecko coin at all (a fresh launch usually isn't — that's itself a flag, and the report falls back to on-chain data by design). |
| GeckoTerminal `networks/solana/tokens/<mint>/pools` | Liquidity surface: top-pool reserve (depth), pool creation time (age), 24h volume, buy/sell transaction structure. Feeds the "paper liquidity", brand-new pool and extreme volume/liquidity flags. |
| GeckoTerminal `networks/solana/trending_pools` | The trending scan's watchlist — what the agent proactively patrols and batch-scores. |

A local JSON cache layer (300s TTL, stale-cache fallback, 429 back-off)
keeps the agent usable within free-tier rate limits and makes demos
reproducible.

## How Solana is used

MintGuard reads Solana on-chain data in two ways — read-only, no signing:

| Source | What it drives in the report |
|---|---|
| CoinGecko on-chain (GeckoTerminal) pool endpoints | Pool/liquidity data for Solana tokens, as above. |
| Solana RPC `getAccountInfo` (`jsonParsed`) on the mint account | `mintAuthority` (can supply still be inflated?), `freezeAuthority` (can holder accounts be frozen?), `decimals`, total `supply`. |

These authority checks are the hardest rug-pull red lines and can only be
answered on-chain; they carry the largest weights in the risk engine.

## How the agent works

`investigate(mint)` orchestrates three data collectors (CoinGecko market →
GeckoTerminal pools → Solana RPC authorities), then a deterministic
multi-factor risk engine scores the token from 100 down, deducting for
evidence-backed red flags (unrenounced authorities, thin/new liquidity,
micro market cap, extreme volatility, …). The output is a Markdown report
(and a Streamlit report card) where **every flag quotes the raw data behind
it**. An optional LLM polish layer (env-flagged, off by default) can
rephrase the summary; the agent is fully functional with zero paid keys.

## Notes & limitations

- Scores are deterministic rule outputs over public data — a research aid,
  not financial advice.
- Authority flags need context: e.g. USDC keeps mint/freeze authorities by
  design (regulated issuer), which the engine flags mechanically.
- GeckoTerminal token-level `total_reserve_in_usd` can contain bad values;
  MintGuard only trusts pool-level reserves and ranks pools by 24h volume.

## License

MIT — see `LICENSE`.
