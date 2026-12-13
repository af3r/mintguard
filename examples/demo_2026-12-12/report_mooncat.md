# MintGuard Due-Diligence Report — MOONCAT (MOONCAT)

- **Token (Solana mint):** `HrXVHg2C2ckdaKtVL9N1Ls8BjTi5v9gkV4XhXErcETCH`
- **Safety score:** **40.0 / 100 — HIGH RISK**
- **Generated (UTC):** 2026-12-12 01:29
- **Data sources:** CoinGecko API (unavailable), GeckoTerminal/CoinGecko on-chain (cache), Solana RPC read-only (live)
- *Note: "CoinGecko API (unavailable)" on a fresh launch means the token isn't indexed as a CoinGecko coin yet, so the report falls back to CoinGecko on-chain (GeckoTerminal) data — by design, not a failure.*

## Market snapshot (CoinGecko)
- Price: $0.00018843
- Market cap: $n/a
- FDV: $185,188
- 24h volume (GeckoTerminal): $4,494,487

## Liquidity (GeckoTerminal pools)
- Top pool: `1EZ9JtLTgvYYSqkYsmT2ai5EWrd4Ua7Ea7ADy2nN3PH` (MOONCAT / WBTC)
- Reserve: $43293.0966
- Pool created: 2026-12-11T01:02:09Z
- 24h volume: $3,239,179

## On-chain authorities (Solana RPC, read-only)
- Mint authority: null (renounced)
- Freeze authority: null (renounced)
- Decimals: 6  ·  Supply (raw): 982794499250107

## Red flags (5)
- **[MEDIUM -15pts] Top pool liquidity low** — top pool reserve = $43,293
- **[HIGH -20pts] Top pool is brand new** — pool created 2026-12-11T01:02:09Z (1d ago)
- **[MEDIUM -10pts] Volume/liquidity ratio extreme** — 24h volume $3,239,179 vs liquidity $43,293 (ratio 74.8x)
- **[MEDIUM -10pts] Extreme 24h price move** — 24h change = -63.9%
- **[LOW -5pts] Not indexed as a CoinGecko coin** — GeckoTerminal token has no coingecko_coin_id (less external coverage)

_MintGuard is a research tool, not financial advice. Scores are deterministic rule outputs over public data; always verify independently._
