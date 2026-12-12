"""Deterministic multi-factor risk engine.

Starts at 100 and deducts for evidence-backed red flags across three
surfaces: on-chain authorities, liquidity, and market structure.
Every deduction carries the raw evidence string used in the report.
"""
from __future__ import annotations
from datetime import datetime, timezone

def _f(v, default=0.0):
    try:
        return float(v) if v is not None else default
    except (TypeError, ValueError):
        return default

def score_token(mint_info: dict | None, token_info: dict, pools: list, market: dict | None):
    score = 100.0
    flags: list[dict] = []
    def flag(severity, points, title, evidence):
        nonlocal score
        score -= points
        flags.append({"severity": severity, "points": points, "title": title, "evidence": evidence})

    # --- On-chain authorities (Solana RPC) ---
    if mint_info is None:
        flag("medium", 10, "On-chain authority check could not run",
             "Solana RPC call failed (network/rate limit); mint/freeze "
             "authorities are unverified, not confirmed renounced")
    elif mint_info.get("_not_found"):
        flag("high", 25, "Mint account not found on Solana",
             "getAccountInfo returned no account at this address")
    else:
        if mint_info.get("mintAuthority"):
            flag("high", 25, "Mint authority NOT renounced",
                 f"mintAuthority = {mint_info['mintAuthority']} (supply can be inflated)")
        if mint_info.get("freezeAuthority"):
            flag("high", 20, "Freeze authority NOT renounced",
                 f"freezeAuthority = {mint_info['freezeAuthority']} (holder accounts can be frozen)")
        if mint_info.get("_type") not in ("mint", None):
            flag("medium", 10, "Address is not a plain SPL mint",
                 f"parsed type = {mint_info.get('_type')}")

    # --- Liquidity (GeckoTerminal pools) ---
    top = pools[0] if pools else None
    if not top:
        flag("high", 25, "No liquidity pool found", "GeckoTerminal returned no Solana pools for this token")
        top_liq = 0.0
    else:
        top_liq = _f(top.get("reserve_in_usd"))
        if top_liq < 10_000:
            flag("high", 25, "Top pool liquidity critically low", f"top pool reserve = ${top_liq:,.0f}")
        elif top_liq < 100_000:
            flag("medium", 15, "Top pool liquidity low", f"top pool reserve = ${top_liq:,.0f}")
        elif top_liq < 1_000_000:
            flag("low", 5, "Top pool liquidity moderate", f"top pool reserve = ${top_liq:,.0f}")
        created = top.get("pool_created_at")
        if created:
            try:
                dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                age_days = (datetime.now(timezone.utc) - dt).days
                if age_days < 7:
                    flag("high", 20, "Top pool is brand new", f"pool created {created} ({age_days}d ago)")
                elif age_days < 30:
                    flag("medium", 10, "Top pool is young", f"pool created {created} ({age_days}d ago)")
            except ValueError:
                pass
        vol24 = _f((top.get("volume_usd") or {}).get("h24"))
        if top_liq > 0:
            ratio = vol24 / top_liq
            if ratio > 5:
                flag("medium", 10, "Volume/liquidity ratio extreme",
                     f"24h volume ${vol24:,.0f} vs liquidity ${top_liq:,.0f} (ratio {ratio:.1f}x)")
            elif ratio < 0.01:
                flag("low", 5, "Very low trading activity vs liquidity",
                     f"24h volume ${vol24:,.0f} vs liquidity ${top_liq:,.0f}")

    # --- Market structure (CoinGecko) ---
    mcap = _f(token_info.get("market_cap_usd")) or _f((market or {}).get("market_cap"))
    if mcap and mcap < 1_000_000:
        flag("medium", 15, "Micro market cap", f"market cap = ${mcap:,.0f}")
    elif mcap and mcap < 10_000_000:
        flag("low", 8, "Small market cap", f"market cap = ${mcap:,.0f}")
    chg24 = None
    if top:
        chg24 = _f((top.get("price_change_percentage") or {}).get("h24"), None)
    if chg24 is None and market:
        chg24 = _f(market.get("price_change_percentage_24h"), None)
    if chg24 is not None:
        if abs(chg24) > 30:
            flag("medium", 10, "Extreme 24h price move", f"24h change = {chg24:.1f}%")
        elif abs(chg24) > 15:
            flag("low", 5, "Large 24h price move", f"24h change = {chg24:.1f}%")
    if not token_info.get("coingecko_coin_id"):
        flag("low", 5, "Not indexed as a CoinGecko coin",
             "GeckoTerminal token has no coingecko_coin_id (less external coverage)")

    score = max(0.0, min(100.0, score))
    verdict = "LOW RISK" if score >= 80 else "MEDIUM RISK" if score >= 55 else "HIGH RISK" if score >= 30 else "EXTREME RISK"
    return {"score": round(score, 1), "verdict": verdict, "flags": flags}
