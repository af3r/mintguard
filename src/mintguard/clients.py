"""Data clients: CoinGecko (market), GeckoTerminal (pools), Solana RPC (on-chain).

All read-only. Uses httpx when available, falls back to urllib so the CLI
runs on a bare Python 3.11+ install. Responses are cached as JSON on disk
to survive free-tier rate limits and make demos reproducible.
"""
from __future__ import annotations
import json, os, time, hashlib, ssl
from pathlib import Path

try:
    import httpx  # type: ignore
except ImportError:  # pragma: no cover
    httpx = None
import urllib.request, urllib.error

CACHE_DIR = Path(__file__).resolve().parents[2] / "cache"
CACHE_TTL = 300  # seconds

def _cache_path(key: str) -> Path:
    return CACHE_DIR / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".json")

def _get_json(url: str, headers: dict | None = None, cache_ttl: int = CACHE_TTL):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cp = _cache_path(url)
    if cache_ttl and cp.exists() and time.time() - cp.stat().st_mtime < cache_ttl:
        return json.loads(cp.read_text()), "cache"
    headers = headers or {}
    headers.setdefault("User-Agent", "MintGuard/0.1")
    headers.setdefault("Accept", "application/json")
    last_err = None
    for attempt in range(3):
        try:
            if httpx is not None:
                with _httpx_client() as c:
                    r = c.get(url, headers=headers)
                    if r.status_code == 429:
                        time.sleep(2 * (attempt + 1)); continue
                    r.raise_for_status()
                    data = r.json()
            else:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=25) as resp:
                    data = json.loads(resp.read().decode())
            cp.write_text(json.dumps(data))
            return data, "live"
        except Exception as e:  # noqa: BLE001
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    if cp.exists():  # stale cache beats a hard failure
        return json.loads(cp.read_text()), "stale-cache"
    raise RuntimeError(f"GET failed: {url}: {last_err}")

def _post_json(url: str, payload: dict):
    body = json.dumps(payload).encode()
    headers = {"Content-Type": "application/json", "User-Agent": "MintGuard/0.1"}
    last_err = None
    for attempt in range(3):
        try:
            if httpx is not None:
                with _httpx_client() as c:
                    r = c.post(url, json=payload, headers=headers)
                    r.raise_for_status()
                    return r.json()
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode())
        except Exception as e:  # noqa: BLE001
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"RPC failed: {url}: {last_err}")


def _httpx_client():
    """httpx client that avoids httpx's no_proxy IPv6 parsing bug:
    pass the proxy URL explicitly instead of trusting env wholesale."""
    proxy = os.getenv("https_proxy") or os.getenv("HTTPS_PROXY") or None
    # System CA store (not certifi): some egress proxies present a locally
    # installed CA that only the OS store knows about.
    ctx = ssl.create_default_context()
    try:
        return httpx.Client(timeout=25, trust_env=False, proxy=proxy, verify=ctx)
    except Exception:
        return httpx.Client(timeout=25, trust_env=False, verify=ctx)

class CoinGeckoClient:
    BASE = "https://api.coingecko.com/api/v3"
    PRO_BASE = "https://pro-api.coingecko.com/api/v3"
    def __init__(self, api_key: str | None = None, plan: str | None = None):
        self.api_key = api_key or os.getenv("COINGECKO_API_KEY") or None
        self.plan = (plan or os.getenv("COINGECKO_API_PLAN") or "demo").lower()
    def _attempts(self):
        """(base, headers) in order. Pro keys are rejected by the public
        host (error 10010) and Demo keys by the Pro host, so on failure we
        fall through to the other host, then to the free no-key endpoint:
        a mislabelled plan must never take the market surface down."""
        if not self.api_key:
            return [(self.BASE, {})]
        demo = (self.BASE, {"x-cg-demo-api-key": self.api_key})
        pro = (self.PRO_BASE, {"x-cg-pro-api-key": self.api_key})
        ordered = [pro, demo] if self.plan == "pro" else [demo, pro]
        return ordered + [(self.BASE, {})]
    def _get(self, path: str):
        last = None
        for base, headers in self._attempts():
            try:
                return _get_json(base + path, headers=headers)
            except Exception as e:  # noqa: BLE001
                last = e
        raise RuntimeError(str(last))
    def token_by_contract(self, mint: str):
        """Market data for a Solana token by contract/mint address."""
        try:
            return self._get(f"/coins/solana/contract/{mint}")
        except Exception:
            return None, "unavailable"
    def markets(self, coin_id: str):
        try:
            data, src = self._get(
                f"/coins/markets?vs_currency=usd&ids={coin_id}"
                "&price_change_percentage=24h,7d")
            return (data[0] if data else None), src
        except Exception:
            return None, "unavailable"

