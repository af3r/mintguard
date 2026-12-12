from mintguard.engine import score_token

def test_clean_token_scores_high():
    mint = {"mintAuthority": None, "freezeAuthority": None, "_type": "mint"}
    info = {"market_cap_usd": 500_000_000, "coingecko_coin_id": "x"}
    pools = [{"reserve_in_usd": "5000000", "pool_created_at": "2024-01-01T00:00:00Z",
              "volume_usd": {"h24": "500000"}, "price_change_percentage": {"h24": "1.0"}}]
    r = score_token(mint, info, pools, None)
    assert r["score"] >= 95 and not r["flags"]

def test_rug_flags_deduct():
    mint = {"mintAuthority": "ABC", "freezeAuthority": "DEF", "_type": "mint"}
    r = score_token(mint, {}, [], None)
    titles = " ".join(f["title"] for f in r["flags"])
    assert "Mint authority" in titles and "Freeze authority" in titles and "No liquidity" in titles
    assert r["score"] <= 30

def test_rpc_failure_is_not_reported_as_missing_mint():
    r = score_token(None, {"coingecko_coin_id": "x"}, [], None)
    titles = " ".join(f["title"] for f in r["flags"])
    assert "could not run" in titles and "not found" not in titles

def test_missing_mint_is_high_risk():
    r = score_token({"_not_found": True}, {"coingecko_coin_id": "x"}, [], None)
    assert any(f["title"] == "Mint account not found on Solana" for f in r["flags"])

def test_app_helpers():
    from mintguard.app import fmt_usd, is_valid_mint, short_addr
    assert is_valid_mint("So11111111111111111111111111111111111111112")
    assert not is_valid_mint("not a mint!!")
    assert not is_valid_mint("")
    assert fmt_usd(1500000) == "$1.50M"
    assert fmt_usd(None) == "n/a"
    assert short_addr("So11111111111111111111111111111111111111112") == "So1111…1112"
