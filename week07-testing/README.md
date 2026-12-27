# 第7週：網站應用 + 三種測試

Node.js 待辦事項網站應用，並做單元測試、系統測試（API 測試）、e2e 測試三種測試。

## 檔案
- `todo.js`：核心邏輯（TodoStore），不依賴 server，可單元測試
- `server.js`：HTTP server，首頁 + `/api/todos` API（GET 列表、POST 新增、POST /:id/toggle 完成切換、DELETE 刪除）
- `tests/unit.test.js`：單元測試，只測核心邏輯
- `tests/api.test.js`：系統測試，真的開 server 用 HTTP 打每個 API 端點
- `tests/e2e.test.js`：e2e 測試，模擬使用者完整流程（開首頁→新增→列表出現→標記完成→刪除）。用 HTTP 請求模擬瀏覽器行為，正式專案可用 Playwright 開真瀏覽器點按鈕驗證畫面，流程相同。

## 執行
```bash
npm start    # 開 server，http://localhost:3000
npm test     # 跑三種測試（node --test，Node 內建測試框架，不需安裝套件）
```

## 三種測試的差別
- 單元測試：測最小單位的函式/類別，快、不用開 server，抓邏輯錯誤。
- 系統測試（API 測試）：測整個 server 對外介面，確認路由、狀態碼、JSON 格式正確。
- e2e 測試：站在使用者角度走完整流程，確認各部分接起來能用。

## 實際測試結果（npm test）
```
✔ POST /api/todos 新增後 GET 列表看得到
✔ POST 空標題回 400
✔ toggle 與 DELETE
✔ 使用者流程：開首頁 → 新增 → 列表出現 → 標記完成 → 刪除
✔ create 新增待辦，id 遞增
✔ create 空標題丟錯
✔ toggle 切換完成狀態
✔ remove 刪除
✔ validateTitle
ℹ tests 9
ℹ pass 9
ℹ fail 0
```
9 個測試全部通過。
瀏覽器測試：真正的瀏覽器測試應以 Playwright 等工具開啟真實瀏覽器，實際點擊、輸入並檢查畫面文字與狀態，補足僅用 HTTP 請求模擬時看不到的渲染與互動問題。
