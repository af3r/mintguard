# MintGuard 数据源实测记录

实测时间：2026-12-09 08:47–08:53（北京时间），从 Muse VM 直连（经本机出口代理）。全部只读、无钥匙、无签名。**未写入任何真实 API 钥匙。**

## 1. CoinGecko 免费 API（无钥匙）— ✅ 连通

| 端点 | 结果 | 返回关键字段 |
|---|---|---|
| `GET /api/v3/ping` | 200 | `gecko_says` |
| `GET /api/v3/simple/price?ids=solana&vs_currencies=usd&include_market_cap=true&include_24hr_vol=true&include_24hr_change=true` | 200 | `usd, usd_market_cap, usd_24h_vol, usd_24h_change`（实测 SOL ≈ $60.07） |
| `GET /api/v3/coins/markets?vs_currency=usd&ids=solana,jupiter-exchange-solana,bonk&price_change_percentage=24h,7d` | 200 | `current_price, market_cap, fully_diluted_valuation, total_volume, price_change_percentage_24h/7d_in_currency` 等完整行情字段 |

- 限流：响应头未返回 rate-limit 字段；本次低频调用未触发 429。免费层官方额度较低，引擎已内置磁盘缓存（TTL 300s）+ 429 退避重试 + 旧缓存降级。
- 结论：无钥匙端点足够开发与冒烟；Demo 钥匙可选（`.env` 里 `COINGECKO_API_KEY` 留空即走无钥匙）。注意：按合约地址查币的 `/coins/solana/contract/<mint>` 端点在引擎中只作可选路径，当前主路径用 GeckoTerminal 的 `coingecko_coin_id` 再查 `coins/markets`，实测稳定。

## 2. GeckoTerminal 公开端点（CoinGecko 链上数据，无钥匙）— ✅ 连通

| 端点 | 结果 | 返回关键字段 |
|---|---|---|
| `GET /api/v2/networks/solana/tokens/<mint>` | 200（wSOL、BONK 均成功） | `name, symbol, decimals, price_usd, fdv_usd, market_cap_usd, volume_usd.h24, coingecko_coin_id, top_pools` |
| `GET /api/v2/networks/solana/tokens/<mint>/pools` | 200（BONK） | 每池：`address, name, pool_created_at, reserve_in_usd, volume_usd.{m5..h24}, transactions.{buys,sells,buyers,sellers}, price_change_percentage.h24` |

- ⚠️ 数据质量坑（已在代码里处理）：① 代币级 `total_reserve_in_usd` 字段会出现天文数字坏值，**不可用**，引擎只用池子级 `reserve_in_usd`；② 池子默认排序会把冷门交易对（如 MONERO/SOL，reserve 坏值 $1.9B）排第一，引擎已改为**按 24h 成交量重排**取主池；③ 部分池 `pool_created_at` 显示为 2026-05-01 等整齐时间，疑为数据源回填值，池龄规则只作参考信号。
- 限流：未触发；同样走缓存层。

## 3. Solana 公开 RPC（api.mainnet-beta.solana.com，只读）— ✅ 连通

| 方法 | 结果 | 说明 |
|---|---|---|
| `getAccountInfo(mint, jsonParsed)` | 200（wSOL / BONK / USDC 三个 mint 均成功） | `parsed.info` 直接给出 `mintAuthority, freezeAuthority, decimals, supply, isInitialized`，正是风险引擎需要的权限字段 |
| `getTokenSupply(mint)` | 200（BONK、USDC）；wSOL 一次出现连接被远端关闭 | 公共 RPC 偶发断连，客户端已加 3 次重试；供应量也可从 `getAccountInfo` 的 `supply` 兜底 |

实测权限对照（引擎红旗验证样本）：
- Wrapped SOL `So111…1112`：mintAuthority = null、freezeAuthority = null（已放弃）
- BONK `DezX…B263`：两者均为 null（已放弃）
- USDC `EPjF…Dt1v`：两者均非空（发行方保留增发/冻结权——受监管稳定币属预期行为，但引擎会机械扣分，报告解读时需注明语境）

## 本机环境踩坑（已修复，写给评委复现参考）

- 本 VM 的出口代理会做 TLS 拦截（自签 CA 在链中）：httpx 默认用 certifi 证书包会报 `CERTIFICATE_VERIFY_FAILED`，改用系统 CA（`ssl.create_default_context()`）后正常；普通网络环境无此问题。
- httpx 解析本机 `no_proxy` 中的 `[::1]` 条目会崩溃（httpx 已知问题）：改为显式传 proxy + `trust_env=False` 解决。
- 上述两处兼容处理都在 `src/mintguard/clients.py` 的 `_httpx_client()` 里，无代理环境自动直连。
