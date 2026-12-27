#!/usr/bin/env python3
"""從 LLM API 到 Agent：chatbot + tool calling + agent loop + coding agent。

只用 Python 標準函式庫。LLM 部分是可插拔介面：
- MockLLM：不需要 API key，用規則模擬模型回覆，完整示範工具呼叫流程。
- OpenAICompatibleLLM：真的呼叫 OpenAI 相容的 chat completions API
  （環境變數 LLM_API_KEY、LLM_BASE_URL、LLM_MODEL）。

用法：
    python3 agent.py demo          # mock 模式跑完整示範（預設）
    python3 agent.py chat          # 互動 chatbot（mock 模式）
    LLM_API_KEY=xxx python3 agent.py chat --real
"""
import ast
import json
import os
import subprocess
import sys
import urllib.request

# ---------------------------------------------------------------- 工具定義
# 工具定義就是一份 JSON schema，告訴模型「有哪些工具、參數長什麼樣」。
# 模型不執行工具，它只回傳「我想呼叫哪個工具、參數是什麼」，
# 真正執行的是我們自己的程式，執行結果再以 tool 訊息餵回去。

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "計算一個數學運算式，例如 3*(4+5)",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "讀取專案資料夾內的文字檔",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "把內容寫入專案資料夾內的檔案（coding agent 用）",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_shell",
            "description": "執行白名單內的 shell 指令（ls、pwd、echo、date、wc）",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"],
            },
        },
    },
]

SHELL_WHITELIST = {"ls", "pwd", "echo", "date", "wc"}
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def _safe_path(path: str) -> str:
    """把路徑限制在專案資料夾內，防止 ../ 跳出去讀系統檔案。"""
    full = os.path.realpath(os.path.join(PROJECT_ROOT, path))
    if not full.startswith(os.path.realpath(PROJECT_ROOT)):
        raise ValueError(f"路徑超出專案範圍：{path}")
    return full


def tool_calculator(expression: str) -> str:
    # 用 ast 解析，只允許數字與四則運算，不直接 eval 使用者輸入。
    tree = ast.parse(expression, mode="eval")
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow,
               ast.USub, ast.UAdd, ast.Load)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError(f"不允許的運算式：{expression}")
    return str(eval(compile(tree, "<calculator>", "eval"), {"__builtins__": {}}))


def tool_read_file(path: str) -> str:
    with open(_safe_path(path), encoding="utf-8") as f:
        return f.read()


