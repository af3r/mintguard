"""CLI: mintguard <solana-mint-address> [--out report.md]
        mintguard --trending [N] [--out briefing.md]
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mintguard.clients import CoinGeckoClient, GeckoTerminalClient, SolanaRPCClient
from mintguard.engine import score_token
from mintguard.report import render_markdown


def investigate_detail(mint: str, progress=None) -> dict:
    """Full three-surface investigation; returns every surface + verdict.

    progress(stage) is called before each surface ("market", "liquidity",
    "onchain", "scoring") so the UI can show the agent working step by step.
    """
    def _stage(name):
        if progress:
            progress(name)

    gt = GeckoTerminalClient()
    _stage("market")
    token_info, pool_src = gt.token_info(mint)
    cg = CoinGeckoClient()
    market, mkt_src = (None, "unavailable")
    coin_id = token_info.get("coingecko_coin_id")
    if coin_id:
        market, mkt_src = cg.markets(coin_id)
    _stage("liquidity")
    pools, _ = gt.top_pools(mint)
    _stage("onchain")
    mint_info = SolanaRPCClient().mint_info(mint)
    _stage("scoring")
    result = score_token(mint_info, token_info, pools, market)
    sources = {"market": mkt_src, "pool": pool_src}
    md = render_markdown(mint, token_info, mint_info, pools, result, sources)
    return {"mint": mint, "token_info": token_info, "pools": pools,
            "market": market, "mint_info": mint_info, "result": result,
            "sources": sources, "markdown": md}


def investigate(mint: str):
    detail = investigate_detail(mint)
    return detail["result"], detail["markdown"]


def scan_trending(limit: int = 6, progress=None) -> list[dict]:
    """Batch briefing: full due diligence on trending Solana pool tokens."""
    rows, _src = GeckoTerminalClient().trending_pools(limit=limit)
    out = []
    for i, row in enumerate(rows, 1):
        detail = investigate_detail(row["mint"])
        token, result, pools = detail["token_info"], detail["result"], detail["pools"]
        if progress:
            progress(i, len(rows), token.get("name") or row.get("pool_name") or row["mint"])
        top_flag = result["flags"][0]["title"] if result["flags"] else None
        out.append({
            "mint": row["mint"],
            "name": token.get("name") or "Unknown token",
            "symbol": token.get("symbol") or "?",
            "score": result["score"], "verdict": result["verdict"],
            "flag_count": len(result["flags"]), "top_flag": top_flag,
            "flags": result["flags"],
            "top_reserve_usd": pools[0].get("reserve_in_usd") if pools else None,
            "pool_name": row.get("pool_name"),
            "markdown": detail["markdown"],
        })
    return out


def render_trending_markdown(rows: list[dict]) -> str:
    lines = ["# MintGuard Trending Scan — Solana (CoinGecko on-chain)", "",
             "| Token | Score | Verdict | Top pool reserve | Flags | Top flag |",
             "|---|---:|---|---:|---:|---|"]
    for r in rows:
        reserve = r["top_reserve_usd"]
        reserve_s = f"${float(reserve):,.0f}" if reserve else "n/a"
        lines.append(f"| {r['name']} ({r['symbol']}) | {r['score']} | {r['verdict']} "
                     f"| {reserve_s} | {r['flag_count']} | {r['top_flag'] or '—'} |")
    lines += ["", "_Trending is not safe: fresh, thinly-liquid pools dominate "
              "trending lists. Research aid, not financial advice._", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="mintguard",
                                 description="Solana token due-diligence agent")
    ap.add_argument("mint", nargs="?", help="Solana token mint address")
    ap.add_argument("--trending", nargs="?", const=6, type=int, metavar="N",
                    help="Scan N trending Solana tokens instead (default 6)")
    ap.add_argument("--out", help="Write Markdown report to this path")
    args = ap.parse_args(argv)
    if args.trending:
        md = render_trending_markdown(scan_trending(limit=args.trending))
    elif args.mint:
        _result, md = investigate(args.mint)
    else:
        ap.error("give a mint address or --trending")
    print(md)
    if args.out:
        Path(args.out).write_text(md)
        print(f"\n[written] {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
