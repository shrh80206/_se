# Week 01 — mycurl：用 Python 寫一個類似 curl 的工具

現代軟體工程課作業 week01-curl。
學生 GitHub（程式碼託管平台）帳號：`shrh80206`。

## 做了什麼

`mycurl.py` 是一個命令列 HTTP（超文字傳輸協定）用戶端，模仿
curl（命令列傳輸工具）的常用用法。只用 Python 標準函式庫的
`urllib`，沒有安裝任何外部套件，Python 3 就能直接跑。

支援的功能：

| 選項 | 說明 |
| --- | --- |
| （預設） | GET（取得）請求，把回應內容印到終端機 |
| `-X METHOD` / `--request METHOD` | 指定 HTTP（超文字傳輸協定）方法，例如 `POST`（送出） |
| `-H "Key: Value"` / `--header` | 加自訂請求標頭，可重複使用多次 |
| `-d DATA` / `--data DATA` | 送出請求主體資料；有 `-d` 時預設改用 POST（送出）。可重複使用，多段會用 `&` 串起來；`-d @檔名` 會讀檔案內容當資料 |
| `-o FILE` / `--output FILE` | 把回應內容寫進檔案，不印到終端機 |
| `-I` / `--head` | 送 HEAD（只取標頭）請求，只顯示回應標頭 |
| `-i` / `--include` | 輸出時連回應標頭一起印（額外加的小功能） |
| `-v` / `--verbose` | 詳細模式：把送出的請求標頭（`>` 開頭）與收到的回應標頭（`<` 開頭）印到 stderr（標準錯誤輸出），不污染正常輸出 |
| `-h` / `--help` | 顯示說明 |

幾個刻意模仿 curl（命令列傳輸工具）的行為：

- 沒指定方法時：有 `-I` 用 HEAD（只取標頭），有 `-d` 用 POST（送出），
  其他情況用 GET（取得）；`-X` 可以覆蓋預設。
- 用 `-d` 又沒自己給 `Content-Type`（內容類型）標頭時，預設
  `application/x-www-form-urlencoded`（表單編碼），跟 curl（命令列傳輸工具）一樣。
- 伺服器回 4xx／5xx 時不直接崩潰，而是把錯誤回應的標頭與內容照樣顯示
  （curl（命令列傳輸工具）沒加 `--fail` 時也是這樣）；連不上伺服器才以非零
  結束碼報錯。
- 標頭格式寫錯（少了冒號）會直接指出哪一個標頭有問題並結束，不會把
  壞掉的請求送出去。

## 怎麼跑

不需要安裝任何東西，有 Python 3 即可：

```bash
# GET（取得）一個網頁
python3 mycurl.py https://example.com

# 只看回應標頭
python3 mycurl.py -I https://example.com

# 詳細模式，看請求與回應標頭
python3 mycurl.py -v https://example.com

# POST（送出）JSON（資料交換格式）資料，附自訂標頭
python3 mycurl.py -X POST \
  -H "Content-Type: application/json" \
  -d '{"name":"shrh80206","week":1}' \
  https://httpbin.org/post

# POST（送出）表單資料（有 -d 就自動是 POST）
python3 mycurl.py -H "X-Student: shrh80206" \
  -d "course=software-engineering" -d "week=01" \
  https://httpbin.org/post

# 把回應存成檔案
python3 mycurl.py -o example.html https://example.com

# 看說明
python3 mycurl.py --help
```

## 實際測試結果

以下指令在 2026-12-23 凌晨（Python 3.12.3）實際執行過，網路暢通，
不需要改用本機測試伺服器。回應內容只節錄重點，完整輸出太長就不全貼。

### 1. GET（取得）https://example.com

```bash
python3 mycurl.py https://example.com
```

結果：成功（結束碼 0），印出 Example Domain（範例網域）的 HTML（網頁標記語言），
開頭是 `<!doctype html>...<title>Example Domain</title>...`。

### 2. 只看標頭 `-I`

```bash
python3 mycurl.py -I https://example.com
```

結果：成功（結束碼 0），只印標頭、沒有網頁內容，重點如下：

```text
HTTP 200 OK
Content-Type: text/html; charset=utf-8
Server: cloudflare
allow: GET, HEAD
```

### 3. 詳細模式 `-v`

```bash
python3 mycurl.py -v https://example.com
```

