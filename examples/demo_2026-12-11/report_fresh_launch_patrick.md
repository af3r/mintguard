# MintGuard Due-Diligence Report — Patrick and Dudik (PATRICK)

- **Token (Solana mint):** `21aPMkBvA8WT4fD4a7bBkNyqk3Q39crcasWLPqC4pump`
- **Safety score:** **40.0 / 100 — HIGH RISK**
- **Generated (UTC):** 2026-12-11 02:01
- **Data sources:** CoinGecko API (unavailable), GeckoTerminal/CoinGecko on-chain (live), Solana RPC read-only (live)
- *Note: "CoinGecko API (unavailable)" on a fresh launch means the token isn't indexed as a CoinGecko coin yet, so the report falls back to CoinGecko on-chain (GeckoTerminal) data — by design, not a failure.*

## Market snapshot (CoinGecko)
- Price: $2.64544e-06
- Market cap: $n/a
- FDV: $2,645
- 24h volume (GeckoTerminal): $474.57

## Liquidity (GeckoTerminal pools)
- Top pool: `8GEjFiLNZKSnbAWnMim9VHbYvo9K47W8U7brMXSmNV7J` (PATRICK / SOL)
- Reserve: $1921.4405
- Pool created: 2026-12-11T01:55:17Z
- 24h volume: $644.04

## On-chain authorities (Solana RPC, read-only)
- Mint authority: null (renounced)
- Freeze authority: null (renounced)
- Decimals: 6  ·  Supply (raw): 1000000000000000

## Red flags (4)
- **[HIGH -25pts] Top pool liquidity critically low** — top pool reserve = $1,921
- **[HIGH -20pts] Top pool is brand new** — pool created 2026-12-11T01:55:17Z (0d ago)
- **[MEDIUM -10pts] Extreme 24h price move** — 24h change = 56.6%
- **[LOW -5pts] Not indexed as a CoinGecko coin** — GeckoTerminal token has no coingecko_coin_id (less external coverage)

_MintGuard is a research tool, not financial advice. Scores are deterministic rule outputs over public data; always verify independently._
