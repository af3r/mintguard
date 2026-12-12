# MintGuard Due-Diligence Report — USD Coin (USDC)

- **Token (Solana mint):** `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`
- **Safety score:** **55.0 / 100 — MEDIUM RISK**
- **Generated (UTC):** 2026-12-09 00:53
- **Data sources:** CoinGecko API (live), GeckoTerminal/CoinGecko on-chain (live), Solana RPC read-only (live)

## Market snapshot (CoinGecko)
- Price: $0.9982444636
- Market cap: $69166346184.5727
- FDV: $8850936482.97676
- 24h volume (GeckoTerminal): $510925738.859171

## Liquidity (GeckoTerminal pools)
- Top pool: `Czfq3xZZDmsdGdUyrNLtRhGc47cXcZtLG4crryfu44zE` (SOL / USDC)
- Reserve: $14586588.6728
- Pool created: 2026-05-01T00:00:06Z
- 24h volume: $66175447.9494849

## On-chain authorities (Solana RPC, read-only)
- Mint authority: BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG
- Freeze authority: 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar
- Decimals: 6  ·  Supply (raw): 8866486767578436

## Red flags (2)
- **[HIGH -25pts] Mint authority NOT renounced** — mintAuthority = BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG (supply can be inflated)
- **[HIGH -20pts] Freeze authority NOT renounced** — freezeAuthority = 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar (holder accounts can be frozen)

_MintGuard is a research tool, not financial advice. Scores are deterministic rule outputs over public data; always verify independently._