結果：成功。stderr（標準錯誤輸出）先印送出的請求
（`> GET https://example.com`、`> User-Agent: mycurl/1.0`），
再印收到的回應標頭（`< HTTP 200 OK` 等），最後才是網頁內容；
標頭與內容分流，所以把輸出導向檔案時不會混進除錯訊息。

### 4. POST（送出）JSON（資料交換格式）到 https://httpbin.org/post

```bash
python3 mycurl.py -X POST \
  -H "Content-Type: application/json" \
  -d '{"name":"shrh80206","week":1}' \
  https://httpbin.org/post
```

結果：成功（結束碼 0）。httpbin（測試用回聲服務）回傳的 JSON（資料交換格式）確認
伺服器收到的方法是 `POST`，`Content-Type`（內容類型）是 `application/json`，
而且正確解析出送出的資料：

```json
"method": "POST",
"json": {
  "name": "shrh80206",
  "week": 1
}
```

### 5. POST（送出）表單資料＋自訂標頭

```bash
python3 mycurl.py -H "X-Student: shrh80206" \
  -d "course=software-engineering" -d "week=01" \
  https://httpbin.org/post
```

結果：成功。沒寫 `-X` 也自動變成 POST（送出）；兩段 `-d` 用 `&` 串起來，
伺服器解析出的表單是 `course=software-engineering`、`week=01`，
自訂標頭 `X-Student: shrh80206` 也確實送達，
`Content-Type`（內容類型）自動補上 `application/x-www-form-urlencoded`。

### 6. 輸出到檔案 `-o`

```bash
python3 mycurl.py -o example.html https://example.com
wc -c example.html
```

結果：成功，終端機不印網頁內容，`example.html` 寫入 577 bytes（位元組），
開頭與直接 GET（取得）的內容一致。

### 7. 錯誤處理

```bash
python3 mycurl.py --help
python3 mycurl.py -H "BadHeaderWithoutColon" https://example.com
```

結果：`--help` 正常顯示用法（結束碼 0）；標頭少了冒號時印出
`mycurl: invalid header 'BadHeaderWithoutColon': expected "Key: Value"`，
結束碼 2，請求沒有送出。

## 學到什麼

- **HTTP（超文字傳輸協定）請求的組成**：方法、網址、標頭、主體四個部分。
  以前用瀏覽器只看到網頁，這次自己組請求才清楚 `Content-Type`（內容類型）
  決定伺服器怎麼解讀主體——同一段資料，標成 JSON（資料交換格式）就被解析成
  物件，標成表單編碼就被拆成欄位。
- **GET（取得）、POST（送出）、HEAD（只取標頭）的差別**：HEAD（只取標頭）
  只拿標頭不拿內容，適合先確認狀態碼與內容類型；`-I` 印出的
  `allow: GET, HEAD` 也直接告訴我這個網址支援哪些方法。
- **標準函式庫就夠用**：`urllib.request` 能組請求、加標頭、送主體，
  `argparse` 處理命令列選項（含自動產生的 `--help`），不用為了小工具
  引入外部套件，交付時也少了安裝步驟。
- **錯誤要分層處理**：伺服器回 4xx／5xx 是「有回應但狀態不好」，
  跟「根本連不上」是兩回事。前者應該把回應秀給使用者看，後者才報錯
  結束；`urllib` 把這兩種情況分成 `HTTPError` 與 `URLError` 兩種例外，
  正好對應這個分法。
- **stdout（標準輸出）與 stderr（標準錯誤輸出）要分開**：`-v` 的除錯訊息
  走 stderr（標準錯誤輸出），這樣 `python3 mycurl.py -v 網址 > page.html`
  存下來的檔案仍然是乾淨的網頁內容。
- **先寫測試指令再宣稱完成**：用 httpbin（測試用回聲服務）這種會把收到的
  請求原樣回傳的服務驗證，比自己猜「應該送出去了」可靠——方法、標頭、
  主體有沒有送對，看回傳就知道。

## 已知限制

- 沒有跟隨重新導向的開關控制（`urllib` 預設會自動跟隨一般重新導向）。
- 不支援上傳檔案的 multipart（多部分表單）格式、`-u` 帳號密碼認證、
  cookie（瀏覽器小餅乾）保存等 curl（命令列傳輸工具）的進階功能。
- 沒有逾時與重試設定，伺服器太慢時會一直等。
