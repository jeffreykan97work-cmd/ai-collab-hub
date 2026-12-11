# RULES — antigravity-bridge（Antigravity ↔ Telegram）

## 必守
- 所有 CDP／Playwright 呼叫要包 timeout；出錯只 dropConn，唔准 browser.close()。
- 單一實例：9377 lock server。
- 錯誤要翻譯成人話（`explainKnownError`），唔准把 raw Error ID 直接轉俾用戶。
- 帳號驗證（Verification Required）只能由本人完成；唔准代解 captcha／代過身分驗證。

## DoD
- `node --check` 通過、`curl 127.0.0.1:9377/ping` = ok、`node test_ask.js` 有回覆
