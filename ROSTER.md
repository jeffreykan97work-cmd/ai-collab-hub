# 機器與 AI 名冊 ROSTER

| 代號 | 類型 | 能力 | 接入方式 | 讀取方式 | 備註 |
|---|---|---|---|---|---|
| `hermes` | manager | 本機檔案、terminal、CDP、cron、Drive、GitHub | Hermes Agent（本機） | 直接讀本地 clone | 派工、整合、驗證、部署 |
| `claude` | executor | 長文起草、方案、code review | `web-agents/dispatch.sh --site claude`（CDP 9444） | 貼 raw URL 或貼全文 | 長答最穩；曾遇 composer/duplicate 問題，用 `--force` |
| `gemini` | executor | 研究、長 context、圖片理解 | `dispatch.sh --site gemini` | 貼 raw URL | 有時自動摘要過度，要追問 |
| `grok` | executor | 即時資訊、X 內容、腦震盪 | `dispatch.sh --site grok` | 貼 raw URL | quota 較寬鬆 |
| `antigravity` | executor | 本機 agent（可跑工具、剪片、寫檔） | Telegram bot `@Antigravity_jk_bot` → CDP 9333 | workspace 內放 `AGENTS.md` 指向本 repo | 需 Google 帳號驗證；UI 改版易斷 |
| `deepseek-flash`／`-pro` | executor | API 呼叫、批次分類、翻譯 | Hermes model provider | 直接讀本地檔 | 成本低，適合詞典／分類 |
| `ollama-local` | local | 離線 OCR／批次 | Ollama 11434 | 直接讀本地檔 | 唔做最終決策 |

## 派工優先次序

1. 外部免費站（claude → gemini → grok）—— 重活、寫作、研究
2. Hermes subagent —— 並行拆件
3. 本機腳本／本地模型 —— 批次、計算
4. Hermes 自己 —— 本機操作、核實、整合、交付、私隱

## 接入檢查清單（新 AI 加入時）

- [ ] 能讀到 `PRINCIPLES.md` 的 raw URL（未登入亦可）
- [ ] 讀完會輸出 `START <代號> | project:<slug> | ...` 宣告
- [ ] 交回時附證據（path / hash / URL）
- [ ] 已登記在本表，並在 `projects/INDEX.md` 標明負責專案