def tool_write_file(path: str, content: str) -> str:
    full = _safe_path(path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return f"已寫入 {path}（{len(content)} 字元）"


def tool_run_shell(command: str) -> str:
    parts = command.split()
    if not parts or parts[0] not in SHELL_WHITELIST:
        raise ValueError(f"指令不在白名單：{command}（允許：{sorted(SHELL_WHITELIST)}）")
    # 白名單只擋指令名不夠：ls / 、wc /etc/passwd 的路徑參數也要擋。
    # 非旗標參數一律當路徑檢查，必須落在專案資料夾內（echo 的文字除外）。
    if parts[0] != "echo":
        for arg in parts[1:]:
            if arg.startswith("-"):
                if arg not in {"-l", "-a", "-la", "-w", "-c"}:
                    raise ValueError(f"不允許的選項：{arg}")
                continue
            _safe_path(arg)  # 超出專案範圍會 raise ValueError
    result = subprocess.run(parts, capture_output=True, text=True,
                            cwd=PROJECT_ROOT, timeout=10)
    return (result.stdout + result.stderr).strip()


TOOL_FUNCS = {
    "calculator": lambda a: tool_calculator(a["expression"]),
    "read_file": lambda a: tool_read_file(a["path"]),
    "write_file": lambda a: tool_write_file(a["path"], a["content"]),
    "run_shell": lambda a: tool_run_shell(a["command"]),
}


def execute_tool(name: str, arguments: dict) -> str:
    """執行工具，錯誤也包成文字回傳，讓模型有機會修正，而不是讓程式崩掉。"""
    try:
        return TOOL_FUNCS[name](arguments)
    except Exception as e:  # noqa: BLE001 - 工具錯誤要餵回模型
        return f"錯誤：{e}"


# ---------------------------------------------------------------- LLM 介面
class MockLLM:
    """假模型：用規則決定要不要呼叫工具，模擬真模型的回傳格式。

    回傳格式與 OpenAI chat completions 相同：
    {"content": str|None, "tool_calls": [{"id","name","arguments"}]}
    """

    def __init__(self):
        self.step = 0

    def chat(self, messages: list, tools: list) -> dict:
        last = messages[-1]
        user_text = next((m["content"] for m in reversed(messages)
                          if m["role"] == "user"), "")

        # 收到工具結果後，整理成最終回答（或決定下一步工具）
        if last["role"] == "tool":
            results = [m["content"] for m in messages if m["role"] == "tool"]
            # 示範多步驟任務：算完 → 寫檔 → 回報
            if "寫入" in user_text and len(results) == 1:
                return self._call("write_file", {
                    "path": "demo_output/result.txt",
                    "content": f"計算結果：{results[0]}\n",
                })
            return {"content": f"完成。工具結果：{'；'.join(results)}",
                    "tool_calls": []}

        # 第一次收到使用者訊息：依關鍵字決定呼叫哪個工具
        if "算" in user_text or "計算" in user_text:
            expr = "".join(c for c in user_text if c in "0123456789+-*/().% ")
            return self._call("calculator", {"expression": expr.strip() or "1+1"})
        if "讀" in user_text:
            return self._call("read_file", {"path": "README.md"})
        if "列出" in user_text or "ls" in user_text:
            return self._call("run_shell", {"command": "ls"})
        return {"content": f"（mock 模型）收到：{user_text}", "tool_calls": []}

    @staticmethod
    def _call(name: str, arguments: dict) -> dict:
        return {"content": None, "tool_calls": [
            {"id": f"call_{name}", "name": name, "arguments": arguments}]}


class OpenAICompatibleLLM:
    """真的呼叫 LLM API。介面與 MockLLM 相同，agent loop 不用改。"""

    def __init__(self):
        self.api_key = os.environ["LLM_API_KEY"]
        self.base_url = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
        self.model = os.environ.get("LLM_MODEL", "gpt-4o-mini")

    def chat(self, messages: list, tools: list) -> dict:
        body = json.dumps({
            "model": self.model,
            "messages": messages,
            "tools": tools,
        }).encode()
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions", data=body,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.api_key}"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.load(resp)
        msg = data["choices"][0]["message"]
        tool_calls = [{
            "id": tc["id"],
            "name": tc["function"]["name"],
            "arguments": json.loads(tc["function"]["arguments"]),
        } for tc in msg.get("tool_calls") or []]
        return {"content": msg.get("content"), "tool_calls": tool_calls}


# ---------------------------------------------------------------- Agent loop
def run_agent(llm, user_input: str, max_steps: int = 8, verbose: bool = True) -> str:
    """Agent loop：模型 → 工具 → 結果餵回模型 → 直到模型給出最終回答。

    訊息格式（chat completions）：
    - {"role": "system",    "content": 系統提示}
    - {"role": "user",      "content": 使用者輸入}
    - {"role": "assistant", "content": ..., "tool_calls": [...]}
    - {"role": "tool",      "tool_call_id": ..., "content": 工具結果}
    """
    messages = [
        {"role": "system", "content": "你是一個能呼叫工具的助理。需要計算、讀寫檔案或執行指令時就呼叫工具。"},
        {"role": "user", "content": user_input},
    ]
    for step in range(1, max_steps + 1):
        reply = llm.chat(messages, TOOLS)
        if not reply["tool_calls"]:
            if verbose:
                print(f"[第{step}步] 模型最終回答：{reply['content']}")
            return reply["content"] or ""
        messages.append({"role": "assistant", "content": reply["content"],
            "tool_calls": [{"id": c["id"], "type": "function",
                "function": {"name": c["name"],
                             "arguments": json.dumps(c["arguments"], ensure_ascii=False)}}
                for c in reply["tool_calls"]]})
        for call in reply["tool_calls"]:
            if verbose:
                print(f"[第{step}步] 模型呼叫工具 {call['name']}({call['arguments']})")
            result = execute_tool(call["name"], call["arguments"])
            if verbose:
                preview = result if len(result) <= 120 else result[:120] + "…"
                print(f"         工具結果：{preview}")
            messages.append({"role": "tool", "tool_call_id": call["id"],
                             "content": result})
    return "（達到最大步數，停止）"


def chat_loop(llm):
    print("Chatbot 模式，輸入 exit 結束。可試：幫我算 3*(4+5) / 列出檔案 / 讀 README")
    while True:
        try:
            text = input("你：").strip()
        except EOFError:
            break
        if text in ("exit", "quit", ""):
            break
        print("助理：", run_agent(llm, text, verbose=False))


def demo():
    llm = MockLLM()
    print("=== 示範 1：單一工具（計算機）===")
    run_agent(llm, "幫我算 (12+8)*3")
    print("\n=== 示範 2：多步驟任務（計算 → 寫入檔案）===")
    run_agent(MockLLM(), "幫我算 7*6 並寫入檔案")
    print("\n=== 示範 3：shell 白名單（ls）===")
    run_agent(MockLLM(), "列出檔案")
    print("\n=== 示範 4：coding agent 讀專案檔案 ===")
    run_agent(MockLLM(), "讀 README")
    print("\n=== 示範 5：白名單擋下危險指令 ===")
    print(execute_tool("run_shell", {"command": "rm -rf /"}))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if mode == "chat":
        chat_loop(OpenAICompatibleLLM() if "--real" in sys.argv else MockLLM())
    else:
        demo()
