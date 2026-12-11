# RULES — ai-collab-hub（本骨架本身）

## 改動規矩
- 改 `PRINCIPLES.md` 屬重大變更：要在 HANDOFF 寫 `status:done` 並列明「為何改」。
- `scripts/` 改動後必須實測一次 bootstrap + finish 全流程（可用 `--no-drive --no-push` 試跑）。
- 儀表板只由 `build_dashboard.py` 生成，唔准手改 `dashboard/index.html`。

## DoD
- `python scripts/bootstrap.py --project ai-collab-hub` 無錯
- `python scripts/build_dashboard.py` 成功寫出 index.html + data.json
