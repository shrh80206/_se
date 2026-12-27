# 第9週：Cloudflare Workers 網站應用

「誰是臥底發詞小工具」，用 Cloudflare Workers 寫成，呼應期末專案《誰是臥底 Online》。正式網址：https://spy-word-dealer.shrh80206.workers.dev （已部署上線）。

## 功能
- `GET /`：發詞介面（輸入玩家數、臥底數，按發詞）
- `GET /api/words`：隨機一組平民詞/臥底詞（15 組詞庫）
- `GET /api/deal?n=6&spy=1`：發詞，6 位玩家 1 位臥底，回傳每人拿到的詞（臥底位置隨機）

## 檔案
- `worker.js`：Workers 程式（export default fetch handler）
- `wrangler.toml`：部署設定（名稱、主程式、相容日期）
- `test-local.mjs`：本機測試，直接 import fetch handler 驗證邏輯

## 部署步驟（wrangler deploy）
1. 註冊 Cloudflare 帳號（免費方案即可）。
2. 安裝工具：`npm install -g wrangler`
3. 登入：`wrangler login`（會開瀏覽器授權）。
4. 在本資料夾執行：`wrangler deploy`
5. 部署完成會給一個 `https://spy-word-dealer.shrh80206.workers.dev` 網址，開啟即可使用。
6. 本機開發可用 `wrangler dev` 開本機伺服器即時預覽。

## 本機測試結果（node test-local.mjs）
不需部署，直接用 Node 跑 worker 的 fetch handler：
```
✔ pickPair 平民詞與臥底詞不同
✔ deal 6 人 1 臥底：人數正確
✔ deal 臥底恰好 1 人
✔ deal 平民拿到平民詞
✔ deal 人數太少丟錯
✔ GET / 回 200 且含標題
✔ GET /api/words 回一組詞
✔ GET /api/deal?n=8&spy=2 臥底 2 人
✔ GET /api/deal 人數錯誤回 400
✔ 未知路徑回 404
結果：10 通過、0 失敗
```
10 項全部通過，並已部署上線：https://spy-word-dealer.shrh80206.workers.dev 。
