"""英语助手 - 翻译/对话服务端"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json, urllib.request, urllib.parse, os

from config import DEEPSEEK_API_KEY

DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"

EXPLAIN_PROMPT = """你是英语老师。用户选中了一段英文，请用中文简洁解释：
1. 中文翻译
2. 语法要点（如有）
3. 一个实用例句
回复不超过200字。"""

CHAT_PROMPT = "你是耐心的英语口语老师。用英语回复，每句话不超过20词，然后问一个开放问题引导继续对话。"

HERE = os.path.dirname(os.path.abspath(__file__))

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/float"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            with open(os.path.join(HERE, "float.html"), "rb") as f:
                self.wfile.write(f.read())
        else:
            self._reply({"ok": True})

    def _reply(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length)) if length > 0 else {}

        if self.path == "/explain":
            result = self._call_llm(EXPLAIN_PROMPT, body.get("text", ""))
            self._reply({"result": result})

        elif self.path == "/chat":
            result = self._call_llm(CHAT_PROMPT, body.get("text", ""))
            self._reply({"result": result})

        else:
            self._reply({"error": "not found"}, 404)

    def _call_llm(self, system_prompt, user_text):
        data = json.dumps({
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text},
            ],
            "temperature": 0.7,
            "max_tokens": 500,
        }).encode()

        req = urllib.request.Request(DEEPSEEK_URL, data=data)
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", f"Bearer {DEEPSEEK_API_KEY}")

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                r = json.loads(resp.read())
                return r["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Error: {e}"


def start_hotkey():
    """Listen for Ctrl+Shift+E and open float window."""
    import keyboard, pyperclip, webbrowser, threading, urllib.parse

    def on_hotkey():
        text = pyperclip.paste()
        keyboard.send("ctrl+c")
        import time; time.sleep(0.1)
        selected = pyperclip.paste()
        pyperclip.copy(text)

        if selected.strip():
            encoded = urllib.parse.quote(selected)
            url = f"http://127.0.0.1:8892/float?mode=explain&text={encoded}"
        else:
            url = "http://127.0.0.1:8892/float?mode=chat&text="

        webbrowser.open(url)

    keyboard.add_hotkey("ctrl+shift+e", on_hotkey)
    print("快捷键 Ctrl+Shift+E 已就绪 — 选中英文按热键翻译，无选中按热键对话")
    keyboard.wait()


if __name__ == "__main__":
    import threading
    t = threading.Thread(target=start_hotkey, daemon=True)
    t.start()

    server = HTTPServer(("127.0.0.1", 8892), Handler)
    print("英语助手 → http://127.0.0.1:8892")
    server.serve_forever()
