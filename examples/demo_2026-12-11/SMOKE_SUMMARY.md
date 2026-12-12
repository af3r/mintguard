# MintGuard 演示版冒烟记录 — 2026-12-11（北京时间上午）

## 做了什么
- Streamlit 界面接上现有引擎（src/mintguard/app.py）：单币尽调
  （预设 SOL/BONK/USDC + 粘贴任意 mint）→ 三路调查进度 → 报告卡
  （安全分/裁决徽章/市场/流动性/链上权限/逐条红旗证据/下载 Markdown）。
- 趋势扫描模式（界面第二页签 + CLI `--trending N`）：CoinGecko 链上
  热门 Solana 池批量尽调简报。
- 修引擎误报：RPC 调用失败不再报成"mint 不存在"（三态区分 + 测试）。
- 修 CoinGecko 客户端：本地钥匙实为 Pro 档，旧代码用 Demo 请求头打
  公开域名被拒（error 10010）、靠过期缓存撑着；现自动选公开/Pro 域名，
  失败再降级无钥匙公开端点。钥匙仍只在 .secrets/（mode 600），
  全目录扫过无泄漏，截图/报告均不含钥匙。

## 验证结果
- 测试：5 passed（原 2 + 新增 3：RPC 失败/缺失 mint 区分、界面工具函数）。
- CLI 真实冒烟（live 数据）：
  - Wrapped SOL：100.0/100 LOW RISK，0 红旗（report_wrapped_sol.md）
  - 当天新盘 PATRICK（池龄 0 天、流动性约 $1,921）：40.0/100 HIGH RISK，
    4 红旗（report_fresh_launch_patrick.md）
  - USDC：mint/freeze 权限未放弃两条 HIGH（受监管发行方，报告中如实呈现）
  - 趋势扫描 5 个：47/50/40 HIGH RISK、100/82 LOW RISK（trending_scan.md）
- 界面：Streamlit AppTest 真点击预设+Investigate+趋势扫描均无异常
  （ui_smoke_log.txt）；本地服务健康检查 200；无头 Chromium 真点击后
  截报告卡（ui_report_sol.png）。

## 启动方式
```bash
cd ~/workspace/superteam/longtail
.venv/bin/streamlit run src/mintguard/app.py
```

## 还差什么
公开 GitHub 仓库、演示视频（12-12 录）、正式提交（12-15）——本次按
指示均未做。投稿文案草稿：~/workspace/superteam/longtail_submission_draft.md
