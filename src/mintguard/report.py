"""Markdown report rendering."""
from __future__ import annotations
from datetime import datetime, timezone

def render_markdown(mint: str, token_info: dict, mint_info: dict | None,
                    pools: list, result: dict, sources: dict) -> str:
    name = token_info.get("name") or "Unknown token"
    symbol = token_info.get("symbol") or "?"
    lines = [
        f"# MintGuard Due-Diligence Report — {name} ({symbol})",
        "",
        f"- **Token (Solana mint):** `{mint}`",
        f"- **Safety score:** **{result['score']} / 100 — {result['verdict']}**",
        f"- **Generated (UTC):** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}",
        f"- **Data sources:** CoinGecko API ({sources.get('market','-')}), "
        f"GeckoTerminal/CoinGecko on-chain ({sources.get('pool','-')}), "
        f"Solana RPC read-only ({'live' if mint_info else 'unavailable'})",
        "",
        "## Market snapshot (CoinGecko)",
        f"- Price: ${token_info.get('price_usd') or 'n/a'}",
        f"- Market cap: ${token_info.get('market_cap_usd') or 'n/a'}",
        f"- FDV: ${token_info.get('fdv_usd') or 'n/a'}",
        f"- 24h volume (GeckoTerminal): ${((token_info.get('volume_usd') or {}).get('h24')) or 'n/a'}",
        "",
        "## Liquidity (GeckoTerminal pools)",
    ]
    if pools:
        top = pools[0]
        lines += [
            f"- Top pool: `{top.get('address')}` ({top.get('name')})",
            f"- Reserve: ${top.get('reserve_in_usd')}",
            f"- Pool created: {top.get('pool_created_at')}",
            f"- 24h volume: ${((top.get('volume_usd') or {}).get('h24'))}",
        ]
    else:
        lines.append("- No pools found.")
    lines += ["", "## On-chain authorities (Solana RPC, read-only)"]
    if mint_info and mint_info.get("_not_found"):
        lines.append("- No mint account exists at this address on Solana mainnet.")
    elif mint_info:
        lines += [
            f"- Mint authority: {mint_info.get('mintAuthority') or 'null (renounced)'}",
            f"- Freeze authority: {mint_info.get('freezeAuthority') or 'null (renounced)'}",
            f"- Decimals: {mint_info.get('decimals')}  ·  Supply (raw): {mint_info.get('supply')}",
        ]
    else:
        lines.append("- RPC check could not run; authorities unverified.")
    lines += ["", f"## Red flags ({len(result['flags'])})"]
    if result["flags"]:
        for f in result["flags"]:
            lines.append(f"- **[{f['severity'].upper()} -{f['points']}pts] {f['title']}** — {f['evidence']}")
    else:
        lines.append("- None detected by the current rule set.")
    lines += ["", "_MintGuard is a research tool, not financial advice. Scores are "
              "deterministic rule outputs over public data; always verify independently._", ""]
    return "\n".join(lines)
