# Week 06 — Docker 容器化作業

現代軟體工程課程作業：用 Docker Compose 把一個 Python Web 應用程式、
Nginx 反向代理與 PostgreSQL 資料庫組成一套可一鍵啟動的服務。

- 學生 GitHub 帳號：[shrh80206](https://github.com/shrh80206)

## 架構圖

```text
                    ┌─────────────────────────────────────────────┐
                    │           Docker Compose 網路                │
                    │                                             │
  使用者瀏覽器       │   ┌─────────┐      ┌─────────┐   ┌────────┐ │
 ───────────────►   │   │  nginx  │      │   app   │   │   db   │ │
  http://           │   │  :80    │ ───► │  :8000  │ ─►│ :5432  │ │
  localhost:8080    │   │ 反向代理 │      │ Python  │   │PostgreSQL│
                    │   └─────────┘      └─────────┘   └───┬────┘ │
                    │        ▲              ▲              │      │
                    │   對外 8080:80   只 expose 8000   只 expose │
                    │   （唯一入口）    （不對外）      5432      │
                    │                                   │         │
                    │                            ┌──────▼──────┐  │
                    │                            │ volume      │  │
                    │                            │ week06-pgdata│ │
                    │                            │（資料持久化） │  │
                    │                            └─────────────┘  │
                    └─────────────────────────────────────────────┘
```

請求流程：瀏覽器 → Nginx（8080）→ Python App（8000）→ 檢查 PostgreSQL（5432）連通狀態 → 回傳系統狀態頁。

## 各服務角色

| 服務 | 映像檔／來源 | 角色 | 對外連接埠 |
| --- | --- | --- | --- |
| `nginx` | `nginx:1.27-alpine` | 反向代理（reverse proxy）：唯一對外入口，把請求轉給 app，並加上 `X-Forwarded-For` 等標頭 | `8080 → 80` |
| `app` | 本作業 `Dockerfile` 建置（`python:3.12-slim`） | Web 應用程式：用 Python 標準函式庫 `http.server` 顯示系統狀態與資料庫連通狀態 | 無（僅 `expose 8000` 給內部網路） |
| `db` | `postgres:16-alpine` | 資料庫：PostgreSQL，資料存放在 named volume，容器刪除後資料仍保留 | 無（僅 `expose 5432` 給內部網路） |

設計重點：

- **最小暴露面**：只有 Nginx 對外開 port，app 與資料庫都不直接暴露在主機網路上。
- **服務探索**：Compose 會建立內部網路與 DNS，app 用服務名稱 `db`、Nginx 用服務名稱 `app` 就能互相連通，不必寫死 IP。
- **健康檢查**：`db` 用 `pg_isready` 做 healthcheck，`app` 以 `depends_on: condition: service_healthy` 等資料庫就緒才啟動；app 本身也有 `/health` 端點與 Dockerfile `HEALTHCHECK`。
- **優雅降級**：即使資料庫連不上，app 仍回應 HTTP 200 並在頁面顯示「無法連通」，不會整站掛掉。
- **非 root 執行**：app 容器以一般使用者 `appuser` 執行，降低被攻破時的影響。
- **零外部套件**：app 只用 Python 標準函式庫，因此沒有 `requirements.txt`，映像檔建置更快、更單純。資料庫連通檢查用 TCP socket 完成（僅確認主機與 port 可連通；正式專案應改用 psycopg 等驅動程式實際登入查詢）。

## 檔案說明

| 檔案 | 說明 |
| --- | --- |
| `Dockerfile` | app 的映像檔定義：`python:3.12-slim`、非 root 使用者、健康檢查 |
| `docker-compose.yml` | 三個服務（nginx／app／db）、環境變數、volume 與健康檢查設定 |
| `nginx.conf` | Nginx 反向代理設定，掛載到 nginx 容器的 `conf.d/default.conf` |
| `app.py` | Python 標準函式庫寫的系統狀態 Web 介面（`/` 首頁、`/health` JSON） |
| `.dockerignore` | 排除不需進 build context 的檔案 |
| `README.md` | 本文件 |

## 使用方式

前置需求：已安裝 Docker 與 Docker Compose（Docker Desktop 內含）。

```bash
# 1. 建置並啟動全部服務（第一次會下載映像檔，需稍等）
docker compose up --build

# 2. 開啟瀏覽器查看系統狀態頁
#    http://localhost:8080
#    健康檢查 JSON：http://localhost:8080/health

# 3.（另開終端機）查看服務狀態與 log
docker compose ps
docker compose logs -f

# 4. 停止並移除容器（資料庫 volume 會保留）
docker compose down

# 5. 連資料庫資料一起清除（重置環境時使用）
docker compose down -v
```

環境變數（可選）：資料庫名稱、帳號、密碼可用環境變數覆寫，
例如 `POSTGRES_PASSWORD=你的密碼 docker compose up --build`，
或在同目錄放一個 `.env` 檔。Compose 檔裡的預設密碼僅供課堂示範，
正式環境請改用 `.env` 或 secrets 管理，不要把真實密碼寫進版控。

只想驗證 Compose 設定檔語法、不實際啟動時，可執行：

```bash
docker compose config
```

## 測試結果

撰寫本作業的環境**沒有安裝 Docker**（`which docker` 無結果、
`docker --version` 回報 `command not found`），因此無法在此環境執行
`docker compose config` 或 `docker compose up` 實測容器啟動；
`docker-compose.yml` 改以 Python 的 YAML 解析器驗證語法
（成功讀出 `app`、`db`、`nginx` 三個服務與 `pgdata` volume）。

app 本體改以本機 Python 直接執行驗證（Python 3.12.3），
並故意把資料庫指向一個沒有服務的 port，確認連不上資料庫時仍能回應：

```bash
APP_PORT=18000 DB_HOST=127.0.0.1 DB_PORT=15432 python3 app.py &
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://127.0.0.1:18000/        # HTTP 200
curl -s http://127.0.0.1:18000/health                                       # JSON，database.status = "unreachable"
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://127.0.0.1:18000/nope    # HTTP 404
```

實際結果：

- `GET /` → **HTTP 200**，頁面顯示「資料庫連線狀態：🔴 無法連通（服務仍正常回應）」。
- `GET /health` → **HTTP 200**，JSON 含服務狀態、Python 版本、運作時間，
  以及 `database.status: "unreachable"` 與連線失敗原因。
- `GET /nope`（不存在的路徑）→ **HTTP 404**。
- `python3 -m py_compile app.py` 語法檢查通過。

2026-12-27 補測：本機環境無 docker 指令，無法實跑 `docker compose up`，不造假。靜態檢查：docker-compose.yml 以 YAML 解析通過，三個服務 nginx/app/db 齊全；Dockerfile 基底 python:3.12-slim、非 root、HEALTHCHECK 齊全；app.py 本機直跑 GET / 與 /health 皆 200。待有 Docker 環境再補跑三容器與資料庫連通驗證。

## 學到什麼

1. **容器與虛擬機的差別**：容器共用主機核心、只打包應用程式與相依環境，
   啟動快、體積小；`Dockerfile` 就是把「在我電腦上可以跑」的環境寫成可重現的配方。
2. **Dockerfile 的基本功**：選小而官方的基底映像檔（`python:3.12-slim`）、
   設定工作目錄、只複製需要的檔案、用非 root 使用者執行、加上 `HEALTHCHECK`。
   `.dockerignore` 能避免把無關檔案塞進 build context。
3. **Compose 管理多服務**：一個 `docker-compose.yml` 同時定義 nginx、app、db，
   用服務名稱互相連通，用 `depends_on` + healthcheck 控制啟動順序，
   用 named volume 讓資料庫資料在容器重建後還在。
4. **反向代理的角色**：Nginx 站在最前面當唯一入口，後端服務不直接對外，
   之後要加 HTTPS、快取、限流或多台 app 分流，都可以在這一層處理。
5. **設定與程式分離**：主機名稱、port、帳號密碼都透過環境變數注入，
   同一份程式在不同環境（本機直跑／容器內）不用改 code 就能跑；
   密碼這類敏感資訊不該寫死在版控裡。
6. **服務要能優雅降級**：資料庫沒就緒時，app 回報狀態而不是直接崩潰，
   健康檢查端點（`/health`）讓人與系統都能快速判斷服務是否活著。
## GitHub Actions 實測

已用 GitHub Actions 在 ubuntu 上實測：進 `week06-docker` 執行 `docker compose up --build -d`、等待後 `curl http://localhost:8080/`、印出 `docker compose logs`、最後 `docker compose down`，結果成功。

- Workflow：`.github/workflows/week06-docker.yml`
- 成功 run：https://github.com/shrh80206/_se/actions/runs/52075804969
