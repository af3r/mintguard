# MintGuard Due-Diligence Report — USD Coin (USDC)

- **Token (Solana mint):** `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`
- **Safety score:** **55.0 / 100 — MEDIUM RISK**
- **Generated (UTC):** 2026-12-12 01:29
- **Data sources:** CoinGecko API (live), GeckoTerminal/CoinGecko on-chain (live), Solana RPC read-only (live)

## Market snapshot (CoinGecko)
- Price: $1.0024565454
- Market cap: $69909580590.3721
- FDV: $8521663469.9396
- 24h volume (GeckoTerminal): $498206869.788228

## Liquidity (GeckoTerminal pools)
- Top pool: `Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE` (SOL / USDC)
- Reserve: $14278964.7834
- Pool created: 2026-05-01T00:00:06Z
- 24h volume: $61786070.1029703

## On-chain authorities (Solana RPC, read-only)
- Mint authority: BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG
- Freeze authority: 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar
- Decimals: 6  ·  Supply (raw): 8499538186198562

## Red flags (2)
- **[HIGH -25pts] Mint authority NOT renounced** — mintAuthority = BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG (supply can be inflated)
- **[HIGH -20pts] Freeze authority NOT renounced** — freezeAuthority = 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar (holder accounts can be frozen)

_MintGuard is a research tool, not financial advice. Scores are deterministic rule outputs over public data; always verify independently._
