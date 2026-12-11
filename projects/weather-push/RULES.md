# RULES — weather-push（SMG 天氣推送影片）

## 必守
- 模版固定：`weather-push` skill 的 `templates/index-weather-video.html`；**唔可以由頭寫 HTML**。
- 每片要有冷笑話主線 + 3D 天兒；scene 唔准用 HyperFrames clip attributes，純 GSAP。
- render 前 `export TMP=/tmp TEMP=/tmp`。
- 官方名：**澳門地球物理氣象局 DSMG**（唔用 SMG）。

## DoD
- mp4 render 完成、ffprobe 有 duration、size > 1MB、`verify_deliverable.py` PASS
- 檔名 `yyyy.mm.dd_<標題>.mp4`
- 上傳 Drive `AI-COLLAB/weather-push/`，交接本記 Drive id

## 派工
IDEA 一律先派 `claude`（3–5 個方向）；製作／render／verify 由 Hermes 做。
