#!/usr/bin/env python3
"""
week02-campus：校園校務系統（教學示範版）

類似金門大學校務系統的簡化版專案，只用 Python 標準函式庫：
- http.server 提供網站，不需安裝任何套件
- data.json 存放假資料（學生、課程、選課、成績）
- Cookie + 伺服器端 session dict 做登入狀態

功能：登入／登出、課表查詢、成績查詢、選課（加選／退選、衝堂與額滿檢查）

執行：
    python3 app.py            # 預設 http://127.0.0.1:8000
    PORT=8080 python3 app.py  # 改用其他 port
"""

import hashlib
import hmac
import html
import json
import os
import secrets
import threading
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data.json"
WEEKDAYS = ["", "一", "二", "三", "四", "五", "六", "日"]
PERIODS = list(range(1, 9))  # 第 1~8 節

# ---------------------------------------------------------------- 資料層

_lock = threading.Lock()


def load_data() -> dict:
    with DATA_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def save_data(data: dict) -> None:
    """把選課異動寫回 data.json（先寫暫存檔再改名，避免寫一半壞掉）。"""
    tmp = DATA_PATH.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.replace(DATA_PATH)


DATA = load_data()

# session：token -> 學號。存在記憶體，server 重啟就全部失效（示範版可接受）。
SESSIONS: dict[str, str] = {}


def find_student(student_id: str):
    return next((s for s in DATA["students"] if s["id"] == student_id), None)


def verify_password(student, password: str) -> bool:
    """data.json 只存 pbkdf2_sha256$迭代次數$鹽(hex)$雜湊(hex)，不存明文密碼。"""
    try:
        algorithm, iterations, salt_hex, expected = student["password_hash"].split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations)
        ).hex()
    except (KeyError, ValueError):
        return False
    return hmac.compare_digest(digest, expected)


def course_by_code(code: str):
    return next((c for c in DATA["courses"] if c["code"] == code), None)


def enrolled_codes(student_id: str) -> list:
    return DATA["enrollments"].setdefault(student_id, [])


def enrolled_count(code: str) -> int:
    return sum(1 for codes in DATA["enrollments"].values() if code in codes)


# ---------------------------------------------------------------- 頁面模板

CSS = """
body{font-family:"Noto Sans TC","Microsoft JhengHei",sans-serif;margin:0;
 background:#f4f6f8;color:#222}
header{background:#14532d;color:#fff;padding:14px 24px;display:flex;
 justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
header a{color:#fff;text-decoration:none;margin-right:16px}
header .brand{font-weight:700;font-size:20px}
main{max-width:960px;margin:28px auto;padding:0 16px 40px}
.card{background:#fff;border:1px solid #dde3e8;border-radius:10px;
 padding:20px 24px;margin-bottom:18px}
table{border-collapse:collapse;width:100%;background:#fff}
th,td{border:1px solid #dde3e8;padding:8px 10px;text-align:left;font-size:15px}
th{background:#e8f0ea}
input,button{font-size:16px;padding:8px 12px}
button{background:#14532d;color:#fff;border:0;border-radius:6px;cursor:pointer}
button.drop{background:#b91c1c}
button:disabled{background:#9ca3af;cursor:not-allowed}
.msg{background:#ecfdf5;border:1px solid #6ee7b7;padding:10px 14px;border-radius:8px}
.err{background:#fef2f2;border:1px solid #fca5a5;padding:10px 14px;border-radius:8px}
.muted{color:#666;font-size:14px}
form.inline{display:inline}
"""


def page(title: str, body: str, student=None) -> bytes:
    if student:
        nav = (
            '<a href="/dashboard">首頁</a><a href="/schedule">課表查詢</a>'
            '<a href="/grades">成績查詢</a><a href="/courses">選課</a>'
            f'<span>{html.escape(student["name"])}（{html.escape(student["id"])}）</span> '
            '<form class="inline" method="post" action="/logout">'
            "<button type=\"submit\">登出</button></form>"
        )
    else:
        nav = '<a href="/">首頁</a><a href="/login">登入</a>'
    doc = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}｜校園校務系統</title><style>{CSS}</style></head>