class GeckoTerminalClient:
    BASE = "https://api.geckoterminal.com/api/v2"
    def token_info(self, mint: str):
        url = f"{self.BASE}/networks/solana/tokens/{mint}"
        try:
            data, src = _get_json(url)
            return (data or {}).get("data", {}).get("attributes", {}), src
        except Exception:
            return {}, "unavailable"
    def top_pools(self, mint: str, limit: int = 5):
        url = f"{self.BASE}/networks/solana/tokens/{mint}/pools?page=1"
        try:
            data, src = _get_json(url)
            pools = [(p.get("attributes", {}) or {}) for p in (data or {}).get("data", [])]
            # Rank by 24h volume: the most-traded pool is the economically
            # relevant one (API order can surface exotic pairs with bad data).
            def _vol(a):
                try: return float((a.get("volume_usd") or {}).get("h24") or 0)
                except (TypeError, ValueError): return 0.0
            pools.sort(key=_vol, reverse=True)
            return pools[:limit], src
        except Exception:
            return [], "unavailable"

    def trending_pools(self, limit: int = 10):
        """Trending Solana pools (CoinGecko on-chain surface).

        Returns (rows, source); each row carries the base token mint parsed
        from the relationship id ("solana_<mint>") plus pool attributes.
        """
        url = f"{self.BASE}/networks/solana/trending_pools?page=1"
        try:
            data, src = _get_json(url)
        except Exception:
            return [], "unavailable"
        rows = []
        for item in (data or {}).get("data", []):
            attrs = item.get("attributes", {}) or {}
            rel = ((item.get("relationships") or {}).get("base_token") or {}).get("data") or {}
            rel_id = rel.get("id") or ""
            mint = rel_id.split("_", 1)[1] if rel_id.startswith("solana_") else None
            if not mint:
                continue
            rows.append({"mint": mint, "pool_name": attrs.get("name"),
                         "reserve_in_usd": attrs.get("reserve_in_usd"),
                         "pool_created_at": attrs.get("pool_created_at"),
                         "volume_usd": attrs.get("volume_usd")})
            if len(rows) >= limit:
                break
        return rows, src

class SolanaRPCClient:
    def __init__(self, url: str | None = None):
        self.url = url or os.getenv("SOLANA_RPC_URL") or "https://api.mainnet-beta.solana.com"
    def mint_info(self, mint: str):
        """Tri-state result:
        - dict with authorities  -> RPC ok, mint account exists
        - {"_not_found": True}   -> RPC ok, but no account at this address
        - None                   -> RPC call itself failed (network/rate-limit);
                                    the caller must NOT treat this as 'mint missing'.
        """
        payload = {"jsonrpc": "2.0", "id": 1, "method": "getAccountInfo",
                   "params": [mint, {"encoding": "jsonParsed"}]}
        try:
            data = _post_json(self.url, payload)
        except Exception:
            return None
        val = ((data or {}).get("result") or {}).get("value")
        if not val:
            return {"_not_found": True}
        parsed = ((val.get("data") or {}).get("parsed") or {})
        info = parsed.get("info", {}) or {}
        info["_owner_program"] = val.get("owner")
        info["_type"] = parsed.get("type")
        return info
