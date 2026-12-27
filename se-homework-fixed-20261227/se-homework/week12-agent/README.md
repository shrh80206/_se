# 第12週：從 LLM API 到 Agent

用 Python 標準函式庫（不裝任何套件）實作一條完整的鏈：
**呼叫 LLM API → chatbot → tool calling → agent loop → 簡易 coding agent**。

## 怎麼跑

```bash
python3 agent.py demo   # mock 模式：沒 API key 也能跑完整流程（預設）
python3 agent.py chat   # 互動 chatbot（mock 模式）
LLM_API_KEY=xxx LLM_MODEL=gpt-4o-mini python3 agent.py chat --real  # 真模型
```

真模型走 OpenAI 相容的 chat completions API，`LLM_BASE_URL` 可換成其他相容服務。

## 架構說明

### 1. LLM API 呼叫

本質就是一個 HTTP POST：把「訊息列表 + 工具定義」送到
`/chat/completions`，模型回傳下一則訊息。程式裡 `OpenAICompatibleLLM.chat()`
就是這件事，約 20 行。`MockLLM` 用規則模擬同樣的回傳格式，
所以 agent loop 不用改就能在有 key / 沒 key 之間切換——這就是「可插拔介面」。

### 2. 訊息格式

對話是一個訊息列表，每則有 `role`：

| role | 意義 |
|---|---|
| `system` | 系統提示，設定助理的身分與規則 |
| `user` | 使用者輸入 |
| `assistant` | 模型回覆，可能附帶 `tool_calls`（想呼叫的工具） |
| `tool` | 工具執行結果，用 `tool_call_id` 對應回哪一次呼叫 |

模型沒有記憶，每次呼叫都要把整個列表重送；所謂「記得上下文」
就是把歷史訊息一起送過去。

### 3. 工具定義（tool calling）

工具定義是一份 JSON schema，宣告工具名稱、用途、參數格式。
關鍵觀念：**模型不執行工具**。模型只回傳「我想呼叫 calculator，
參數是 (12+8)\*3」，真正執行的是我們自己的程式；執行結果再以
`tool` 訊息餵回去，模型看著結果決定下一步或給最終回答。

本程式的工具：

- `calculator`：用 `ast` 解析運算式，只允許數字與四則運算，不直接 `eval` 輸入
- `read_file` / `write_file`：路徑限制在專案資料夾內，`../` 跳不出去
- `run_shell`：只允許白名單指令（ls、pwd、echo、date、wc），其餘擋下；
  路徑參數也檢查必須在專案資料夾內，`ls /`、`wc /etc/passwd` 會被擋下

工具出錯時不讓程式崩掉，而是把錯誤訊息當結果餵回模型，
讓它有機會修正——這是 agent 能自我修復的基礎。

### 4. Agent loop

```
使用者輸入
  → 模型回覆（附 tool_calls？）
      ├─ 沒有 → 這就是最終回答，結束
      └─ 有   → 執行工具 → 結果加入訊息列表 → 回到模型
  （最多 max_steps 步，防止無限迴圈）
```

Chatbot 和 agent 的差別就在這個迴圈：chatbot 一問一答；
agent 可以連續呼叫多次工具、看著中間結果調整做法，
直到任務完成。示範 2 就是兩步：先算 7\*6，再把結果寫入檔案。

### 5. 簡易 coding agent

把 `read_file` / `write_file` / `run_shell` 組合起來，
模型就能讀專案檔案、修改程式、跑指令驗證——這就是 coding agent 的骨架。
真實產品（如 OpenCode）再往上加：diff 預覽、權限確認、上下文管理、
多檔案搜尋等，但核心迴圈與本程式相同。

## 實際執行結果（mock 模式）

```
=== 示範 1：單一工具（計算機）===
[第1步] 模型呼叫工具 calculator({'expression': '(12+8)*3'})
         工具結果：60
[第2步] 模型最終回答：完成。工具結果：60

=== 示範 2：多步驟任務（計算 → 寫入檔案）===
[第1步] 模型呼叫工具 calculator({'expression': '7*6'})
         工具結果：42
[第2步] 模型呼叫工具 write_file({'path': 'demo_output/result.txt', 'content': '計算結果：42\n'})
         工具結果：已寫入 demo_output/result.txt（8 字元）
[第3步] 模型最終回答：完成。工具結果：42；已寫入 demo_output/result.txt（8 字元）

=== 示範 3：shell 白名單（ls）===
[第1步] 模型呼叫工具 run_shell({'command': 'ls'})
         工具結果：README.md
agent.py
demo_output
[第2步] 模型最終回答：完成。工具結果：README.md
agent.py
demo_output

=== 示範 4：coding agent 讀專案檔案 ===
[第1步] 模型呼叫工具 read_file({'path': 'README.md'})
         工具結果：# 第12週

[第2步] 模型最終回答：完成。工具結果：# 第12週

=== 示範 5：白名單擋下危險指令 ===
錯誤：指令不在白名單：rm -rf /（允許：['date', 'echo', 'ls', 'pwd', 'wc']）
```

（示範 4 讀到的是執行當下的 README 開頭；現在的 README 已是本文件。）

## 學到的重點

1. LLM API 沒有魔法，就是 HTTP + JSON；模型無狀態，上下文靠重送訊息列表。
2. Tool calling 是「模型出主意、程式動手」：安全性由執行端把關（白名單、路徑限制）。
3. Agent = LLM + 工具 + 迴圈。迴圈讓模型能看結果再決策，這是它與 chatbot 的分界。
4. 錯誤要餵回去而不是崩掉，模型才有機會修正；同時要設最大步數防無限迴圈。