<body><header><span class="brand">🎓 校園校務系統</span><nav>{nav}</nav></header>
<main>{body}</main></body></html>"""
    return doc.encode("utf-8")


def notice(query: dict) -> str:
    out = ""
    if query.get("msg"):
        out += f'<p class="msg">{html.escape(query["msg"][0])}</p>'
    if query.get("err"):
        out += f'<p class="err">{html.escape(query["err"][0])}</p>'
    return out


# ---------------------------------------------------------------- Handler


class Handler(BaseHTTPRequestHandler):
    server_version = "CampusDemo/1.0"

    # --- 小工具 -----------------------------------------------------
    def send_html(self, body: bytes, status: int = 200, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for k, v in extra_headers or []:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def redirect(self, location: str, extra_headers=None):
        self.send_response(303)
        self.send_header("Location", location)
        for k, v in extra_headers or []:
            self.send_header(k, v)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def current_student(self):
        jar = cookies.SimpleCookie(self.headers.get("Cookie", ""))
        morsel = jar.get("session")
        if not morsel:
            return None
        student_id = SESSIONS.get(morsel.value)
        return find_student(student_id) if student_id else None

    def require_login(self):
        student = self.current_student()
        if student is None:
            self.redirect("/login?err=" + quote("請先登入"))
        return student

    def read_form(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8") if length else ""
        return {k: v[0] for k, v in parse_qs(raw).items()}

    # --- GET --------------------------------------------------------
    def do_GET(self):
        parsed = urlparse(self.path)
        path, query = parsed.path, parse_qs(parsed.query)

        if path == "/":
            student = self.current_student()
            body = """<div class="card"><h1>校園校務系統</h1>
            <p>這是現代軟體工程課 week02 的教學示範專案，仿校務系統的基本功能：
            登入、課表查詢、成績查詢與選課。資料皆為假資料，存在 <code>data.json</code>。</p>
            <p><a href="/login">前往登入</a>（示範帳號見 README）</p></div>"""
            self.send_html(page("首頁", notice(query) + body, student))

        elif path == "/login":
            if self.current_student():
                return self.redirect("/dashboard")
            body = """<div class="card"><h1>學生登入</h1>
            <form method="post" action="/login">
            <p><label>學號 <input name="student_id" required autocomplete="username"></label></p>
            <p><label>密碼 <input name="password" type="password" required
               autocomplete="current-password"></label></p>
            <button type="submit">登入</button></form>
            <p class="muted">示範帳號：411110001 / demo1234</p></div>"""
            self.send_html(page("登入", notice(query) + body))

        elif path == "/dashboard":
            student = self.require_login()
            if not student:
                return
            codes = enrolled_codes(student["id"])
            credits = sum(course_by_code(c)["credits"] for c in codes
                          if course_by_code(c))
            body = f"""<div class="card"><h1>{html.escape(student['name'])}，你好</h1>
            <p>{html.escape(student['department'])}・{html.escape(student['class_name'])}</p>
            <p>本學期已選 <strong>{len(codes)}</strong> 門課，共 <strong>{credits}</strong> 學分。</p>
            <ul><li><a href="/schedule">課表查詢</a></li>
            <li><a href="/grades">成績查詢</a></li>
            <li><a href="/courses">選課</a></li></ul></div>"""
            self.send_html(page("學生首頁", notice(query) + body, student))

        elif path == "/schedule":
            student = self.require_login()
            if not student:
                return
            mine = [course_by_code(c) for c in enrolled_codes(student["id"])]
            mine = [c for c in mine if c]
            cell = {(c["weekday"], c["period"]): c for c in mine}
            rows = []
            for p in PERIODS:
                tds = [f"<th>第 {p} 節</th>"]
                for wd in range(1, 6):
                    c = cell.get((wd, p))
                    tds.append(
                        f"<td><strong>{html.escape(c['name'])}</strong><br>"
                        f"<span class='muted'>{html.escape(c['teacher'])}・"
                        f"{html.escape(c['location'])}</span></td>" if c else "<td></td>"
                    )
                rows.append("<tr>" + "".join(tds) + "</tr>")
            head = "".join(f"<th>星期{WEEKDAYS[d]}</th>" for d in range(1, 6))
            listing = "".join(
                f"<li>{html.escape(c['code'])} {html.escape(c['name'])}"
                f"（星期{WEEKDAYS[c['weekday']]}第 {c['period']} 節，"
                f"{c['credits']} 學分，{html.escape(c['location'])}）</li>"
                for c in sorted(mine, key=lambda c: (c["weekday"], c["period"]))
            ) or "<li>尚未選課</li>"
            body = (f"<h1>課表查詢</h1>{notice(query)}"
                    f"<table><tr><th></th>{head}</tr>{''.join(rows)}</table>"
                    f"<div class='card'><h2>已選課程</h2><ul>{listing}</ul></div>")
            self.send_html(page("課表查詢", body, student))

        elif path == "/grades":
            student = self.require_login()
            if not student:
                return
            rows_data = DATA["grades"].get(student["id"], [])
            rows = "".join(
                f"<tr><td>{html.escape(g['semester'])}</td><td>{html.escape(g['code'])}</td>"
                f"<td>{html.escape(g['name'])}</td><td>{g['credits']}</td>"
                f"<td>{g['score']}</td><td>{'及格' if g['score'] >= 60 else '不及格'}</td></tr>"
                for g in rows_data
            ) or '<tr><td colspan="6">尚無成績資料</td></tr>'
            total_credits = sum(g["credits"] for g in rows_data)
            weighted = (sum(g["score"] * g["credits"] for g in rows_data)
                        / total_credits) if total_credits else 0
            body = (f"<h1>成績查詢</h1>{notice(query)}"
                    "<table><tr><th>學期</th><th>課號</th><th>課程</th>"
                    f"<th>學分</th><th>成績</th><th>結果</th></tr>{rows}</table>"
                    f"<p>學分加權平均：<strong>{weighted:.2f}</strong>"
                    f"（共 {total_credits} 學分）</p>")
            self.send_html(page("成績查詢", body, student))

        elif path == "/courses":
            student = self.require_login()
            if not student:
                return
            keyword = (query.get("q") or [""])[0].strip()
            mine = set(enrolled_codes(student["id"]))
            rows = []
            for c in DATA["courses"]:
                if keyword and keyword not in c["name"] and keyword not in c["code"] \
                        and keyword not in c["teacher"]:
                    continue
                taken = enrolled_count(c["code"])
                full = taken >= c["capacity"]
                if c["code"] in mine:
                    action = ('<form method="post" action="/courses/drop">'
                              f'<input type="hidden" name="code" value="{c["code"]}">'
                              '<button class="drop" type="submit">退選</button></form>')
                elif full:
                    action = '<button disabled>額滿</button>'
                else:
                    action = ('<form method="post" action="/courses/enroll">'
                              f'<input type="hidden" name="code" value="{c["code"]}">'
                              '<button type="submit">加選</button></form>')
                rows.append(
                    f"<tr><td>{html.escape(c['code'])}</td><td>{html.escape(c['name'])}</td>"
                    f"<td>{html.escape(c['teacher'])}</td><td>{c['credits']}</td>"
                    f"<td>星期{WEEKDAYS[c['weekday']]}第 {c['period']} 節</td>"
                    f"<td>{html.escape(c['location'])}</td>"
                    f"<td>{html.escape(c['category'])}</td>"
                    f"<td>{taken}/{c['capacity']}</td><td>{action}</td></tr>"
                )
            body = (f"<h1>選課</h1>{notice(query)}"
                    '<form method="get" action="/courses">'
                    f'<input name="q" value="{html.escape(keyword)}" '
                    'placeholder="搜尋課名／課號／老師"> '
                    '<button type="submit">搜尋</button></form><p></p>'
                    "<table><tr><th>課號</th><th>課程</th><th>老師</th><th>學分</th>"
                    "<th>時間</th><th>地點</th><th>類別</th><th>人數</th><th>操作</th></tr>"
                    + ("".join(rows) or '<tr><td colspan="9">查無課程</td></tr>')
                    + "</table>")
            self.send_html(page("選課", body, student))

        else:
            self.send_html(page("找不到頁面", "<h1>404</h1><p>找不到這個頁面。</p>",
                                self.current_student()), status=404)

    # --- POST -------------------------------------------------------
    def do_POST(self):
        path = urlparse(self.path).path
        form = self.read_form()

        if path == "/login":
            student = find_student(form.get("student_id", "").strip())
            # 示範版：明文比對。真實系統密碼必須雜湊儲存（見 README）。
            if student and secrets.compare_digest(
                    student["password"], form.get("password", "")):
                token = secrets.token_urlsafe(32)
                SESSIONS[token] = student["id"]
                cookie = f"session={token}; HttpOnly; Path=/; SameSite=Lax"
                return self.redirect("/dashboard", [("Set-Cookie", cookie)])
            return self.redirect("/login?err=" + quote("學號或密碼錯誤"))

        if path == "/logout":
            jar = cookies.SimpleCookie(self.headers.get("Cookie", ""))
            if jar.get("session"):
                SESSIONS.pop(jar["session"].value, None)
            return self.redirect(
                "/", [("Set-Cookie", "session=; HttpOnly; Path=/; Max-Age=0")])

        if path in ("/courses/enroll", "/courses/drop"):
            student = self.require_login()
            if not student:
                return
            code = form.get("code", "")
            course = course_by_code(code)
            if course is None:
                return self.redirect("/courses?err=" + quote("課程不存在"))
            with _lock:  # 避免同時加選把名額算錯
                mine = enrolled_codes(student["id"])
                if path == "/courses/enroll":
                    if code in mine:
                        err = "你已經選了這門課"
                    elif enrolled_count(code) >= course["capacity"]:
                        err = f"「{course['name']}」已額滿"
                    else:
                        conflict = next(
                            (course_by_code(c) for c in mine
                             if course_by_code(c)
                             and course_by_code(c)["weekday"] == course["weekday"]
                             and course_by_code(c)["period"] == course["period"]),
                            None)
                        if conflict:
                            err = (f"衝堂：與「{conflict['name']}」同為"
                                   f"星期{WEEKDAYS[course['weekday']]}"
                                   f"第 {course['period']} 節")
                        else:
                            mine.append(code)
                            save_data(DATA)
                            return self.redirect(
                                "/courses?msg=" + quote(f"已加選「{course['name']}」"))
                    return self.redirect("/courses?err=" + quote(err))
                else:  # drop
                    if code not in mine:
                        return self.redirect("/courses?err=" + quote("你沒有選這門課"))
                    mine.remove(code)
                    save_data(DATA)
                    return self.redirect(
                        "/courses?msg=" + quote(f"已退選「{course['name']}」"))

        self.send_html(page("找不到頁面", "<h1>404</h1>"), status=404)

    def log_message(self, fmt, *args):  # 精簡 log，方便看測試輸出
        print(f"[{self.log_date_time_string()}] {fmt % args}", flush=True)


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"校園校務系統啟動：http://127.0.0.1:{port}（Ctrl+C 結束）", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已關閉 server")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
