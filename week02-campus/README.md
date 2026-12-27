# week02-campus：校園校務系統

現代軟體工程課第 2 週作業。仿金門大學校務系統的基本流程，做一個可以實際登入、查課表、查成績、選課的簡化版網站。

- 學生 GitHub（程式碼託管平台）帳號：`shrh80206`
- 技術：只用 Python（程式語言）標準函式庫的 `http.server`（內建網頁伺服器模組），不需安裝任何套件
- 資料：假資料存在 `data.json`，登入狀態用 cookie（瀏覽器小餅乾）加伺服器端 session（工作階段）保存

## 做了什麼

| 功能 | 路徑 | 說明 |
| --- | --- | --- |
| 首頁 | `GET /` | 系統介紹，未登入也能看 |
| 登入 | `GET /login`、`POST /login` | 學號加密碼驗證，成功後發 `session` cookie（`HttpOnly`、`SameSite=Lax`）並導向學生首頁 |
| 登出 | `POST /logout` | 刪除伺服器端 session 並清除 cookie |
| 學生首頁 | `GET /dashboard` | 顯示姓名、系所班級、本學期已選課程數與學分數 |
| 課表查詢 | `GET /schedule` | 依已選課程排出星期一到五、第 1 到 8 節的課表，並列出已選清單 |
| 成績查詢 | `GET /grades` | 各學期成績、及格與否，以及學分加權平均 |
| 選課 | `GET /courses` | 課程清單，可用課名、課號、老師搜尋；顯示已選人數與容量 |
| 加選／退選 | `POST /courses/enroll`、`POST /courses/drop` | 檢查重複選課、額滿、衝堂；成功後寫回 `data.json` |

未登入直接開 `/schedule`、`/grades`、`/courses`、`/dashboard` 會被導回登入頁。

### 示範帳號

| 學號 | 密碼 | 姓名 | 說明 |
| --- | --- | --- | --- |
| `411110001` | `demo1234` | 王小明 | 資工四甲，已選 5 門課，有 2 學期成績 |
| `411110002` | `demo1234` | 林小華 | 資工三甲，已選 3 門課 |

以上都是假資料，僅供課堂示範。

## 怎麼跑

需要 Python 3.10 以上（本機實測為 Python 3.12.3）。

```bash
cd week02-campus
python3 app.py
```

啟動後打開 <http://127.0.0.1:8000>，用上面的示範帳號登入。按 `Ctrl+C` 結束。

想換 port（連接埠）時：

```bash
PORT=8080 python3 app.py
```

## 檔案結構

```text
week02-campus/
├── app.py       # 主程式：路由、登入/session、課表、成績、選課邏輯
├── data.json    # 假資料：學生、課程、選課紀錄、成績
├── README.md    # 本文件
└── .gitignore   # 忽略 __pycache__ 等暫存檔
```

## 實測結果

實際啟動 `python3 app.py`（port 8000）後用 `curl`（命令列網頁請求工具）逐項測試，測完已關閉 server（伺服器），`data.json` 也已還原成測試前內容。結果如下：

| # | 測試 | 指令重點 | 實際結果 |
| --- | --- | --- | --- |
| 1 | 首頁 | `curl http://127.0.0.1:8000/` | `HTTP 200`，頁面含「校園校務系統」 |
| 2 | 未登入查課表 | `curl http://127.0.0.1:8000/schedule` | `HTTP 303`，導向 `/login?err=請先登入` |
| 3 | 錯誤密碼登入 | `POST /login`，密碼填 `wrong` | `HTTP 303`，導向 `/login?err=學號或密碼錯誤` |
| 4 | 正確登入取 cookie | `curl -c cookies.txt -X POST -d "student_id=411110001&password=demo1234" http://127.0.0.1:8000/login` | `HTTP 303`，`Location: /dashboard`，回應含 `Set-Cookie: session=…; HttpOnly; Path=/; SameSite=Lax`，cookie 檔內確實存到 session |
| 5 | 帶 cookie 查課表 | `curl -b cookies.txt http://127.0.0.1:8000/schedule` | `HTTP 200`，頁面含「課表查詢」「現代軟體工程」「作業系統」「資料結構」 |
| 6 | 成績與選課頁 | `curl -b cookies.txt` 開 `/grades`、`/courses` | 兩者皆 `HTTP 200`；成績頁學分加權平均為 `84.47`，選課頁有加選／退選按鈕 |
| 7 | 加選、衝堂、退選 | `POST /courses/enroll` 加選 `CS405` 人工智慧概論；再加選 `CS407`；最後退選 `CS405` | 加選成功（`已加選「人工智慧概論」`）；`CS407` 因與「現代軟體工程」同為星期一第 2 節被擋下並提示衝堂；退選成功 |
| 8 | 關閉 server | 結束程序後再 `curl http://127.0.0.1:8000/` | 連不上，確認 server 已關閉 |

重現登入流程的指令：

```bash
python3 app.py &                                   # 背景啟動
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8000/   # 200
curl -s -c cookies.txt -X POST \
  -d "student_id=411110001&password=demo1234" \
  http://127.0.0.1:8000/login                      # 303，取得 session cookie
curl -s -b cookies.txt http://127.0.0.1:8000/schedule   # 200，課表頁
```

## 學到什麼

1. **HTTP（超文字傳輸協定）基本流程**：`GET` 拿頁面、`POST` 送表單；表單送出後用 `303` 重新導向，避免重新整理時重複送出（例如重複加選）。
2. **Session 與 cookie**：密碼驗證只做一次，之後靠隨機 token（令牌）對應伺服器端的 session 資料；cookie 加上 `HttpOnly` 可以避免被 JavaScript（網頁腳本語言）讀走。
3. **不用框架也能做網站**：`http.server` 的 handler（處理器）自己分路由、解析表單、組 HTML（網頁標記語言），更清楚框架在背後幫忙做了什麼。
4. **資料與程式分離**：學生、課程、成績放 `data.json`，改資料不用改程式；加選／退選寫回檔案時先寫暫存檔再改名，避免寫到一半程式中斷把檔案寫壞。
5. **選課的商業規則要檢查完整**：除了加選成功路徑，還要擋重複選課、額滿與衝堂，並給使用者看得懂的提示。
6. **輸出要跳脫**：把使用者資料放進 HTML 前先做 escape（跳脫），避免 XSS（跨站腳本攻擊）。
7. **測試要真的跑**：寫完不算完成，實際啟動 server 用 `curl` 把登入、查課表、選課流程走一遍，結果寫進 README，之後改版可以照同樣步驟回歸測試。

## 已知限制（示範版取捨）

- 密碼已改為 hashlib 加鹽雜湊儲存：`data.json` 只存 `pbkdf2_sha256$迭代次數$鹽(hex)$雜湊(hex)`（每位學生獨立鹽值、200000 次迭代），登入時以 `hashlib.pbkdf2_hmac` 重算並用 `hmac.compare_digest` 比對，不存明文密碼。
- Session 存在記憶體，server 重啟後所有人都要重新登入；真實系統會存資料庫或 Redis（記憶體資料庫）。
- 資料用單一 JSON 檔，沒有資料庫的交易與索引；多人同時選課只用一把 lock（鎖）保護，人數大時不夠用。
- 只有學生角色，沒有老師／行政人員後台，也沒有忘記密碼、公告、繳費等真實校務功能。
密碼雜湊：密碼不應明文儲存，正式系統應以每位使用者獨立的鹽值（salt）配合 `pbkdf2_hmac` 等慢速雜湊函數儲存，登入時重算雜湊再比對，即使資料外洩也較難還原出原密碼。
