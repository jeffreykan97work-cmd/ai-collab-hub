# RULES — opinion-monitor（DSMG 網上輿情監測）

## 目的
持續監測網上平台對澳門地球物理氣象局（DSMG）及天氣議題的輿論，產出日報／週報／事件專報／打風快報。

## 邊界
- 只讀公開資料；不假冒身份、不誘導、不進入私人群組。
- 涉及市民個人資料：作者一律 hash，報表不顯示私人全名；快照 90 天自動刪。
- 本 repo 公開 → 真實內部數據、聯絡人、未公開預報一律唔准入 repo。

## 做法（已定案）
- 收集：Google News RSS（可用，需跟 302）＋ 網頁解析（澳門日報／力報／TDM／CyberCTM 無可用 RSS）＋ YouTube Data API ＋ 本局專頁（官方權限）
- 分析：粵語詞典先行（T1–T8 議題）→ 信心分 <0.6 或疑似反話才交 AI
- 預警：綠／黃／橙／紅四級，閾值用 4 週基線倍數；掛 3 號風球起閾值降 30%

## 完成定義（DoD）
- 日報：一頁、必含聲量／NSS／Top5 議題／影響力帳號／謠言清單／建議回應
- 每次交付附 `verify_deliverable.py` PASS 或檔案 path+size

## 命名
`yyyy.mm.dd_opinion_<類型>_v<N>.docx`（類型：daily/weekly/event/typhoon）

## 禁止
- 用未核實數據寫報告；把「聽講」當事實。
- 未經法務同意就抓 FB 群組。
