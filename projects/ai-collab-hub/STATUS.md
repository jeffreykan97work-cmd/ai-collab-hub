---
slug: ai-collab-hub
status: active
owner: hermes
last_run: 2026-12-11
next: Cloudflare token 到手後切 Pages；Drive scope 重新授權後回填產出
evidence: python scripts/bootstrap.py 可輸出 context brief；dashboard/index.html 已生成
---

# STATUS — ai-collab-hub

## 現況
骨架已建成並可運作：bootstrap（開工）／finish（收工）／build_dashboard（門面）三支腳本 + GitHub 記憶 + Drive 產出接口 + 儀表板。

## 已完成
- [x] PRINCIPLES／HANDOFF／ROSTER／projects／deliverables 結構
- [x] `scripts/bootstrap.py`（context brief，可按專案篩選）
- [x] `scripts/finish.py`（hash、Drive、交接本、STATUS、索引、儀表板、git）
- [x] `scripts/build_dashboard.py`（單檔 HTML + data.json）

## 未完成
- [ ] Cloudflare Pages 部署（等 API token）
- [ ] Google Drive 上傳（現有 token 只有 calendar/tasks scope，需重新授權）
- [ ] 接 Antigravity：workspace 放 `AGENTS.md` 指向本 repo raw URL
- [ ] GitHub Action 驗交接本格式

## 決策紀錄
- 2026-12-11：repo 保持 public（外部 AI 免登入讀 raw），因此零 secrets；敏感產出只落 Drive。
