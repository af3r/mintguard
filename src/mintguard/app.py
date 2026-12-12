"""MintGuard Streamlit UI — demo-ready report card + trending scan.

Run:  streamlit run src/mintguard/app.py
Paste a Solana mint address -> three-surface investigation (CoinGecko market,
CoinGecko on-chain/GeckoTerminal liquidity, Solana RPC authorities) ->
0-100 safety score with evidence for every red flag.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _load_local_env() -> None:
    """Load .env (judges) or a local mode-600 key file (dev) if present.

    The key value is only placed in the process environment for the API
    client; it is never rendered in the UI.
    """
    root = Path(__file__).resolve().parents[2]
    env_file = root / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    if not os.getenv("COINGECKO_API_KEY"):
        secret = root / ".secrets" / "coingecko_api_key.txt"
        if secret.exists():
            os.environ["COINGECKO_API_KEY"] = secret.read_text().strip()
    if not os.getenv("COINGECKO_API_PLAN"):
        plan_file = root / ".secrets" / "coingecko_plan.txt"
        if plan_file.exists():
            os.environ["COINGECKO_API_PLAN"] = plan_file.read_text().strip()


_load_local_env()

MINT_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")

PRESETS = {
    "Wrapped SOL (mainstream)": "So11111111111111111111111111111111111111112",
    "BONK (meme, established)": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
    "USDC (regulated issuer)": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
}

VERDICT_COLORS = {
    "LOW RISK": "#1a9850",
    "MEDIUM RISK": "#d9a400",
    "HIGH RISK": "#e8590c",
    "EXTREME RISK": "#c92a2a",
}
SEVERITY_COLORS = {"high": "#c92a2a", "medium": "#e8590c", "low": "#d9a400"}


def is_valid_mint(text: str) -> bool:
    return bool(MINT_RE.match((text or "").strip()))


def fmt_usd(v) -> str:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return "n/a"
    if x == 0:
        return "$0"
    if abs(x) < 0.01:
        return f"${x:.8g}"
    if abs(x) >= 1_000_000_000:
        return f"${x / 1e9:,.2f}B"
    if abs(x) >= 1_000_000:
        return f"${x / 1e6:,.2f}M"
    if abs(x) >= 1_000:
        return f"${x / 1e3:,.1f}K"
    return f"${x:,.2f}"


def short_addr(addr: str | None) -> str:
    if not addr:
        return "—"
    return f"{addr[:6]}…{addr[-4:]}" if len(addr) > 12 else addr


def _render_report(st, detail: dict) -> None:
    result = detail["result"]
    token = detail["token_info"]
    mint_info = detail["mint_info"]
    pools = detail["pools"]
    name = token.get("name") or "Unknown token"
    symbol = token.get("symbol") or "?"
    color = VERDICT_COLORS.get(result["verdict"], "#666")

    st.markdown(f"## {name} ({symbol})")
    st.caption(f"Solana mint: `{detail['mint']}`")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Safety score", f"{result['score']} / 100")
    c2.markdown(
        f"<div style='padding-top:0.6rem'><span style='background:{color};color:white;"
        f"padding:0.35rem 0.8rem;border-radius:0.5rem;font-weight:700'>"
        f"{result['verdict']}</span></div>",
        unsafe_allow_html=True,
    )
    c3.metric("Red flags", len(result["flags"]))
    c4.metric("Price", fmt_usd(token.get("price_usd")))
    st.progress(min(1.0, max(0.0, result["score"] / 100.0)))

    st.markdown("### 1 · Market (CoinGecko API)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Market cap", fmt_usd(token.get("market_cap_usd")))
    m2.metric("FDV", fmt_usd(token.get("fdv_usd")))
    m3.metric("24h volume", fmt_usd((token.get("volume_usd") or {}).get("h24")))
    market = detail.get("market") or {}
    chg = market.get("price_change_percentage_24h")
    m4.metric("24h change", f"{chg:+.1f}%" if isinstance(chg, (int, float)) else "n/a")
    if token.get("coingecko_coin_id"):
        st.caption(f"CoinGecko coin id: `{token['coingecko_coin_id']}` "
                   f"(market data: {detail['sources'].get('market', '-')})")
    else:
        st.caption("Not indexed as a CoinGecko coin — market surface relies on "
                   "CoinGecko on-chain (GeckoTerminal) data.")

    st.markdown("### 2 · Liquidity (CoinGecko on-chain · GeckoTerminal)")
    if pools:
        top = pools[0]
        l1, l2, l3, l4 = st.columns(4)
        l1.metric("Top pool reserve", fmt_usd(top.get("reserve_in_usd")))
        l2.metric("Top pool 24h volume",
                  fmt_usd((top.get("volume_usd") or {}).get("h24")))
        l3.metric("Pools found", len(pools))
        l4.metric("Pool created", (top.get("pool_created_at") or "n/a")[:10])
        st.caption(f"Top pool: {top.get('name')} · `{short_addr(top.get('address'))}` "
                   f"(pool data: {detail['sources'].get('pool', '-')})")
        if len(pools) > 1:
            st.dataframe(
                [{"Pool": p.get("name"), "Reserve": fmt_usd(p.get("reserve_in_usd")),
                  "24h volume": fmt_usd((p.get("volume_usd") or {}).get("h24")),
                  "Created": (p.get("pool_created_at") or "")[:10]}
                 for p in pools],
                use_container_width=True, hide_index=True)
    else:
        st.warning("No Solana liquidity pools found for this token.")

    st.markdown("### 3 · On-chain authorities (Solana RPC, read-only)")
    if mint_info and not mint_info.get("_not_found"):
        a1, a2, a3 = st.columns(3)
        mint_auth = mint_info.get("mintAuthority")
        freeze_auth = mint_info.get("freezeAuthority")
        a1.metric("Mint authority", "RENOUNCED" if not mint_auth else "ACTIVE")
        a2.metric("Freeze authority", "RENOUNCED" if not freeze_auth else "ACTIVE")
        a3.metric("Decimals", mint_info.get("decimals", "n/a"))
        if mint_auth:
            st.caption(f"mintAuthority = `{mint_auth}` — supply can still be inflated.")
        if freeze_auth:
            st.caption(f"freezeAuthority = `{freeze_auth}` — holder accounts can be frozen.")
    elif mint_info and mint_info.get("_not_found"):
        st.error("No mint account exists at this address on Solana mainnet.")
    else:
        st.warning("Solana RPC check could not run (network/rate limit) — "
                   "authority flags are unverified for this run.")

    st.markdown(f"### Red flags ({len(result['flags'])}) — every flag cites its evidence")
    if result["flags"]:
        for f in result["flags"]:
            fc = SEVERITY_COLORS.get(f["severity"], "#666")
            st.markdown(
                f"<span style='color:{fc};font-weight:700'>"
                f"[{f['severity'].upper()} −{f['points']} pts]</span> "
                f"**{f['title']}** — {f['evidence']}",
                unsafe_allow_html=True)
    else:
        st.success("No red flags detected by the current rule set.")

    st.download_button("Download Markdown report", detail["markdown"],
                       file_name=f"mintguard_{symbol}.md", mime="text/markdown")
    with st.expander("Full Markdown report"):
        st.markdown(detail["markdown"])


def main() -> None:
    try:
        import streamlit as st
    except ImportError:
        print("streamlit not installed; run: pip install -r requirements.txt")
        return
    from mintguard.cli import investigate_detail, scan_trending

    st.set_page_config(page_title="MintGuard — Solana Token Due Diligence",
                       page_icon="🛡️", layout="wide")
    st.title("🛡️ MintGuard — Solana Token Due-Diligence Agent")
    st.write("Paste any Solana token address. MintGuard investigates **market data** "
             "(CoinGecko API), **liquidity pools** (CoinGecko on-chain / GeckoTerminal) "
             "and **on-chain authorities** (Solana RPC, read-only), then returns a "
             "**0–100 safety score** with evidence for every red flag.")
    st.caption("Read-only by design: no wallet signing, no transactions, no real funds. "
               "A research aid, not financial advice.")

    with st.sidebar:
        st.header("How it works")
        st.markdown(
            "1. **Market** — price, market cap, FDV, volume, 24h move (CoinGecko)\n"
            "2. **Liquidity** — top-pool reserve, pool age, volume/liquidity "
            "(CoinGecko on-chain)\n"
            "3. **Authorities** — mint/freeze authority, supply (Solana RPC)\n"
            "4. **Verdict** — deterministic risk engine, 100 minus evidence-backed "
            "deductions")
        st.caption("Works with free endpoints and no API key; an optional CoinGecko "
                   "Demo key in `.env` raises rate limits. Responses are cached "
                   "locally (300s) so demos stay reproducible.")

    tab_single, tab_trending = st.tabs(["🔍 Single-token due diligence",
                                        "🔥 Trending scan (Solana)"])

    with tab_single:
        preset_cols = st.columns(len(PRESETS))
        for col, (label, addr) in zip(preset_cols, PRESETS.items()):
            if col.button(label, use_container_width=True):
                st.session_state["mint_input"] = addr
        mint = st.text_input("Solana token mint address", key="mint_input",
                             placeholder="e.g. So11111111111111111111111111111111111111112")
        if st.button("Investigate", type="primary"):
            mint = (mint or "").strip()
            if not is_valid_mint(mint):
                st.error("That does not look like a Solana mint address "
                         "(base58, 32–44 characters).")
            else:
                stages = {
                    "market": "1/3 Market surface — CoinGecko API + on-chain token data…",
                    "liquidity": "2/3 Liquidity surface — GeckoTerminal pools…",
                    "onchain": "3/3 On-chain surface — Solana RPC authorities…",
                    "scoring": "Scoring — risk engine verdict…",
                }
                with st.status("Investigating…", expanded=True) as status:
                    def _progress(stage):
                        st.write(stages.get(stage, stage))
                    try:
                        detail = investigate_detail(mint, progress=_progress)
                        st.session_state["detail"] = detail
                        status.update(label="Investigation complete", state="complete")
                    except Exception as e:  # noqa: BLE001
                        status.update(label="Investigation failed", state="error")
                        st.error(f"Investigation failed: {e}")
        if st.session_state.get("detail"):
            _render_report(st, st.session_state["detail"])

    with tab_trending:
        st.write("MintGuard proactively scans the **trending Solana pools** on "
                 "CoinGecko's on-chain surface (GeckoTerminal) and runs the full "
                 "due-diligence pipeline on each base token — a batch briefing, "
                 "not just a lookup box.")
        limit = st.slider("Tokens to scan", 3, 10, 6)
        if st.button("Scan trending Solana tokens", type="primary"):
            with st.status("Scanning trending pools…", expanded=True) as status:
                def _scan_progress(done, total, name):
                    st.write(f"{done}/{total} — {name}")
                try:
                    rows = scan_trending(limit=limit, progress=_scan_progress)
                    st.session_state["trending_rows"] = rows
                    status.update(label="Scan complete", state="complete")
                except Exception as e:  # noqa: BLE001
                    status.update(label="Scan failed", state="error")
                    st.error(f"Trending scan failed: {e}")
        rows = st.session_state.get("trending_rows")
        if rows:
            st.dataframe(
                [{"Token": f"{r['name']} ({r['symbol']})",
                  "Mint": short_addr(r["mint"]),
                  "Safety score": r["score"],
                  "Verdict": r["verdict"],
                  "Top pool reserve": fmt_usd(r["top_reserve_usd"]),
                  "Red flags": r["flag_count"],
                  "Top flag": r["top_flag"] or "—"} for r in rows],
                use_container_width=True, hide_index=True)
            st.bar_chart({f"{r['symbol']}": r["score"] for r in rows})
            st.caption("Trending ≠ safe: fresh, thinly-liquid pools dominate trending "
                       "lists, which is exactly what the score is meant to surface. "
                       "Paste any mint above for the full evidence report.")


if __name__ == "__main__":
    main()
