# ai-collab-hub — 多機多 AI 共作骨架

**GitHub 係記憶 · Google Drive 係倉庫 · Cloudflare 係門面。**

呢個 repo 係多部機、多個 AI（Claude／Gemini／Grok／Antigravity／Hermes／本地模型）接力做同一批工作的共同協定。

## 任何人／任何 AI 開工三步

```bash
# 1) 取 context（讀原則摘要 + 交接本最新 N 條 + 專案規則）
python scripts/bootstrap.py --project <slug> --agent <你的代號>

# 2) 做嘢（第一行輸出 START 宣告）

# 3) 收工：自動寫交接本、更新 STATUS、上傳 Drive、重建儀表板、commit & push
python scripts/finish.py --agent <代號> --project <slug> --status done \
  --did "做咗咩" --artifact <檔案路徑> --evidence "<證據一句>" --next "下一步"
```

## 檔案地圖

| 路徑 | 作用 |
|---|---|
| `PRINCIPLES.md` | 共作原則（必讀） |
| `HANDOFF.md` | 交接本（最新在上，append-only） |
| `ROSTER.md` | 機器／AI 名冊與派工次序 |
| `projects/INDEX.md` | 專案索引 |
| `projects/<slug>/RULES.md` | 該專案作業原則 |
| `projects/<slug>/STATUS.md` | 該專案現況（frontmatter 機讀） |
| `deliverables/INDEX.md` | 產出索引（Drive id + sha256） |
| `dashboard/index.html` | 自動生成的對外儀表板 |
| `scripts/` | bootstrap / finish / build_dashboard / deploy |

## 給外部 AI 的一句話版

> 開工前先讀 `PRINCIPLES.md`、`HANDOFF.md`（最新 20 條）、`projects/<slug>/RULES.md` 同 `STATUS.md`，第一行回 `START <代號> | project:<slug> | 讀完:principle+handoff+rules | 打算:<一句>`；做完用第 5 節格式寫交接條目並附證據。讀唔到文件就停手。

raw URL 範本：
`https://raw.githubusercontent.com/jeffreykan97work-cmd/ai-collab-hub/main/PRINCIPLES.md`

## 部署

- 儀表板：GitHub Pages（`/dashboard/`）；有 Cloudflare API token 時跑 `bash scripts/deploy.sh` 改用 Cloudflare Pages
- 大檔：不上 repo，全部上 Google Drive `/AI-COLLAB/<project>/`

## 安全

repo 公開：**零 secrets、零個人資料、零未公開內部數據**。敏感成品只放 Drive，repo 只記檔名與 Drive id。
