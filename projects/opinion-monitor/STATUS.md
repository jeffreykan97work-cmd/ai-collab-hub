---
slug: opinion-monitor
status: design-done
owner: hermes
last_run: 2026-12-10
next: Phase-1 MVP collector（News RSS + 本地媒體網頁解析 + 日報模板）
evidence: 方案文件已交付並通過 verify（尺寸／存在性已核）；實體檔只在 Drive／本機，不入 repo
---

# STATUS — opinion-monitor

## 現況
方案 v1.0 已交付（12 章、18 表），技術可行性已實測（News RSS 可用；四間本地媒體 RSS/sitemap 不可用）。

## 已完成
- [x] 平台優先級（FB 專頁／本地群組 P0）
- [x] 八大議題詞表（T1–T8）＋ 情緒評分規則
- [x] 四級預警與 SLA
- [x] 報表模板（日／週／事件／打風）

## 未完成
- [ ] 收集器程式（30 分鐘一跑）
- [ ] 詞典 CSV 初版
- [ ] Telegram 告警接線
- [ ] 4 週基線數據

## 阻塞
- FB 群組抓取需法務書面同意
- 需確認是否持有本局 FB 專頁管理員權限
