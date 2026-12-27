"""Week 06 Docker 作業：簡易系統狀態 Web 介面。

只使用 Python 標準函式庫，不需要安裝任何外部套件。
即使連不上 PostgreSQL，也會正常回應 HTTP 200 並在頁面顯示資料庫狀態。
"""

import html
import json
import os
import platform
import socket
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

START_TIME = time.monotonic()
HOST = os.environ.get("APP_HOST", "0.0.0.0")
PORT = int(os.environ.get("APP_PORT", "8000"))
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = int(os.environ.get("DB_PORT", "5432"))
DB_NAME = os.environ.get("POSTGRES_DB", "appdb")
APP_ENV = os.environ.get("APP_ENV", "development")


def check_database(timeout: float = 1.5) -> dict:
    """用 TCP 連線檢查資料庫是否可達（不需外部驅動程式）。

    注意：這只能確認主機與連接埠可連通，不等於完成 PostgreSQL
    認證與查詢；正式專案應改用 psycopg 等驅動程式實際執行查詢。
    """
    started = time.monotonic()
    try:
        with socket.create_connection((DB_HOST, DB_PORT), timeout=timeout):
            pass
        return {
            "status": "reachable",
            "detail": f"可連通 {DB_HOST}:{DB_PORT}（TCP）",
            "latency_ms": round((time.monotonic() - started) * 1000, 1),
        }
    except OSError as exc:
        return {
            "status": "unreachable",
            "detail": f"無法連通 {DB_HOST}:{DB_PORT}：{exc.__class__.__name__}: {exc}",
            "latency_ms": round((time.monotonic() - started) * 1000, 1),
        }


def system_status() -> dict:
    return {
        "service": "week06-docker-app",
        "status": "ok",
        "environment": APP_ENV,
        "hostname": socket.gethostname(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "uptime_seconds": round(time.monotonic() - START_TIME, 1),
        "server_time_utc": datetime.now(timezone.utc).isoformat(),
        "database": {
            "host": DB_HOST,
            "port": DB_PORT,
            "name": DB_NAME,
            **check_database(),
        },
    }


def render_home(status: dict) -> bytes:
    db = status["database"]
    db_ok = db["status"] == "reachable"
    db_label = "🟢 可連通" if db_ok else "🔴 無法連通（服務仍正常回應）"
    rows = [
        ("服務狀態", "🟢 正常運作"),
        ("執行環境", status["environment"]),
        ("主機名稱（hostname）", status["hostname"]),
        ("Python 版本", status["python_version"]),
        ("作業系統／平台", status["platform"]),
        ("已運作時間", f'{status["uptime_seconds"]} 秒'),
        ("伺服器時間（UTC）", status["server_time_utc"]),
        ("資料庫", f'{db["name"]} @ {db["host"]}:{db["port"]}'),
        ("資料庫連線狀態", db_label),
        ("資料庫檢查細節", db["detail"]),
        ("資料庫檢查耗時", f'{db["latency_ms"]} ms'),
    ]
    table_rows = "\n".join(
        f"<tr><th>{html.escape(k)}</th><td>{html.escape(str(v))}</td></tr>"
        for k, v in rows
    )
    page = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Week 06 Docker — 系統狀態</title>
  <style>
    body {{ font-family: system-ui, "Noto Sans TC", sans-serif; margin: 2rem auto;
           max-width: 760px; padding: 0 1rem; line-height: 1.6; color: #1f2937; }}
    h1 {{ font-size: 1.6rem; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #d1d5db; padding: .55rem .75rem; text-align: left;
              vertical-align: top; word-break: break-word; }}
    th {{ background: #f3f4f6; width: 38%; }}
    code {{ background: #f3f4f6; padding: .1rem .35rem; border-radius: .25rem; }}
    footer {{ color: #6b7280; font-size: .9rem; margin-top: 1.5rem; }}
  </style>
</head>
<body>
  <h1>🐳 Week 06 Docker — 系統狀態</h1>
  <p>這是 Python 標準函式庫 <code>http.server</code> 寫成的簡易 Web 介面，
     經由 Nginx 反向代理對外提供服務，後端搭配 PostgreSQL。</p>
  <table>{table_rows}</table>
  <footer>
    健康檢查端點：<code>/health</code>（JSON）｜
    即使資料庫尚未就緒或連不上，本頁仍會回應並顯示上方狀態。
  </footer>
</body>
</html>
"""
    return page.encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    server_version = "Week06App/1.0"

    def do_GET(self) -> None:  # noqa: N802 (標準函式庫命名)
        if self.path in ("/", "/index.html"):
            body = render_home(system_status())
            self._send(200, body, "text/html; charset=utf-8")
        elif self.path == "/health":
            # app 本身活著就回 200；資料庫狀態放在 JSON 內容裡，
            # 避免資料庫短暫未就緒時整個服務被判定死亡而反覆重啟。
            body = json.dumps(system_status(), ensure_ascii=False, indent=2).encode("utf-8")
            self._send(200, body, "application/json; charset=utf-8")
        else:
            body = "404 Not Found\n".encode("utf-8")
            self._send(404, body, "text/plain; charset=utf-8")

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        print(f"{self.address_string()} - {format % args}", flush=True)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Listening on http://{HOST}:{PORT} (DB target: {DB_HOST}:{DB_PORT})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
